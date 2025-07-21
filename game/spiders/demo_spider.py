#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2025/7/14
# @File    : demo_spider.py
# @Software: IntelliJ IDEA

__author__ = 'xiaowu'

import scrapy

from game.items import GameItem


class DemoSpider(scrapy.Spider):
    name = "demo"
    allowed_domains = ["baidu.com"]
    # 默认情况下是：https://4399.com
    # 但是我们不从首页开始爬取，所以改一下URL
    start_urls = ["https://baidu.com/"]
    pass

    def parse(self, response):
        """演示爬虫，生成测试数据"""
        # 生成一些测试数据来演示Scrapy的功能
        demo_games = [
            {"name": "超级马里奥", "category": "动作类", "date": "2024-01-15"},
            {"name": "俄罗斯方块", "category": "益智类", "date": "2024-01-14"},
            {"name": "贪吃蛇", "category": "休闲类", "date": "2024-01-13"},
            {"name": "坦克大战", "category": "射击类", "date": "2024-01-12"},
            {"name": "魂斗罗", "category": "动作类", "date": "2024-01-11"},
            {"name": "拳皇97", "category": "格斗类", "date": "2024-01-10"},
            {"name": "街头霸王", "category": "格斗类", "date": "2024-01-09"},
            {"name": "雷电", "category": "射击类", "date": "2024-01-08"},
            {"name": "泡泡龙", "category": "益智类", "date": "2024-01-07"},
            {"name": "推箱子", "category": "益智类", "date": "2024-01-06"},
        ]

        for game_data in demo_games:
            item = GameItem()
            item['name'] = game_data['name']
            item['category'] = game_data['category']
            item['date'] = game_data['date']
            yield item
