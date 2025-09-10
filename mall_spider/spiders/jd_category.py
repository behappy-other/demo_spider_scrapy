import json
from typing import AsyncIterator, Any

import scrapy

from mall_spider.items import Category


class JdCategorySpider(scrapy.Spider):
    name = "jd_category"
    allowed_domains = ["dc.3.cn"]
    start_urls = ["https://dc.3.cn/category/get"]

    def parse(self, response):
        pass
        """解析京东商品分类数据"""
        result = json.loads(response.body.decode("GBK"))
        if not result or "data" not in result:
            self.logger.error("No data found in the response")
            return
        datas = result["data"]
        for data in datas:
            category = Category()
            b_category = data['s'][0]
            # 大分类
            b_category_info = b_category['n']
            category.b_category_name, category.b_category_url = self.get_category_name_url(b_category_info)

            # 中分类
            m_category_s = b_category['s']
            for m_category in m_category_s:
                # 中分类信息
                m_category_info = m_category['n']
                category.m_category_name, category.m_category_url = self.get_category_name_url(m_category_info)

                # 小分类
                s_category_s = m_category['s']
                for s_category in s_category_s:
                    # 小分类信息
                    s_category_info = s_category['n']
                    category.s_category_name, category.s_category_url = self.get_category_name_url(s_category_info)

                    # 返回分类数据
                    yield category
            pass

    def get_category_name_url(self, category_info: str) -> tuple[str, str]:
        """
        获取分类信息，提取名称和URL
        :param category_info: 分类信息字典
        :return: 分类名称和URL的元组
        分析数据格式(三类数据格式)
        - book.jd.com/library/science.html|科学技术||0
        - 1713-3287|计算机与互联网||0
          - Https://channel.jd.com/{}.html
        - 9987-12854-12856|屏幕换新||0
          - Https://list.jd.com/list.html?cat={}
          - 把 - 替换为逗号, 然后填充到占位的地方.
        """
        category = category_info.split("|")
        # 分类URL
        category_url = category[0]
        # 分类名称
        category_name = category[1] if len(category) > 1 else ""
        # 处理第一分类URL
        if category_url.count("jd.com") == 1:
            # URL进行补全
            category_url = "https://" + category_url
        elif category_url.count("-") == 1:
            # 1713-3287|计算机与互联网||0
            category_url = f"https://channel.jd.com/{category_url}.html"
        else:
            # 9987-12854-12856|屏幕换新||0
            # 把URL中 `-` 替换为 `,`
            category_url = category_url.replace('-', ',')
            # 补全URL
            category_url = f"https://list.jd.com/list.html?cat={category_url}"
        return category_name, category_url
