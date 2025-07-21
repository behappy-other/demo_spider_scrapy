import scrapy

from game.items import GameItem


class Game4399Spider(scrapy.Spider):
    name = "game_4399"  # 爬虫程序的名称
    allowed_domains = ["4399.com"]  # 允许爬取的域名

    # 默认情况下是：https://4399.com
    # 但是我们不从首页开始爬取，所以改一下URL
    start_urls = ["http://www.4399.com/flash/"]  # 一开始爬取的URL

    def parse(self, response):
        """
        该方法用于对response对象进行数据解析
        """
        self.logger.info(f'正在解析页面: {response.url}')

        # 获取4399小游戏的游戏名称
        # 也可以先拿到每个li，然后再提取名字
        lis = response.xpath('//ul[@class="n-game cf"]/li').extract

        if not lis:
            self.logger.warning('未找到游戏列表，尝试其他选择器')
            # 尝试其他可能的选择器
            lis = response.xpath('//div[@class="game-list"]//li')
            if not lis:
                lis = response.xpath('//ul[contains(@class,"game")]//li')

        self.logger.info(f'找到 {len(lis)} 个游戏项目')

        for li in lis:
            # extract_first方法取列表中的第一个，如果列表为空，返回None
            name = li.xpath('.//a//text()').extract_first()
            if not name:
                name = li.xpath('.//text()').extract_first()

            # 尝试获取游戏类别
            category = li.xpath('.//em/a/text()').extract_first()
            if not category:
                category = li.xpath('.//span[@class="category"]/text()').extract_first()
                if not category:
                    category = "未分类"

            # 尝试获取日期
            date = li.xpath('.//em/text()').extract_first()
            if not date:
                date = li.xpath('.//span[@class="date"]/text()').extract_first()
                if not date:
                    date = "未知日期"

            # 只有当游戏名称存在时才处理
            if name and name.strip():
                # 清理数据
                name = name.strip()
                category = category.strip() if category else "未分类"
                date = date.strip() if date else "未知日期"

                # 可以认为这里是把数据返回给了管道pipeline，
                # 但是实际上是先给引擎，然后引擎再给管道，只是这个过程不用我们关心，scrapy会自动完成
                # 如果只有一个数据，可以通过return返回，但是在scrapy中没人使用return，都是用yield的
                # 另外，在scrapy中，只希望yield返回三个类型之一的数据：item、request、None
                # 这里可以yield dic 返回字典，但是实际上并不希望这么干
                # 而且如果换成了 yield [] 返回雷暴，就会报错：
                # ERROR: Spider must return request, item, or None, got 'list'
                # yield dic

                # 我们现在不返回字典，而是返回真正推荐我们返回的格式之一：item
                # 先导入GameItem类：from game.items import GameItem
                # 然后创建它的实例，使用起来和字典类似
                # 区别就是GameItem类里没有定义的字段，就不能使用，比如不能item['某个没有定义的字段']
                # 使用标准的Item格式
                item = GameItem()
                item['name'] = name
                item['category'] = category
                item['date'] = date

                self.logger.debug(f'提取游戏: {name} - {category} - {date}')
                yield item

        # 尝试获取下一页链接（如果存在）
        next_page = response.xpath('//a[contains(text(),"下一页")]/@href').extract_first()
        if next_page:
            next_url = response.urljoin(next_page)
            self.logger.info(f'发现下一页: {next_url}')
            yield scrapy.Request(url=next_url, callback=self.parse)

