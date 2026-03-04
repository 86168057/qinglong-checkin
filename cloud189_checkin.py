"""
天翼云盘自动签到脚本
支持：每日签到、签到抽奖
环境变量：
    CLOUD189_PHONE: 手机号
    CLOUD189_PASSWORD: 密码
cron: 5 0 * * *
new Env('天翼云盘签到');
"""

import os
import re
import time
import base64
import hashlib
import requests

# 环境变量
PHONE = os.getenv('CLOUD189_PHONE', '')
PASSWORD = os.getenv('CLOUD189_PASSWORD', '')

# RSA加密相关
BI_RM = list("0123456789abcdefghijklmnopqrstuvwxyz")
B64MAP = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"

s = requests.Session()


def int2char(a):
    return BI_RM[a]


def b64tohex(a):
    d = ""
    e = 0
    c = 0
    for i in range(len(a)):
        if list(a)[i] != "=":
            v = B64MAP.index(list(a)[i])
            if e == 0:
                e = 1
                d += int2char(v >> 2)
                c = 3 & v
            elif e == 1:
                e = 2
                d += int2char(c << 2 | v >> 4)
                c = 15 & v
            elif e == 2:
                e = 3
                d += int2char(c << 4 | v >> 2)
                c = 3 & v
            else:
                e = 0
                d += int2char(c << 6 | v)
                c = 15 & v
    if e == 1:
        d += int2char(c << 2)
    return d


def rsa_encode(j_rsakey, string):
    """RSA加密"""
    try:
        import rsa
    except ImportError:
        print("请安装rsa库: pip install rsa")
        return None
    
    rsa_key = f"-----BEGIN PUBLIC KEY-----\n{j_rsakey}\n-----END PUBLIC KEY-----"
    pubkey = rsa.PublicKey.load_pkcs1_openssl_pem(rsa_key.encode())
    result = b64tohex((base64.b64encode(rsa.encrypt(f'{string}'.encode(), pubkey))).decode())
    return result


def login():
    """登录天翼云盘"""
    if not PHONE or not PASSWORD:
        print("请设置环境变量 CLOUD189_PHONE 和 CLOUD189_PASSWORD")
        return None
    
    url_token = "https://m.cloud.189.cn/udb/udb_login.jsp?pageId=1&pageKey=default&clientType=wap&redirectURL=https://m.cloud.189.cn/zhuanti/2021/shakeLottery/index.html"
    
    try:
        r = s.get(url_token)
        pattern = r"https?://[^\s'\"]+"
        match = re.search(pattern, r.text)
        if not match:
            print("登录失败：未找到登录URL")
            return None
        
        url = match.group()
        r = s.get(url)
        
        pattern = r"<a id=\"j-tab-login-link\"[^>]*href=\"([^\"]+)\""
        match = re.search(pattern, r.text)
        if not match:
            print("登录失败：未找到登录链接")
            return None
        
        href = match.group(1)
        r = s.get(href)
        
        captcha_token = re.findall(r"captchaToken' value='(.+?)'", r.text)[0]
        lt = re.findall(r'lt = "(.+?)"', r.text)[0]
        return_url = re.findall(r"returnUrl= '(.+?)'", r.text)[0]
        param_id = re.findall(r'paramId = "(.+?)"', r.text)[0]
        j_rsakey = re.findall(r'j_rsaKey" value="(\S+)"', r.text, re.M)[0]
        
        s.headers.update({"lt": lt})
        
        username_rsa = rsa_encode(j_rsakey, PHONE)
        password_rsa = rsa_encode(j_rsakey, PASSWORD)
        
        if not username_rsa or not password_rsa:
            print("RSA加密失败")
            return None
        
        url = "https://open.e.189.cn/api/logbox/oauth2/loginSubmit.do"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:74.0) Gecko/20100101 Firefox/76.0',
            'Referer': 'https://open.e.189.cn/',
        }
        data = {
            "appKey": "cloud",
            "accountType": '01',
            "userName": f"{{RSA}}{username_rsa}",
            "password": f"{{RSA}}{password_rsa}",
            "validateCode": "",
            "captchaToken": captcha_token,
            "returnUrl": return_url,
            "mailSuffix": "@189.cn",
            "paramId": param_id
        }
        
        r = s.post(url, data=data, headers=headers, timeout=10)
        result = r.json()
        
        if result.get('result') == 0:
            print(f"登录成功: {result.get('msg', 'OK')}")
            redirect_url = result.get('toUrl')
            s.get(redirect_url)
            return s
        else:
            print(f"登录失败: {result.get('msg', '未知错误')}")
            return None
            
    except Exception as e:
        print(f"登录异常: {str(e)}")
        return None


def checkin():
    """签到和抽奖"""
    session = login()
    if not session:
        return
    
    rand = str(round(time.time() * 1000))
    headers = {
        'User-Agent': 'Mozilla/5.0 (Linux; Android 5.1.1; SM-G930K Build/NRD90M; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/74.0.3729.136 Mobile Safari/537.36 Ecloud/8.6.3 Android/22 clientId/355325117317828 clientModel/SM-G930K imsi/460071114317824 clientChannelId/qq proVersion/1.0.6',
        "Referer": "https://m.cloud.189.cn/zhuanti/2016/sign/index.jsp?albumBackupOpened=1",
        "Host": "m.cloud.189.cn",
        "Accept-Encoding": "gzip, deflate",
    }
    
    # 签到
    sign_url = f'https://api.cloud.189.cn/mkt/userSign.action?rand={rand}&clientType=TELEANDROID&version=8.6.3&model=SM-G930K'
    try:
        response = session.get(sign_url, headers=headers)
        result = response.json()
        netdisk_bonus = result.get('netdiskBonus', 0)
        if result.get('isSign') == "false":
            print(f"签到成功，获得 {netdisk_bonus}MB 空间")
        else:
            print(f"今日已签到，签到获得 {netdisk_bonus}MB 空间")
    except Exception as e:
        print(f"签到失败: {str(e)}")
    
    # 抽奖
    draw_urls = [
        ('签到抽奖', f'https://m.cloud.189.cn/v2/drawPrizeMarketDetails.action?taskId=TASK_SIGNIN&activityId=ACT_SIGNIN'),
        ('拍照抽奖', f'https://m.cloud.189.cn/v2/drawPrizeMarketDetails.action?taskId=TASK_SIGNIN_PHOTOS&activityId=ACT_SIGNIN'),
        ('活动抽奖', f'https://m.cloud.189.cn/v2/drawPrizeMarketDetails.action?taskId=TASK_2022_FLDFS_KJ&activityId=ACT_SIGNIN'),
    ]
    
    for name, url in draw_urls:
        try:
            response = session.get(url, headers=headers)
            if "errorCode" in response.text:
                print(f"{name}: 次数已用完或失败")
            else:
                description = response.json().get('description', '未知奖励')
                print(f"{name}获得: {description}")
        except Exception as e:
            print(f"{name}失败: {str(e)}")


if __name__ == "__main__":
    print("=" * 50)
    print("天翼云盘自动签到")
    print("=" * 50)
    checkin()
    print("=" * 50)
