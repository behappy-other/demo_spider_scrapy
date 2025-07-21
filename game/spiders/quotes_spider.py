#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2025/7/14
# @File    : quotes_spider.py
# @Software: IntelliJ IDEA

__author__ = 'xiaowu'

import scrapy

from game.items import NewsItem


class QuotesSpider(scrapy.Spider):
    name = "quotes"
    allowed_domains = ["quotes.toscrape.com"]
    start_urls = ["http://quotes.toscrape.com/"]

    def parse(self, response):

        """解析名言页面"""
        # 提取所有名言
        quotes = response.css('div.quote').extract

        for quote in quotes:
            item = NewsItem()
            item['title'] = quote.css('span.text::text').get()
            item['content'] = quote.css('small.author::text').get()
            item['source'] = "quotes.toscrape.com"
            item['publish_time'] = "2024-01-15"  # 示例时间
            yield item

        # 跟随下一页链接
        next_page = response.css('li.next a::attr(href)').get()
        if next_page is not None:
            # 只爬取前3页作为演示
            current_page = response.url.split('/')[-1] if response.url.split('/')[-1].startswith('page') else 'page/1'
            page_num = int(current_page.split('/')[-1]) if '/' in current_page else 1

            if page_num < 3:
                yield response.follow(next_page, self.parse)

