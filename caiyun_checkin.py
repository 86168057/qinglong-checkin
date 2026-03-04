"""
移动云盘(和彩云)自动签到脚本
支持：每日签到、抽奖
环境变量：
    CAIYUN_PHONE: 手机号
    CAIYUN_PASSWORD: 密码
cron: 10 0 * * *
new Env('移动云盘签到');
"""

import os
import time
import hashlib
import requests

# 环境变量
PHONE = os.getenv('CAIYUN_PHONE', '')
PASSWORD = os.getenv('CAIYUN_PASSWORD', '')

s = requests.Session()


def encrypt_password(password):
    """密码加密"""
    return hashlib.md5(password.encode()).hexdigest()


def login():
    """登录移动云盘"""
    if not PHONE or not PASSWORD:
        print("请设置环境变量 CAIYUN_PHONE 和 CAIYUN_PASSWORD")
        return None
    
    try:
        # 获取登录参数
        url = "https://caiyun.feixin.10086.cn:7071/portal/oauth2/login"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        }
        
        r = s.get(url, headers=headers)
        
        # 登录请求
        login_url = "https://caiyun.feixin.10086.cn:7071/portal/oauth2/loginSubmit.do"
        encrypted_pwd = encrypt_password(PASSWORD)
        
        data = {
            "account": PHONE,
            "password": encrypted_pwd,
            "captcha": "",
        }
        
        r = s.post(login_url, data=data, headers=headers)
        result = r.json()
        
        if result.get('resultCode') == 0 or result.get('code') == 0:
            print("登录成功")
            return s
        else:
            # 尝试另一种登录方式
            return login_v2()
            
    except Exception as e:
        print(f"登录异常: {str(e)}")
        return login_v2()


def login_v2():
    """备用登录方式"""
    try:
        url = "https://yun.139.com/orchestration/auth/login/v1.0"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Content-Type': 'application/json',
        }
        
        data = {
            "account": PHONE,
            "password": PASSWORD,
        }
        
        r = s.post(url, json=data, headers=headers)
        result = r.json()
        
        if result.get('success') or result.get('code') == 0:
            print("登录成功")
            return s
        else:
            print(f"登录失败: {result.get('message', '未知错误')}")
            return None
            
    except Exception as e:
        print(f"备用登录异常: {str(e)}")
        return None


def get_token():
    """获取访问令牌"""
    try:
        url = "https://yun.139.com/orchestration/personalCloud/token/getToken.do"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Content-Type': 'application/json',
        }
        
        r = s.post(url, headers=headers)
        result = r.json()
        return result.get('token') or result.get('data', {}).get('token')
    except:
        return None


def checkin():
    """签到"""
    session = login()
    if not session:
        return
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Content-Type': 'application/json',
        'Referer': 'https://yun.139.com/',
    }
    
    # 每日签到
    try:
        sign_url = "https://yun.139.com/orchestration/personalCloud/userSignin/v1.0"
        data = {}
        r = session.post(sign_url, json=data, headers=headers)
        result = r.json()
        
        if result.get('success') or result.get('code') == 0:
            reward = result.get('data', {}).get('rewardSize', 0)
            print(f"签到成功，获得 {reward}MB 空间")
        elif '已签到' in str(result) or 'already' in str(result).lower():
            print("今日已签到")
        else:
            print(f"签到结果: {result.get('message', str(result))}")
    except Exception as e:
        print(f"签到失败: {str(e)}")
    
    # 抽奖
    try:
        lottery_url = "https://yun.139.com/orchestration/personalCloud/lotteryDraw/v1.0"
        data = {"type": "signin"}
        r = session.post(lottery_url, json=data, headers=headers)
        result = r.json()
        
        if result.get('success'):
            prize = result.get('data', {}).get('prizeName', '未知奖励')
            print(f"抽奖获得: {prize}")
        else:
            print(f"抽奖结果: {result.get('message', '今日抽奖次数已用完')}")
    except Exception as e:
        print(f"抽奖失败: {str(e)}")
    
    # 查询空间信息
    try:
        info_url = "https://yun.139.com/orchestration/personalCloud/user/getCurrentInfo.do"
        r = session.get(info_url, headers=headers)
        result = r.json()
        if result.get('success'):
            total_size = result.get('data', {}).get('totalSpaceSize', 0)
            used_size = result.get('data', {}).get('usedSpaceSize', 0)
            total_gb = total_size / (1024 ** 3)
            used_gb = used_size / (1024 ** 3)
            print(f"云盘空间: {total_gb:.2f}GB (已用 {used_gb:.2f}GB)")
    except:
        pass


if __name__ == "__main__":
    print("=" * 50)
    print("移动云盘(和彩云)自动签到")
    print("=" * 50)
    checkin()
    print("=" * 50)
