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


# 继承RedisSpider：从Redis 队列中读取初始任务（URL）【默认是从 start_urls 列表】，从而实现分布式爬取。
class JdProductSpider(RedisSpider):
    name = "jd_product"
    allowed_domains = ["jd.com", "3.cn"]
    start_urls = ["https://jd.com"]
    # start_urls/redis key
    redis_key = 'jd_product:start_category'

    def make_request_from_data(self, data):
        """
        把重写 start_requests 改为 重写 make_request_from_data
        :param data:
        :return:
        """
        # 把redis中读到的分类信息，转换为字段
        category = pickle.loads(data)
        # category['s_category_url']：这是请求的 URL，也就是具体的商品分类页面链接。
        # self.parse：指定了当这个请求得到响应后，由 parse 方法来处理。
        cookie_string = "__jdu=17542977031691998583726; mba_muid=17542977031691998583726; __jdv=76161171|direct|-|none|-|1756806780926; areaId=8; jcap_dvzw_fp=_EnUCI61JaSC2hHwm_ua7WgQ7zzwT5nOYcZ3NGsFAwjaV-nzynUQHGx1XEurnP3KH3x_6wOzE70_-h9s-r695z6Zwho=; wlfstk_smdl=brxguurbqbad6dpfdqe4uj67ccfiowxz; TrackID=1UikVJhl_HVBBXN2hsxw9hrhPFsbSwSpu3TNLIYycHUb9JeCH0sd7sGCJsPoCDW5bK2ARJnk-9v6368l-fB9kNQjkHSn-cNZ0aFf1gZIha9rQQDE51QTMUGxUnTTtsuQD; thor=71D40EB29AFDC203C540C85E3051C5CF98BE6DF94A89F58A8B484D7C48D7DD38BDBA33BEB00A187874DE394AC9DC6B0EB2FA75B7E43A750F61C8CB880E76549716FFE34198293A66CEFA77F1D3E775A656E435FB53B26C1A526680FB0B94197013F0DD23AC1F8140719F31297DA6B2CB472E6E1C6C4175DDA693CAD8C2506AB888462B615B22B3893B4701E6E76654DF7C1C441FB9E57DECC2F86BEA6E9B79A6; light_key=AASBKE7rOxgWQziEhC_QY6yaWmOiREZ5Ns49n6Q9OqhGeNOZPg9cmNP1LOqRY2lmIcG2OYSr; pinId=RNOJbCTzWSWOzj1WXKSBZLV9-x-f3wj7; pin=jd_517ad6e3cd917; unick=jd_o5h39l15so2jkh; ceshi3.com=203; _tp=1s9wFLTgyyFzZvssjQtf3%2BgwZjwMngQ2VjL77t%2BXut0%3D; _pst=jd_517ad6e3cd917; __jda=29846306.17542977031691998583726.1754297703.1757648298.1757666313.6; __jdc=29846306; 3AB9D23F7A4B3CSS=jdd0357PQKLRPDJW473ARMEY4VF3JDBEXLJGOUNUYB3XWC7HPVHPK6IDD4YXPAFYK2SRMPUN5IZLPYXTRKLHIXQKWLMZT5YAAAAMZHUJYPMAAAAAADUDFCJ5JQUW3RAX; shshshfpa=d6140678-e464-5a40-9e85-8c07c6892fe7-1757666314; shshshfpx=d6140678-e464-5a40-9e85-8c07c6892fe7-1757666314; ipLoc-djd=8-573-577-46902; flash=3_5DlGrB9jD3M_cc972-XS_iQ6KtHRvQTmfPBEiQnwWwImjJc1TgiB4rWg2v8IwpIUNAiab-LmgfAK2Ga3IGShW_lLCroSnUvhPjbqRSaNEGeFf7NzBLlU2Wq_Fphv2yHxJzI1K5B-viwyhuAZ96Uo8TRZ-Iew6QFvIhK8NF3izvw2j0gEKzj4Hk**; cn=1; sdtoken=AAbEsBpEIOVjqTAKCQtvQu17OHgpL0SkWhq2c-x5ulHwquJ4a1a-CIPSpK3N1l3iyX9Me1JkG7RDR0VNeYhW-rTY2Ym6-I9l_1c5smA_mMk-Kp7a2DNh3Lq0x-ec-A; shshshfpb=BApXSgTcbPvxA4qhoFiO09CxM5XB9T549BhUnZDto9xJ1Mqzn3o62; 3AB9D23F7A4B3C9B=57PQKLRPDJW473ARMEY4VF3JDBEXLJGOUNUYB3XWC7HPVHPK6IDD4YXPAFYK2SRMPUN5IZLPYXTRKLHIXQKWLMZT5Y; __jdb=29846306.3.17542977031691998583726|6.1757666313"

        return scrapy.Request(category['s_category_url'],  callback=self.parse, meta={'category': category})

    def parse(self, response):
        # 获取类别信息
        category = response.meta['category']
        # 获取类别的url
        category_url = response.url.split('&')[0]
        # 获取所有商品的sku_ids
        sku_ids = response.xpath('//div[contains(@class, "j-sku-item")]/@data-sku').extract()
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
        product_dic = json.loads((response.text))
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
