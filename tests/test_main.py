#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
my_project_1 测试文件
"""

import unittest
from src.main import hello

class TestHello(unittest.TestCase):
    """测试 Hello World 功能"""
    
    def test_hello(self):
        """测试 hello 函数返回正确的字符串"""
        result = hello()
        self.assertEqual(result, "Hello, World!")
        print(f"✅ 测试通过：{result}")
    
    def test_hello_type(self):
        """测试 hello 函数返回字符串类型"""
        result = hello()
        self.assertIsInstance(result, str)
        print(f"✅ 类型测试通过：{type(result).__name__}")

if __name__ == "__main__":
    # 运行测试
    unittest.main(verbosity=2)
