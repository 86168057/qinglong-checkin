#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网盘签到脚本合集
支持：天翼云盘、移动云盘(和彩云)、夸克网盘

使用方法：
1. 在青龙面板添加仓库：ql repo https://github.com/86168057/qinglong-checkin.git
2. 配置环境变量：
   - CLOUD189_PHONE / CLOUD189_PASSWORD (天翼云盘)
   - CAIYUN_PHONE / CAIYUN_PASSWORD (移动云盘)
   - QUARK_COOKIE (夸克网盘)

定时任务：
天翼云盘签到: 5 0 * * *
移动云盘签到: 10 0 * * *
夸克网盘签到: 15 0 * * *
"""

if __name__ == "__main__":
    print(__doc__)
