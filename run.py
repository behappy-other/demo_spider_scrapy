#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2025/7/10
# @File    : run_demo.py
# @Software: IntelliJ IDEA

__author__ = 'xiaowu'

#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import subprocess


def check_dependencies():
    """检查并安装依赖"""
    print("🔍 检查项目依赖...")

    try:
        import scrapy
        print(f"✅ Scrapy已安装，版本: {scrapy.version_info}")
    except ImportError:
        print("📦 正在安装Scrapy...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
                       check=True, capture_output=True)
        print("✅ 依赖安装完成")


def run_spider(spider_name):
    """运行指定的爬虫"""
    print(f"\n🕷️  正在运行爬虫: {spider_name}")

    try:
        # 运行爬虫
        from scrapy.crawler import CrawlerProcess
        from scrapy.utils.project import get_project_settings

        settings = get_project_settings()

        process = CrawlerProcess(settings)
        process.crawl(spider_name)
        # 这里可以断点调试
        process.start()
        return True
    except Exception as e:
        print(f"❌ 运行出错: {e}")
        return False

def main():
    # 检查依赖
    check_dependencies()
    # 运行爬虫
    run_spider("jd_category")



if __name__ == "__main__":
    main()
