#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
抽奖活动系统测试脚本
用于测试系统的基本功能
"""

import json
import requests
from datetime import datetime, timedelta

BASE_URL = "http://localhost:5000"

def test_api():
    print("=" * 60)
    print("抽奖活动系统 API 测试")
    print("=" * 60)
    
    headers = {"Content-Type": "application/json"}
    
    print("\n1. 测试用户注册...")
    register_data = {
        "username": f"testuser_{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "password": "testpassword123",
        "email": f"test_{datetime.now().strftime('%Y%m%d%H%M%S')}@example.com"
    }
    try:
        response = requests.post(f"{BASE_URL}/api/auth/register", 
                                headers=headers, 
                                data=json.dumps(register_data))
        print(f"   状态码: {response.status_code}")
        if response.status_code == 201:
            print("   ✓ 用户注册成功")
            user_data = response.json()
            print(f"   用户ID: {user_data['user']['id']}")
        else:
            print(f"   ✗ 注册失败: {response.json()}")
    except Exception as e:
        print(f"   ✗ 请求失败: {e}")
    
    print("\n2. 测试用户登录...")
    login_data = {
        "username": register_data["username"],
        "password": "testpassword123"
    }
    try:
        response = requests.post(f"{BASE_URL}/api/auth/login", 
                                headers=headers, 
                                data=json.dumps(login_data))
        print(f"   状态码: {response.status_code}")
        if response.status_code == 200:
            print("   ✓ 用户登录成功")
            login_result = response.json()
            access_token = login_result["access_token"]
            print(f"   Access Token 获取成功")
            
            auth_headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {access_token}"
            }
        else:
            print(f"   ✗ 登录失败: {response.json()}")
            return
    except Exception as e:
        print(f"   ✗ 请求失败: {e}")
        return
    
    print("\n3. 测试获取奖品列表...")
    try:
        response = requests.get(f"{BASE_URL}/api/prizes", headers=headers)
        print(f"   状态码: {response.status_code}")
        if response.status_code == 200:
            prizes = response.json()
            print(f"   ✓ 获取奖品列表成功，共 {prizes['total']} 个奖品")
        else:
            print(f"   ✗ 获取失败: {response.json()}")
    except Exception as e:
        print(f"   ✗ 请求失败: {e}")
    
    print("\n4. 测试获取抽奖规则...")
    try:
        response = requests.get(f"{BASE_URL}/api/rules/active", headers=headers)
        print(f"   状态码: {response.status_code}")
        if response.status_code == 200:
            rules = response.json()
            print(f"   ✓ 获取激活规则成功，共 {len(rules['rules'])} 个规则")
        else:
            print(f"   ✗ 获取失败: {response.json()}")
    except Exception as e:
        print(f"   ✗ 请求失败: {e}")
    
    print("\n5. 测试检查参与次数限制...")
    try:
        response = requests.get(f"{BASE_URL}/api/lottery/check-limit", headers=auth_headers)
        print(f"   状态码: {response.status_code}")
        if response.status_code == 200:
            limit_info = response.json()
            print(f"   ✓ 获取限制信息成功")
            print(f"   今日剩余次数: {limit_info['daily_remaining']}")
            print(f"   是否可以参与: {limit_info['can_participate']}")
        else:
            print(f"   ✗ 获取失败: {response.json()}")
    except Exception as e:
        print(f"   ✗ 请求失败: {e}")
    
    print("\n6. 测试获取我的统计信息...")
    try:
        response = requests.get(f"{BASE_URL}/api/statistics/my-stats", headers=auth_headers)
        print(f"   状态码: {response.status_code}")
        if response.status_code == 200:
            stats = response.json()
            print(f"   ✓ 获取我的统计成功")
            print(f"   总参与次数: {stats['my_statistics']['total_participations']}")
            print(f"   总中奖次数: {stats['my_statistics']['total_winnings']}")
        else:
            print(f"   ✗ 获取失败: {response.json()}")
    except Exception as e:
        print(f"   ✗ 请求失败: {e}")
    
    print("\n" + "=" * 60)
    print("测试完成!")
    print("=" * 60)
    print("\n注意: 部分功能需要管理员权限或测试数据才能完整测试。")
    print("请确保服务器已启动: python app.py")

if __name__ == "__main__":
    test_api()
