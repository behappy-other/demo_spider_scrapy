#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2025/7/10
# @File    : run_demo.py
# @Software: IntelliJ IDEA

__author__ = 'xiaowu'

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scrapy框架演示脚本
展示博客中介绍的所有核心功能
"""

import os
import sys
import subprocess
import time
import json
from pathlib import Path


def print_banner():
    """打印项目横幅"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                    Scrapy框架完整演示项目                      ║
║                                                              ║
║  基于CSDN博客教程：超详细的Scrapy框架的基本使用教程             ║
║                                                              ║
║  功能演示：                                                   ║
║  ✓ Scrapy项目结构                                            ║
║  ✓ 爬虫程序编写                                              ║
║  ✓ 数据管道处理                                              ║
║  ✓ Item数据格式                                              ║
║  ✓ 多种数据存储方式                                          ║
║  ✓ 配置文件管理                                              ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def check_dependencies():
    """检查并安装依赖"""
    print("🔍 检查项目依赖...")

    try:
        import scrapy
        print(f"✅ Scrapy已安装，版本: {scrapy.__version__}")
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


def show_project_structure():
    """显示项目结构"""
    print("\n📁 项目结构:")

    structure = """
scrapy-demo/
├── scrapy.cfg              # Scrapy配置文件
├── requirements.txt        # 项目依赖
├── run_demo.py            # 演示脚本
└── game/                  # 项目包
    ├── __init__.py
    ├── items.py           # 数据项定义
    ├── pipelines.py       # 数据管道
    ├── settings.py        # 项目设置
    └── spiders/           # 爬虫目录
        ├── __init__.py
        └── game_4399.py   # 游戏爬虫
    """
    print(structure)


def show_scrapy_workflow():
    """显示Scrapy工作流程"""
    print("\n🔄 Scrapy工作流程:")

    workflow = """
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   爬虫      │───▶│   引擎      │───▶│  调度器     │
│  (Spider)   │    │  (Engine)   │    │(Scheduler)  │
└─────────────┘    └─────────────┘    └─────────────┘
       ▲                   │                   │
       │                   ▼                   ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   管道      │◀───│   引擎      │◀───│  下载器     │
│ (Pipeline)  │    │  (Engine)   │    │(Downloader) │
└─────────────┘    └─────────────┘    └─────────────┘

工作流程说明：
1. 爬虫提供初始URL给引擎
2. 引擎将URL封装成Request发送给调度器
3. 调度器排队并返回Request给引擎
4. 引擎将Request发送给下载器
5. 下载器下载页面并返回Response给引擎
6. 引擎将Response发送给爬虫解析
7. 爬虫解析数据并通过引擎发送给管道存储
    """
    print(workflow)


def show_files_content():
    """显示生成的文件内容"""
    print("\n📄 查看生成的数据文件:")

    # 查看CSV文件
    csv_file = "game_data.csv"
    if os.path.exists(csv_file):
        print(f"\n📊 CSV文件内容 ({csv_file}):")
        with open(csv_file, 'r+', encoding='utf-8') as f:
            lines = f.readlines()[:10]  # 只显示前10行
            for i, line in enumerate(lines, 1):
                print(f"  {i:2d}. {line.strip()}")
            if len(f.readlines()) > 10:
                print("     ... (更多数据)")

    # 查看JSON文件
    json_files = [f for f in os.listdir('.') if f.startswith('output_') and f.endswith('.json')]
    for json_file in json_files:
        print(f"\n📋 JSON文件内容 ({json_file}):")
        try:
            with open(json_file, 'r+', encoding='utf-8') as f:
                data = json.load(f)
                for i, item in enumerate(data[:5], 1):  # 只显示前5条
                    print(f"  {i}. {item}")
                if len(data) > 5:
                    print(f"     ... (共{len(data)}条数据)")
        except Exception as e:
            print(f"     读取失败: {e}")

    # 查看统计文件
    stats_file = "statistics.json"
    if os.path.exists(stats_file):
        print(f"\n📈 统计信息 ({stats_file}):")
        try:
            with open(stats_file, 'r', encoding='utf-8') as f:
                stats = json.load(f)
                for key, value in stats.items():
                    print(f"  {key}: {value}")
        except Exception as e:
            print(f"     读取失败: {e}")


def main():
    """主函数"""
    print_banner()

    # 检查依赖
    check_dependencies()

    # 显示项目结构
    show_project_structure()

    # 显示工作流程
    show_scrapy_workflow()

    print("\n" + "="*60)
    print("🚀 开始运行Scrapy爬虫演示")
    print("="*60)

    # 运行演示爬虫（生成测试数据）
    print("\n1️⃣  运行演示爬虫（生成测试数据）")
    success1 = run_spider("demo")

    # 运行名言爬虫
    # print("\n2️⃣  运行名言爬虫（在线数据）")
    # success2 = run_spider("quotes")
    #
    # # 尝试运行4399爬虫（可能因为网络问题失败）
    # print("\n3️⃣  尝试运行4399游戏爬虫")
    # success3 = run_spider("game_4399")

    # 显示结果
    print("\n" + "="*60)
    print("📊 运行结果总结")
    print("="*60)

    results = [
        ("演示爬虫", success1),
        # ("名言爬虫", success2),
        # ("4399游戏爬虫", success3)
    ]

    for name, success in results:
        status = "✅ 成功" if success else "❌ 失败"
        print(f"  {name}: {status}")

    # 显示生成的文件
    show_files_content()

    print("\n" + "="*60)
    print("🎉 Scrapy框架演示完成！")
    print("="*60)

    print("\n📚 学习要点总结:")
    print("  1. Scrapy项目结构和配置")
    print("  2. 爬虫程序的编写方法")
    print("  3. Item数据格式的使用")
    print("  4. Pipeline管道的数据处理")
    print("  5. 多种数据存储方式")
    print("  6. 项目配置和优化")


if __name__ == "__main__":
    main()
