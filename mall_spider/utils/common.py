#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2025/9/12
# @File    : common.py
# @Software: IntelliJ IDEA

__author__ = 'xiaowu'


class CookieUtil(object):

    @staticmethod
    def parse_cookie_string_to_dict(cookie_string):
        """
        Parses a cookie string and converts it into a dictionary.
        Args:
            cookie_string (str): The raw cookie string.
        Returns:
            dict: A dictionary of key-value pairs representing the cookies.
        """
        cookie_dict = {}
        # Check if the string is valid and not empty
        if not isinstance(cookie_string, str) or not cookie_string:
            return cookie_dict
        # Split the string by '; ' to get individual key=value pairs
        pairs = cookie_string.split('; ')
        for pair in pairs:
            # Split each pair at the first occurrence of '='
            parts = pair.split('=', 1)
            if len(parts) == 2:
                key, value = parts
                # Clean up leading/trailing whitespace and store
                cookie_dict[key.strip()] = value.strip()
        return cookie_dict
