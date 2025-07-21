# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class GameItem(scrapy.Item):
    # 这里定义了三个字段，分别表示游戏的名称、类别和日期
    name = scrapy.Field()
    category = scrapy.Field()
    date = scrapy.Field()


class BookItem(scrapy.Item):
    # 定义书籍相关字段
    title = scrapy.Field()
    author = scrapy.Field()
    price = scrapy.Field()
    rating = scrapy.Field()


class NewsItem(scrapy.Item):
    # 定义新闻相关字段
    title = scrapy.Field()
    content = scrapy.Field()
    publish_time = scrapy.Field()
    source = scrapy.Field()



# 可以定义其他字段来表示不同的信息
class OtherItem(scrapy.Item):
    pass
