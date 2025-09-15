import json
import pickle
from os import scandir
from typing import Iterable, Any

import scrapy
from jsonpath import jsonpath
from scrapy.http import Response
from scrapy_redis.spiders import RedisSpider

from mall_spider.utils.common import CookieUtil
from mall_spider.utils.selenium import SeleniumUtil

"""
把MongoDB中存储的分类信息, 放到redis_key指定列表中
支持分布式爬虫, 当然也可以在一台电脑上运行多次, 以启动多个进程,充分使用CPU的多核.
这里的爬虫, 先从一个分类开始抓
"""
# 继承RedisSpider：从Redis 队列中读取初始任务（URL）【默认是从 start_urls 列表】，从而实现分布式爬取。
class JdProductSpider(RedisSpider):
    name = "jd_product"
    allowed_domains = ["jd.com", "3.cn"]
    # start_urls = ["https://jd.com"]
    # start_urls/redis key
    redis_key = 'jd_product:start_category'

    # def __init__(self):
    """
    selenium 模拟登陆 获取cookie
    """
    #     super().__init__()
    #     # 认证页面URL(quote_plus的理由是会处理斜杠)
    #     # _login_url = 'https://auth.alipay.com/login/index.htm?goto=' + quote_plus(self._my_url)
    #     _login_url = 'https://passport.jd.com/new/login.aspx'
    #     selenium_util = SeleniumUtil()
    #     selenium_util.browser.get(_login_url)
    #     # 登陆
    #     selenium_util.browser.implicitly_wait(3)
    #     self.cookie = selenium_util.cookie

    def make_request_from_data(self, data):
        """
        start_requests是一个重载函数，它的作用是发出第一个Request请求
        把重写 start_requests 改为 重写 make_request_from_data
        :param data:
        :return:
        """
        # 把redis中读到的分类信息，转换为字段
        category = pickle.loads(data)
        # category['s_category_url']：这是请求的 URL，也就是具体的商品分类页面链接。
        # self.parse：指定了当这个请求得到响应后，由 parse 方法来处理。
        meta = {
            'dont_redirect': True,
            'handle_httpstatus_list': [301, 302],
            'category': category
        }
        # 发送给服务器的http头信息，有的网站需要伪装出浏览器头进行爬取，有的则不需要
        headers = {
            # 'Connection': 'keep - alive',
            'User-Agent': 'Mozilla/5.0 (X11; U; Linux x86_64; zh-CN; rv:1.9.2.10) Gecko/20100922 Ubuntu/10.10 (maverick) Firefox/3.6.10'
        }
        # 自行填充cookie str
        cookie_str = ''
        request = scrapy.Request(url=category['s_category_url'],
                                 cookies=CookieUtil.parse_cookie_string_to_dict(cookie_str),
                                 callback=self.parse,
                                 headers=headers,
                                 meta=meta)
        return request

    def parse(self, response):
        # 获取类别信息
        category = response.meta['category']
        # 获取类别的url
        category_url = response.url.split('&')[0]
        # 获取所有商品的sku_ids
        sku_ids = response.xpath('//div/@data-sku').extract()
        # 遍历所有sku_id, 构建基本详情信息的请求
        for sku_id in sku_ids:
            item = {
                'product_category': category,
                'product_sku_id': sku_id
            }
            product_url = f'https://cdnware.m.jd.com/c1/skuDetail/apple/7.3.0/{sku_id}.json'
            yield scrapy.Request(product_url, callback=self.parse_product, meta={'item': item})

        # 获取下一页的url
        next_url = response.xpath('//a[@class="pn-next"]/@href').extract_first()
        if next_url:
            # 补全url
            next_url = response.urljoin(next_url)
            # 构建下一页请求
            yield scrapy.Request(next_url, callback=self.parse, meta={'category': category})

    def parse_product(self, response:Response):
        # 取出传递过来的数据
        item = response.meta['item']
        # 把响应数据转换为字典
        product_dic = json.loads(response.text)
        # 获取商品名称
        item['product_name'] = product_dic['wareInfo']['basicInfo']['name']
        if item['product_name']:
            # 获取类别id，把';'替换为,
            item['product_category_id'] = product_dic['wareInfo']['basicInfo']['category'].replace(';', ',')
            # 获取店铺信息
            product_shop = jsonpath(product_dic, '$..shop')
            if product_shop:
                product_shop = product_shop[0]
                if product_shop is None:
                    item['product_shop'] = {'name': '京东自营'}
                else:
                    item['product_shop'] = {
                        "shopId": product_shop['shopId'],
                        "name": product_shop['name'],
                        "score": product_shop['score'],
                        "url": product_shop['url'],
                    }
                # 如果是书，则记录书的信息
                if product_dic['wareInfo']['basicInfo']['bookInfo']['display']:
                    item['product_book_info'] = product_dic['wareInfo']['basicInfo']['bookInfo']
                    # 删除display
                    del item['book_info']['display']
                # 获取商品选购信息
                color_sizes = jsonpath(product_dic, '$..colorSize')
                product_option = {}
                if color_sizes:
                    for color_size in color_sizes:
                        title = color_size['title']
                        texts = jsonpath(color_size, '$..text')
                        product_option.update({title:texts})
                item['product_option'] = product_option
                # 商品图片
                item['product_img_url'] = jsonpath(product_dic, '$..wareImage[0].small')[0]
                # 构建促销信息的请求
                ad_url = 'https://cd.jd.com/promotion/v2?skuId={}&area=1_72_4137_0&cat={}'.format(item['product_sku_id'], item['product_category_id'])
                yield scrapy.Request(ad_url, callback=self.parse_ad, meta={'item': item})

    def parse_ad(self, response):
        """获取商品促销"""
        item = response.meta['item']
        ad_dic = json.loads(response.body.decode('GB18030'))
        ad =  ad_dic['ads'][0]['ad']
        item['product_ad'] = ad

        # for key, value in item.items():
        #     print('{} = {}'.format(key, value))

        # 构建平均信息请求
        comments_url = 'https://club.jd.com/comment/productCommentSummaries.action?referenceIds={}'.format(item['product_sku_id'])
        yield scrapy.Request(comments_url, callback=self.parse_comments, meta={'item': item})

    def parse_comments(self, response):
        """解析商品评论信息"""
        item = response.meta['item']
        comments_dic = json.loads(response.text)
        comments = {
            'comment_count': jsonpath(comments_dic, '$..CommentCount')[0],
            'good_rate': jsonpath(comments_dic, '$..GoodRate')[0],
            'poor_count': jsonpath(comments_dic, '$..PoorCount')[0],
        }
        item['product_comments'] = comments
        # print(item)
        # 构建价格请求
        price_url = 'https://p.3.cn/prices/mgets?skuIds=J_{}'.format(item['product_sku_id'])
        yield scrapy.Request(price_url, callback=self.parse_price, meta={'item': item})

    def parse_price(self, response):
        """解析价格"""
        item = response.meta['item']
        item['product_price'] = json.loads(response.text)[0]['p']
        # print(item)
        yield item
