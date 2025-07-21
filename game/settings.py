#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2025/7/10
# @File    : settings.py
# @Software: IntelliJ IDEA

__author__ = 'xiaowu'

# Scrapy settings for game project
#
# For simplicity, this file contains only settings considered important or
# commonly used. You can find more settings consulting the documentation:
#
#     https://docs.scrapy.org/en/latest/topics/settings.html
#     https://docs.scrapy.org/en/latest/topics/downloader-middleware.html
#     https://docs.scrapy.org/en/latest/topics/spider-middleware.html

BOT_NAME = 'game'

SPIDER_MODULES = ['game.spiders']
NEWSPIDER_MODULE = 'game.spiders'

# Obey robots.txt rules
ROBOTSTXT_OBEY = False

# Configure a delay for requests for the same website (default: 0)
# See https://docs.scrapy.org/en/latest/topics/settings.html#download-delay
# See also autothrottle settings and docs
DOWNLOAD_DELAY = 1
# The download delay setting will honor only one of:
#CONCURRENT_REQUESTS_PER_DOMAIN = 16
#CONCURRENT_REQUESTS_PER_IP = 16

# Disable cookies (enabled by default)
#COOKIES_ENABLED = False

# Disable Telnet Console (enabled by default)
#TELNETCONSOLE_ENABLED = False

# Override the default request headers:
DEFAULT_REQUEST_HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# Enable or disable spider middlewares(爬虫中间件)
# 使用下载中间件必须在settings.py中打开DOWNLOADER_MIDDLEWARES
# See https://docs.scrapy.org/en/latest/topics/spider-middleware.html
#SPIDER_MIDDLEWARES = {
#    'game.middlewares.GameSpiderMiddleware': 543,
#}

# Enable or disable downloader middlewares(下载中间件)
# See https://docs.scrapy.org/en/latest/topics/downloader-middleware.html
# 使用下载中间件必须在settings.py中打开DOWNLOADER_MIDDLEWARES
#DOWNLOADER_MIDDLEWARES = {
#    'game.middlewares.GameDownloaderMiddleware': 543,
#}

# Enable or disable extensions
# See https://docs.scrapy.org/en/latest/topics/extensions.html
#EXTENSIONS = {
#    'scrapy.extensions.telnet.TelnetConsole': None,
#}

# Configure item pipelines
# See https://docs.scrapy.org/en/latest/topics/item-pipeline.html

ITEM_PIPELINES = {
    # 管道程序的所在路径：优先级
    # 数字越小优先级越高，优先级高的管道会比优先级低的管道先拿到数据
    'game.pipelines.DataCleanPipeline': 200,      # 数据清洗管道，优先级最高
    'game.pipelines.GamePipeline': 300,           # CSV存储管道
    'game.pipelines.JsonPipeline': 400,           # JSON存储管道
    'game.pipelines.StatisticsPipeline': 500,     # 统计管道，优先级最低
}

# Enable and configure the AutoThrottle extension (disabled by default)
# 自动限束
# See https://docs.scrapy.org/en/latest/topics/autothrottle.html
AUTOTHROTTLE_ENABLED = True
# The initial download delay
AUTOTHROTTLE_START_DELAY = 1
# The maximum download delay to be set in case of high latencies
AUTOTHROTTLE_MAX_DELAY = 60
# The average number of requests Scrapy should be sending in parallel to
# each remote server
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0
# Enable showing throttling stats for every response received:
AUTOTHROTTLE_DEBUG = False

# Enable and configure HTTP caching (disabled by default)
# See https://docs.scrapy.org/en/latest/topics/downloader-middleware.html#httpcache-middleware-settings
#HTTPCACHE_ENABLED = True
#HTTPCACHE_EXPIRATION_SECS = 0
#HTTPCACHE_DIR = 'httpcache'
#HTTPCACHE_IGNORE_HTTP_CODES = []
#HTTPCACHE_STORAGE = 'scrapy.httpcache.FilesystemCacheStorage'

# Set settings whose default value is deprecated to a future-proof value
FEED_EXPORT_ENCODING = "utf-8"

# 多线程处理: Reactor thread pool size, default is 10
REACTOR_THREADPOOL_MAXSIZE = 10

# 日志级别设置
LOG_LEVEL = 'INFO'

# 配置MySQL数据库连接（示例配置）
MYSQL = {
    "host": "localhost",        # 主机
    "port": 13306,              # 端口
    "user": "root",            # 用户名
    "password": "root",    # 密码
    "database": "scrapy_db"    # 数据库名称
}

# 并发请求数设置
CONCURRENT_REQUESTS = 16
CONCURRENT_REQUESTS_PER_DOMAIN = 8

# 重试设置
RETRY_ENABLED = True
RETRY_TIMES = 3
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429]
