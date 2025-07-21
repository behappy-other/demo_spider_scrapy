# Define here the models for your spider middleware
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/spider-middleware.html

from scrapy import signals

# useful for handling different item types with a single interface
from itemadapter import ItemAdapter


class DemoSpiderScrapySpiderMiddleware:
    # Not all methods need to be defined. If a method is not defined,
    # scrapy acts as if the spider middleware does not modify the
    # passed objects.

    @classmethod
    def from_crawler(cls, crawler):
        # This method is used by Scrapy to create your spiders.
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    def process_spider_input(self, response, spider):
        # Called for each response that goes through the spider
        # middleware and into the spider.

        # Should return None or raise an exception.
        return None

    def process_spider_output(self, response, result, spider):
        # Called with the results returned from the Spider, after
        # it has processed the response.

        # Must return an iterable of Request, or item objects.
        for i in result:
            yield i

    def process_spider_exception(self, response, exception, spider):
        # Called when a spider or process_spider_input() method
        # (from other spider middleware) raises an exception.

        # Should return either None or an iterable of Request or item objects.
        pass

    async def process_start(self, start):
        # Called with an async iterator over the spider start() method or the
        # maching method of an earlier spider middleware.
        async for item_or_request in start:
            yield item_or_request

    def spider_opened(self, spider):
        spider.logger.info("Spider opened: %s" % spider.name)


class DemoSpiderScrapyDownloaderMiddleware:
    # Not all methods need to be defined. If a method is not defined,
    # scrapy acts as if the downloader middleware does not modify the
    # passed objects.

    @classmethod
    def from_crawler(cls, crawler):
        # This method is used by Scrapy to create your spiders.
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    def process_request(self, request, spider):
        # 对于请求的中间件实现，拦截所有（正常&异常）的请求。参数request是拦截到的数据，spider是爬虫类实例化的对象。
        # 可以在此类编写、设置请求头信息，即更换UA、cookie等。它与settings.py中设置的区别在于，在此可以为不同的请求定制不同的请求头信息，settings.py作用全局。
        # 虽然可以在此更换cookie，但一般不设置，因为scrapy会自行处理。
        return None #or request，通常为None，它会继续执行爬虫

    def process_response(self, request, response, spider):
        # 对于处理回复的中间件实现，拦截所有的响应对象。参数response是拦截到的响应对象，request是响应对象对应的请求对象。
        return response

    def process_exception(self, request, exception, spider):
        # 对于异常处理的实现，拦截异常的请求（request拦截到的异常请求会作用在这里），将异常的请求进行修正，使其转为正常的请求，然后对其重新发送。参数request是拦截到的发生异常的请求。
        # 请求的ip被禁掉，该请求就会变成一个异常的请求，异常请求的修改在这个方法里，因此在这里进行设置代理
        # request.meta['proxy'] = 'ip:port'   #设置代理
        print('process_exception')
        # return request  #这一步是将异常的请求修正后对其重新发送，但如果不做修改又return则会变成死循环

    def spider_opened(self, spider):
        spider.logger.info("Spider opened: %s" % spider.name)
