- pip install -i https://pypi.douban.com/simple/ scrapy  安装scrapy
- scrapy startproject mall_spider  创建mall_spider项目
- scrapy genspider jd_category https://dc.3.cn/category/get  创建分类爬虫
- scrapy genspider --list  查看爬虫生成模板
- scrapy genspider -t crawl lagou www.lagou.com   创建全站爬虫
- pip freeze > requirements.txt 生成依赖到文件
- pip install -r requirements.txt 一键安装依赖
- scrapy shell http://blog.jobbole.com/       可以在脚本中调试xpath或者chrome浏览器右键copy xpath,chrome浏览器右键copy selector
- scrapy shell -s USER_AGENT="Mozilla/5.0 (Windows NT 6.1; WOW64; rv:51.0) Gecko/20100101 Firefox/51.0" https://www.zhihu.com/question/56320032


![img.png](img.png)
