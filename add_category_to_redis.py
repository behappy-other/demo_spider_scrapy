#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2025/9/3
# @File    : add_category_to_redis.py
# @Software: IntelliJ IDEA

__author__ = 'xiaowu'

import pickle

from pymongo import MongoClient
from redis import StrictRedis

from mall_spider.settings import MONGO_URL, REDIS_URL
from mall_spider.spiders.jd_product import JdProductSpider

def add_category_to_redis():
    """
    把MongoDB中分类信息, 放入到爬虫redis_key指定的列表中
    :return:
    """
    # 链接到mongo
    client = MongoClient(MONGO_URL)
    # 链接到redis
    redis = StrictRedis.from_url(REDIS_URL)
    cursor = client['jd']['category'].find()
    # 读取mongodb中分类信息，序列化后，添加到商品爬虫redis_key指定的list
    for category in cursor:
        redis.rpush(JdProductSpider.redis_key, pickle.dumps(category))

    # 关闭mongo连接
    client.close()

if __name__ == '__main__':
    add_category_to_redis()
