# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
from pymongo import MongoClient

from mall_spider.settings import MONGO_URL
from mall_spider.spiders.jd_category import JdCategorySpider
from mall_spider.spiders.jd_product import JdProductSpider


class MallSpiderPipeline:
    def process_item(self, item, spider):
        return item

class CategoryPipeline:

    def open_spider(self, spider):
        """
        Called once when the spider is opened.
        :param spider:
        :return:
        """
        if isinstance(spider, JdCategorySpider):
            spider.logger.info("CategoryPipeline opened")
            self.client = MongoClient(MONGO_URL)
            self.collection = self.client["jd"]["category"]

    def process_item(self, item, spider):
        # 插入数据到MongoDB
        if isinstance(spider, JdCategorySpider):
            if not self.collection.find_one({"b_category_name": item["b_category_name"],
                                             "m_category_name": item["m_category_name"],
                                             "s_category_name": item["s_category_name"]}):
                self.collection.insert_one(ItemAdapter(item).asdict())
                spider.logger.info(f"Inserted category: {item['b_category_name']} > "
                                   f"{item['m_category_name']} > {item['s_category_name']}")
            else:
                spider.logger.info(f"Category already exists: {item['b_category_name']} > "
                                   f"{item['m_category_name']} > {item['s_category_name']}")
        return item

    def close_spider(self, spider):
        # 关闭 MongoDB连接
        if isinstance(spider, JdCategorySpider):
            self.client.close()
            spider.logger.info("CategoryPipeline closed")

class ProductPipeline(object):
    """
    在 open_spider方法, 建立MongoDB数据库连接, 获取要操作的集合
    在 process_item方法, 把数据插入到MongoDB中
    在close_spider方法, 关闭数据库连接
    """
    def open_spider(self, spider):
        if isinstance(spider, JdProductSpider):
            # 建立MongoDB数据库链接
            self.client = MongoClient(MONGO_URL)
            # 获取要操作集合
            self.category = self.client['jd']['product']

    def process_item(self, item, spider):
        if isinstance(spider, JdProductSpider):
            # 把数据插入到mongo中
            self.category.insert_one(ItemAdapter(item).asdict())
        return item

    def close_spider(self, spider):
        """关闭"""
        if isinstance(spider, JdProductSpider):
            self.client.close()
            spider.logger.info("ProductPipeline closed")
