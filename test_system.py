#!/usr/bin/env python3
"""
手写字体识别系统测试脚本
"""

import requests
import time
import json
import sys

# 配置
BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1"

def test_health_check():
    """测试健康检查"""
    print("🔍 测试健康检查...")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=10)
        if response.status_code == 200:
            print("✅ 健康检查通过")
            return True
        else:
            print(f"❌ 健康检查失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 健康检查异常: {e}")
        return False

def test_model_info():
    """测试模型信息"""
    print("🔍 测试模型信息...")
    try:
        response = requests.get(f"{API_BASE}/recognize/model-info", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 模型信息: {data.get('model_name', 'Unknown')} v{data.get('version', 'Unknown')}")
            return True
        else:
            print(f"❌ 模型信息获取失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 模型信息异常: {e}")
        return False

def test_user_registration():
    """测试用户注册"""
    print("🔍 测试用户注册...")
    try:
        user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpass123"
        }
        response = requests.post(f"{API_BASE}/users/register", json=user_data, timeout=10)
        if response.status_code == 200:
            print("✅ 用户注册成功")
            return True
        elif response.status_code == 400 and "已存在" in response.text:
            print("✅ 用户已存在（正常）")
            return True
        else:
            print(f"❌ 用户注册失败: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ 用户注册异常: {e}")
        return False

def test_user_login():
    """测试用户登录"""
    print("🔍 测试用户登录...")
    try:
        login_data = {
            "username": "testuser",
            "password": "testpass123"
        }
        response = requests.post(f"{API_BASE}/users/login", json=login_data, timeout=10)
        if response.status_code == 200:
            data = response.json()
            token = data.get('access_token')
            if token:
                print("✅ 用户登录成功")
                return token
            else:
                print("❌ 登录成功但未返回token")
                return None
        else:
            print(f"❌ 用户登录失败: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ 用户登录异常: {e}")
        return None

def test_api_key_creation(token):
    """测试API密钥创建"""
    print("🔍 测试API密钥创建...")
    try:
        headers = {"Authorization": f"Bearer {token}"}
        key_data = {"name": "test-api-key"}
        response = requests.post(f"{API_BASE}/users/api-keys", json=key_data, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            api_key = data.get('api_key')
            if api_key:
                print("✅ API密钥创建成功")
                return api_key
            else:
                print("❌ API密钥创建成功但未返回密钥")
                return None
        else:
            print(f"❌ API密钥创建失败: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ API密钥创建异常: {e}")
        return None

def test_recognition_with_api_key(api_key):
    """测试使用API密钥的识别功能"""
    print("🔍 测试API密钥识别功能...")
    try:
        headers = {"Authorization": f"Bearer {api_key}"}
        
        # 测试健康检查
        response = requests.get(f"{API_BASE}/recognize/health", headers=headers, timeout=10)
        if response.status_code == 200:
            print("✅ API密钥识别健康检查通过")
            return True
        else:
            print(f"❌ API密钥识别健康检查失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ API密钥识别异常: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 开始手写字体识别系统测试...")
    print("=" * 50)
    
    tests = [
        ("健康检查", test_health_check),
        ("模型信息", test_model_info),
        ("用户注册", test_user_registration),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}")
        if test_func():
            passed += 1
        time.sleep(1)
    
    # 测试登录和API密钥
    print(f"\n📋 用户登录")
    token = test_user_login()
    if token:
        passed += 1
        print(f"\n📋 API密钥创建")
        api_key = test_api_key_creation(token)
        if api_key:
            passed += 1
            print(f"\n📋 API密钥识别测试")
            if test_recognition_with_api_key(api_key):
                passed += 1
        else:
            total += 1
    else:
        total += 2
    
    print("\n" + "=" * 50)
    print(f"📊 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过！系统运行正常。")
        print("\n🌐 访问地址:")
        print("   前端应用: http://localhost:3000")
        print("   API文档: http://localhost:8000/docs")
        print("   健康检查: http://localhost:8000/health")
        return 0
    else:
        print("❌ 部分测试失败，请检查系统状态。")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 