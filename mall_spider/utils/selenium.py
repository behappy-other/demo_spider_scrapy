#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2025/9/12
# @File    : selenium.py
# @Software: IntelliJ IDEA

__author__ = 'xiaowu'

from selenium import webdriver
from selenium.webdriver.chrome.webdriver import WebDriver

from selenium.webdriver.chrome.options import Options as Chrome_Options
from selenium.webdriver.chrome.service import Service as ChromeService

selenium_hub = "D:/Software/chromedriver-win64/chromedriver.exe"

class SeleniumUtil(object):

    def __init__(self):
        chrome_options = Chrome_Options()
        prefs = {'profile.default_content_settings.popups': 0}
        chrome_options.add_experimental_option('prefs', prefs)
        chrome_options.add_argument('--ignore-certificate-errors')
        chrome_options.add_argument('--disable-gpu')
        # 隐藏滚动条, 应对一些特殊页面
        chrome_options.add_argument('--hide-scrollbars')
        chrome_capabilities = webdriver.DesiredCapabilities.CHROME.copy()
        chrome_capabilities.update(chrome_options.to_capabilities())
        service = ChromeService(executable_path=selenium_hub)
        self.browser:WebDriver = webdriver.Chrome(service=service, options=chrome_options, keep_alive=False)

