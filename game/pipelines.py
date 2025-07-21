# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html
import csv
import json

import pymysql
# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
# 导入MySQL配置
from game.settings import MYSQL

# 默认情况下管道是不开启的，需要在settings文件中进行设置
class GameMySqlPipeline:
    def __init__(self):
        self.conn = None

    def open_spider(self, spider):
        print('爬虫开始了...')
        # self.conn = pymysql.connect(  # 创建数据库连接
        #     host='localhost',  # 主机
        #     port=3306,  # 端口
        #     user='xxx',  # 用户名
        #     password='xxx',  # 密码
        #     database='xxx'  # 数据库名称
        # )

        # 可以向上面那样写，但是更好的办法是写在settings文件中
        # 然后从settings文件中导入：from game.settings import MYSQL
        self.conn = pymysql.connect(  # 创建数据库连接
            host=MYSQL['host'],  # 主机
            port=MYSQL['port'],  # 端口
            user=MYSQL['user'],  # 用户名
            password=MYSQL['password'],  # 密码
            database=MYSQL['database']  # 数据库名称
        )

    def process_item(self, item, spider):
        """
        接收爬虫通过引擎传递过来的数据
        :param item: 具体的数据内容
        :param spider: 对应传递数据的爬虫程序
        :return:
        """
        global cursor
        print('爬虫进行中...')
        # 把数据写入mysql数据库
        # 下载数据库包并导入：pip install pymysql
        # 确定自己的数据库中准备好了相应的数据表
        try:
            cursor = self.conn.cursor()
            # 插入的sql语句
            # (%s, %s, %s) 对应相应的字段类型，%s表示字符串类型
            insert_sql = 'insert into 数据库表名 (字段1, 字段2, 字段3, ...) values (%s, %s, %s)'
            # execute()的第二个参数是一个元祖，里面的每一个元素对应sql语句中的字段值
            cursor.execute(insert_sql, (item['category'], item['name'], item['date']))
            self.conn.commit()  # 提交事务
        except Exception as e:
            print(e.args)
            self.conn.rollback()  # 出现异常，执行回滚操作
        finally:
            if cursor:
                cursor.close()

        return item  # 把数据传递给下一个管道

    def close_spider(self, spider):
        print('爬虫结束了...')
        if self.conn:
            self.conn.close()


class DataCleanPipeline:
    """数据清洗管道"""
    def process_item(self, item, spider):
        # 清洗数据：去除空白字符，处理空值
        if item.get('name'):
            item['name'] = item['name'].strip()
        if item.get('category'):
            item['category'] = item['category'].strip()
        if item.get('date'):
            item['date'] = item['date'].strip()

        # 过滤掉无效数据
        if not item.get('name') or item['name'] == '':
            print(f'过滤无效数据: {item}')
            return None

        return item

class GamePipeline:
    """CSV文件存储管道"""
    def __init__(self):
        self.f = None

    def open_spider(self, spider):
        # spider可以获取到settings/name等信息，然后可通过name来判断是哪个爬虫开始工作
        # if spider.name != 'demo':
        #     return
        """爬虫开始时调用"""
        print('爬虫开始了...')
        # 创建CSV文件并写入表头
        self.f = open('./game_data.csv', mode='w', encoding='utf-8', newline='')
        self.writer = csv.writer(self.f)
        self.writer.writerow(['游戏类别', '游戏名称', '发布日期'])

    def process_item(self, item, spider):
        """
        接收爬虫通过引擎传递过来的数据
        :param item: 具体的数据内容
        :param spider: 对应传递数据的爬虫程序
        :return: 返回item传递给下一个管道
        """
        print(f'爬虫进行中... 处理数据: {item}')
        # 把数据写入文件
        # 写入模式是mode='a'，表示在文件里追加，不能是w，否则文件原本的内容会被覆盖
        # 以下的这种方式效率不高，因为每传递一次数据，就要进行一次文件的打开的关闭操作
        # with open('./game_data.csv', mode='a', encoding='utf-8') as f:
        #     f.write(f'{item["category"]}, {item["name"]}, {item["date"]}\n')

        # 采取另一种方式
        # scrapy 提供了两个方法open_spider()、close_spider()，分别会在爬虫开始时和爬虫结束后调用

        # 把数据写入CSV文件
        if item.get('name') and item.get('category') and item.get('date'):
            self.writer.writerow([
                item.get('category', ''),
                item.get('name', ''),
                item.get('date', '')
            ])
            self.f.flush()  # 立即写入文件
        return item  # 把数据传递给下一个管道

    def close_spider(self, spider):
        """爬虫结束时调用"""
        print('爬虫结束了...')
        if self.f:
            self.f.close()


class JsonPipeline:
    """JSON文件存储管道"""

    def __init__(self):
        self.items = []

    def open_spider(self, spider):
        print('JSON管道开始工作...')

    def process_item(self, item, spider):
        # 将item转换为字典并添加到列表中
        item_dict = dict(item)
        self.items.append(item_dict)
        return item

    def close_spider(self, spider):
        # 将所有数据写入JSON文件
        with open('./game_data.json', 'w', encoding='utf-8') as f:
            json.dump(self.items, f, ensure_ascii=False, indent=2)
        print(f'JSON管道结束，共保存 {len(self.items)} 条数据')



class StatisticsPipeline:
    """统计管道"""

    def __init__(self):
        self.stats = {
            'total_items': 0,
            'categories': {},
            'dates': {}
        }

    def process_item(self, item, spider):
        self.stats['total_items'] += 1

        # 统计分类
        category = item.get('category', '未知')
        self.stats['categories'][category] = self.stats['categories'].get(category, 0) + 1

        # 统计日期
        date = item.get('date', '未知')
        self.stats['dates'][date] = self.stats['dates'].get(date, 0) + 1

        return item

    def close_spider(self, spider):
        print('\n=== 爬取统计信息 ===')
        print(f'总计爬取: {self.stats["total_items"]} 条数据')
        print('\n分类统计:')
        for category, count in self.stats['categories'].items():
            print(f'  {category}: {count} 个')
        print('\n日期统计:')
        for date, count in self.stats['dates'].items():
            print(f'  {date}: {count} 个')

        # 保存统计信息到文件
        with open('./statistics.json', 'w', encoding='utf-8') as f:
            json.dump(self.stats, f, ensure_ascii=False, indent=2)



# 自定义一个管道程序
class OtherPipeline:
    def process_item(self, item, spider):
        # 比如这里给传递过来的数据添加一个新的字段
        # 此时传递过来的item不再是字典，而是GameItem类对象
        # 由于GameItem类里没有定义字段new_field，所以不能使用，否则报错
        # item['new_field'] = 'hello'
        return item
