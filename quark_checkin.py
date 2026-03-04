"""
夸克网盘自动签到脚本
支持：每日签到、领取空间
环境变量：
    QUARK_COOKIE: 夸克网盘Cookie
cron: 15 0 * * *
new Env('夸克网盘签到');
"""

import os
import time
import requests

# 环境变量
COOKIE = os.getenv('QUARK_COOKIE', '')

s = requests.Session()


def checkin():
    """签到"""
    if not COOKIE:
        print("请设置环境变量 QUARK_COOKIE")
        return
    
    # 解析Cookie
    cookies = {}
    for item in COOKIE.split(';'):
        item = item.strip()
        if '=' in item:
            key, value = item.split('=', 1)
            cookies[key.strip()] = value.strip()
    
    s.cookies.update(cookies)
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Referer': 'https://pan.quark.cn/',
        'Origin': 'https://pan.quark.cn',
        'Content-Type': 'application/json',
    }
    
    # 查询用户信息
    try:
        user_url = "https://pan.quark.cn/user/info"
        r = s.get(user_url, headers=headers)
        result = r.json()
        if result.get('status') == 200 or result.get('data'):
            nickname = result.get('data', {}).get('nickname', '用户')
            print(f"登录成功: {nickname}")
        else:
            print(f"登录失败，请检查Cookie是否有效")
            return
    except Exception as e:
        print(f"获取用户信息失败: {str(e)}")
        return
    
    # 每日签到
    try:
        sign_url = "https://pan.quark.cn/growth/signin"
        r = s.post(sign_url, headers=headers, json={})
        result = r.json()
        
        if result.get('status') == 200 or result.get('data'):
            sign_data = result.get('data', {})
            reward = sign_data.get('reward', 0)
            continuous = sign_data.get('continuous', 0)
            print(f"签到成功，获得 {reward}MB 空间，连续签到 {continuous} 天")
        elif result.get('code') == 4001 or '已签到' in str(result):
            print("今日已签到")
        else:
            print(f"签到结果: {result.get('message', str(result))}")
    except Exception as e:
        print(f"签到失败: {str(e)}")
    
    # 领取签到奖励
    try:
        bonus_url = "https://pan.quark.cn/growth/signin/bonus"
        r = s.post(bonus_url, headers=headers, json={})
        result = r.json()
        
        if result.get('status') == 200 or result.get('data'):
            bonus = result.get('data', {}).get('reward', 0)
            print(f"领取签到奖励: {bonus}MB")
        else:
            # 已经领取过了
            pass
    except:
        pass
    
    # 查询空间信息
    try:
        info_url = "https://pan.quark.cn/user/info"
        r = s.get(info_url, headers=headers)
        result = r.json()
        if result.get('data'):
            total_size = result['data'].get('total_space', 0)
            used_size = result['data'].get('used_space', 0)
            total_gb = total_size / (1024 ** 3)
            used_gb = used_size / (1024 ** 3)
            print(f"网盘空间: {total_gb:.2f}GB (已用 {used_gb:.2f}GB)")
    except:
        pass


if __name__ == "__main__":
    print("=" * 50)
    print("夸克网盘自动签到")
    print("=" * 50)
    checkin()
    print("=" * 50)
