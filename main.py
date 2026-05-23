#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书自动评论系统 - 主程序（直接调用版本）
"""

import asyncio
import os
import shutil
import pathlib
import random
import json
import sys

# 导入 xiaohongshu_mcp 模块中的核心函数
# 需要在导入前设置好环境变量
import xiaohongshu_mcp as mcp_module


# ============================================
# 打包环境检测与路径配置
# ============================================
def get_app_directories():
    """
    获取应用运行目录和用户数据目录
    """
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        # 运行在 PyInstaller 打包环境中
        bundle_dir = sys._MEIPASS
        user_data_dir = os.path.expanduser('~/Library/Application Support/XiaohongshuAutoComment')
        os.makedirs(user_data_dir, exist_ok=True)
        config_file = os.path.join(user_data_dir, 'config.json')
        browser_data_dir = os.path.join(user_data_dir, 'browser_data')
        return bundle_dir, user_data_dir, config_file, browser_data_dir
    else:
        # 开发环境
        current_dir = os.path.dirname(os.path.abspath(__file__))
        return current_dir, current_dir, os.path.join(current_dir, "config.json"), os.path.join(current_dir, "browser_data")


# 执行路径配置
BUNDLE_DIR, USER_DATA_DIR, CONFIG_FILE_PATH, BROWSER_DATA_DIR = get_app_directories()

# 更新 mcp_module 中的路径
mcp_module.BROWSER_DATA_DIR = BROWSER_DATA_DIR


def load_config():
    """
    从 config.json 加载配置文件
    如果文件不存在，返回默认配置
    """
    config_path = CONFIG_FILE_PATH

    # 默认配置
    default_config = {
        "keywords": "找学习搭子",
        "comment_delay_minutes": 15,
        "comments": [
            "这不就是我本人吗？😭 之前一个人学也这样，后来找到了一起学的伙伴，真的效率翻倍！",
            "太真实了博主！我也是考研党，孤独感真的要命...后来终于找到组织了，一起学真的不一样",
            "找搭子真的好难啊😮‍💨 试了好几个方法终于找到了，虽然花点时间但真的值得"
        ]
    }

    # 如果配置文件存在，读取并合并
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                user_config = json.load(f)
                default_config.update(user_config)
                print(f"✅ 已加载配置文件: {config_path}")
        except Exception as e:
            print(f"⚠️ 读取配置文件失败，使用默认配置: {e}")

    return default_config


# 全局配置变量
CONFIG = load_config()


def generate_comment() -> str:
    """
    从配置文件的评论列表中随机选取一条作为评论
    """
    try:
        comments = CONFIG.get("comments", [])
        if not comments:
            return "默认评论：内容很棒！"
        comment = random.choice(comments)
        print(f"随机选择的评论: {comment}")
        return comment
    except Exception as e:
        print(f"生成评论时出错: {e}")
        return CONFIG.get("comments", ["默认评论"])[0] if CONFIG.get("comments") else "默认评论"


def clear_browser_data():
    """
    清理浏览器数据目录，确保每次运行都重新登录
    """
    print("🧹 正在清理浏览器数据目录...")
    browser_data_dir = BROWSER_DATA_DIR

    try:
        if os.path.exists(browser_data_dir):
            # 删除整个浏览器数据目录
            shutil.rmtree(browser_data_dir)
            print(f"✅ 成功删除浏览器数据目录: {browser_data_dir}")

        # 重新创建空目录
        pathlib.Path(browser_data_dir).mkdir(parents=True, exist_ok=True)
        print(f"✅ 重新创建浏览器数据目录: {browser_data_dir}")
        return True
    except Exception as e:
        print(f"❌ 清理浏览器数据时出错: {type(e).__name__}: {str(e)}")
        return False


async def main():
    print("正在启动小红书自动评论系统...")

    # 如需切换账号，取消下一行注释后运行一次，再注释回来
    # clear_browser_data()

    try:
        # ========== 1. 确保浏览器已启动并登录 ==========
        print("\n🔐 检查登录状态...")
        login_result = await mcp_module.login()
        print(f"✅ 登录检查结果: {login_result}")

        # ========== 2. 搜索笔记 ==========
        keywords = CONFIG.get("keywords", "找学习搭子")
        num = 15  # 固定搜索15篇笔记

        print(f"\n🔄 调用search_notes工具搜索关键词为\"{keywords}\"的{num}篇笔记...")
        print("请在搜索框出现所选关键词并搜索后快速筛选最新笔记！！！")

        search_result = await mcp_module.search_notes(keywords=keywords, limit=num, sort_by="time")
        print(f"✅ 搜索结果获取成功！")

        # ========== 3. 解析搜索结果，提取链接 ==========
        print("\n🔍 解析搜索结果，提取链接...")
        text = search_result
        lines = text.split('\n')

        lines_urls = [line for line in lines if "链接: " in line]
        lines_urls = [line.replace("链接: ", "").strip() for line in lines_urls]
        print(f"提取的链接为: {lines_urls}")

        # ========== 4. 为每篇笔记发布评论 ==========
        for index in range(len(lines_urls)):
            print(f"\n📱 正在为第{index+1}篇笔记生成评论 url:{lines_urls[index]}")
            comment = generate_comment()

            # 发布评论
            print(f"💬 准备发布评论: {comment}")
            try:
                post_result = await mcp_module.post_comment(url=lines_urls[index], comment=comment)
                print(post_result)

                # 添加随机延迟时间，避免过于频繁
                # 在配置的分钟数基础上 ±40% 随机波动，更接近真人行为
                base_delay = CONFIG.get("comment_delay_minutes", 15) * 60
                random_delay = base_delay * random.uniform(0.6, 1.4)
                jitter = random.uniform(-10, 10)  # 额外 ±10秒抖动
                final_delay = random_delay + jitter
                print(f"⏰ 等待 {final_delay:.1f} 秒（约 {final_delay/60:.1f} 分钟）后继续下一条评论...")
                await asyncio.sleep(final_delay)

            except Exception as e:
                print(f"❌ 评论发布失败: {type(e).__name__}: {str(e)}")
                # 继续处理下一篇笔记
                continue

    except Exception as e:
        print(f"❌ 发生错误: {type(e).__name__}: {str(e)}")
        import traceback
        print(f"完整错误堆栈:\n{traceback.format_exc()}")


if __name__ == "__main__":
    print("小红书自动评论系统启动...")
    asyncio.run(main())
