# -*- coding: utf-8 -*-
"""
小红书自动化核心模块
移除 fastmcp 依赖，直接提供异步函数
"""

import asyncio
import os
import random
import sys
from datetime import datetime
from playwright.async_api import async_playwright

# ============================================
# 打包环境检测与路径配置
# ============================================
def setup_bundled_environment():
    """
    检测是否在打包环境中运行，并配置相应路径
    """
    # 检测是否在 PyInstaller 打包环境中
    if getattr(sys, 'frozen', False):
        # 运行在打包环境中
        if hasattr(sys, '_MEIPASS'):
            # macOS .app bundle
            # sys._MEIPASS 指向 Contents/Resources
            bundle_dir = sys._MEIPASS

            if sys.platform == 'darwin':
                # macOS: 浏览器在 Contents/MacOS/ms-playwright
                # bundle_dir = .../小红书自动评论.app/Contents/Resources
                # contents_dir = .../小红书自动评论.app/Contents
                contents_dir = os.path.dirname(bundle_dir)
                browsers_path = os.path.join(contents_dir, 'MacOS', 'ms-playwright')
            else:
                browsers_path = os.path.join(bundle_dir, 'ms-playwright')

            os.environ['PLAYWRIGHT_BROWSERS_PATH'] = browsers_path
            # 设置浏览器数据目录到用户目录
            user_data_dir = os.path.expanduser('~/Library/Application Support/XiaohongshuAutoComment')
            return bundle_dir, user_data_dir, True
    # 开发环境
    return None, None, False

# 执行环境设置
BUNDLE_DIR, USER_DATA_DIR, IS_BUNDLED = setup_bundled_environment()

# 全局变量
if IS_BUNDLED:
    BROWSER_DATA_DIR = os.path.join(USER_DATA_DIR, "browser_data")
else:
    # 开发环境路径
    BROWSER_DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "browser_data")

# 确保目录存在
os.makedirs(BROWSER_DATA_DIR, exist_ok=True)

# 用于存储浏览器上下文，以便在不同方法之间共享
browser_context = None
main_page = None
is_logged_in = False


def process_url(url: str) -> str:
    """处理URL，确保格式正确并保留所有参数"""
    processed_url = url.strip()

    # 移除可能的@符号前缀
    if processed_url.startswith('@'):
        processed_url = processed_url[1:]

    # 确保URL使用https协议
    if processed_url.startswith('http://'):
        processed_url = 'https://' + processed_url[7:]
    elif not processed_url.startswith('https://'):
        processed_url = 'https://' + processed_url

    # 如果URL不包含www.xiaohongshu.com，则添加它
    if 'xiaohongshu.com' in processed_url and 'www.xiaohongshu.com' not in processed_url:
        processed_url = processed_url.replace('xiaohongshu.com', 'www.xiaohongshu.com')

    return processed_url


async def ensure_browser():
    """确保浏览器已启动并登录"""
    global browser_context, main_page, is_logged_in

    if browser_context is None:
        # 启动浏览器
        playwright_instance = await async_playwright().start()

        # 使用持久化上下文来保存用户状态
        browser_context = await playwright_instance.chromium.launch_persistent_context(
            user_data_dir=BROWSER_DATA_DIR,
            headless=False,  # 非隐藏模式，方便用户登录
            viewport={"width": 1280, "height": 800},
            timeout=60000
        )

        # 创建一个新页面
        if browser_context.pages:
            main_page = browser_context.pages[0]
        else:
            main_page = await browser_context.new_page()

        # 设置页面级别的超时时间
        main_page.set_default_timeout(60000)

    # 检查登录状态
    if not is_logged_in:
        # 访问小红书首页
        if main_page:
            await main_page.goto("https://www.xiaohongshu.com", timeout=60000)
            await asyncio.sleep(3)

            # 检查是否已登录
            login_elements = await main_page.query_selector_all('text="登录"') if main_page else []
            if login_elements:
                return False  # 需要登录
            else:
                is_logged_in = True
                return True  # 已登录
        else:
            return False  # main_page为None，需要重新初始化

    return True


async def login() -> str:
    """登录小红书账号"""
    global is_logged_in

    await ensure_browser()

    if is_logged_in:
        return "已登录小红书账号"

    # 访问小红书登录页面
    if not main_page:
        return "浏览器初始化失败，请重试"

    await main_page.goto("https://www.xiaohongshu.com", timeout=60000)
    await asyncio.sleep(3)

    # 查找登录按钮并点击
    login_elements = await main_page.query_selector_all('text="登录"') if main_page else []
    if login_elements:
        await login_elements[0].click()

        # 提示用户手动登录
        print("请在打开的浏览器窗口中完成登录操作。登录成功后，系统将自动继续。")

        # 等待用户登录成功
        max_wait_time = 180  # 等待3分钟
        wait_interval = 5
        waited_time = 0

        while waited_time < max_wait_time:
            still_login = await main_page.query_selector_all('text="登录"')
            if not still_login:
                is_logged_in = True
                await asyncio.sleep(2)  # 等待页面加载
                return "登录成功！"

            # 继续等待
            await asyncio.sleep(wait_interval)
            waited_time += wait_interval

        return "登录等待超时。请重试或手动登录后再使用其他功能。"
    else:
        is_logged_in = True
        return "已登录小红书账号"


async def search_notes(keywords: str, limit: int = 15, sort_by: str = "time") -> str:
    """根据关键词搜索笔记

    Args:
        keywords: 搜索关键词
        limit: 返回结果数量限制（固定15）
        sort_by: 排序方式（固定time）
    """
    login_status = await ensure_browser()
    if not login_status:
        return "请先登录小红书账号"

    if not main_page:
        return "浏览器初始化失败，请重试"

    # 构建搜索URL并访问
    search_url = f"https://www.xiaohongshu.com/search_result?keyword={keywords}"
    try:
        await main_page.goto(search_url, timeout=60000)
        print("请手动选择筛选最新笔记！！！")
        await asyncio.sleep(30)  # 等待用户手动筛选

        # 获取帖子卡片
        post_cards = await main_page.query_selector_all('section.note-item')
        print(f"找到 {len(post_cards)} 个帖子卡片")

        if not post_cards:
            # 尝试备用选择器
            post_cards = await main_page.query_selector_all('div[data-v-a264b01a]')
            print(f"使用备用选择器找到 {len(post_cards)} 个帖子卡片")

        post_links = []
        post_titles = []

        for card in post_cards:
            try:
                # 获取链接
                link_element = await card.query_selector('a[href*="/search_result/"]') if card else None
                if not link_element:
                    continue

                href = await link_element.get_attribute('href')
                if href and '/search_result/' in href:
                    # 构建完整URL
                    if href.startswith('/'):
                        full_url = f"https://www.xiaohongshu.com{href}"
                    else:
                        full_url = href

                    post_links.append(full_url)

                    # 尝试获取帖子标题
                    try:
                        title_element = await card.query_selector('div.footer a.title span') if card else None
                        if title_element:
                            title = await title_element.text_content()
                        else:
                            title_element = await card.query_selector('a.title span') if card else None
                            if title_element:
                                title = await title_element.text_content()
                            else:
                                title = "未知标题"
                    except Exception:
                        title = "未知标题"

                    post_titles.append(title)
            except Exception as e:
                print(f"处理帖子卡片时出错: {str(e)}")

        # 去重
        unique_posts = []
        seen_urls = set()
        for url, title in zip(post_links, post_titles):
            if url not in seen_urls:
                seen_urls.add(url)
                unique_posts.append({"url": url, "title": title})

        # 限制返回数量
        unique_posts = unique_posts[:limit]

        # 格式化返回结果
        if unique_posts:
            result = "搜索结果：\n\n"
            for i, post in enumerate(unique_posts, 1):
                result += f"{i}. {post['title']}\n   链接: {post['url']}\n\n"

            return result
        else:
            return f"未找到与\"{keywords}\"相关的笔记"

    except Exception as e:
        return f"搜索笔记时出错: {str(e)}"


async def post_comment(url: str, comment: str) -> str:
    """发布评论到指定笔记

    Args:
        url: 笔记 URL
        comment: 要发布的评论内容
    """
    login_status = await ensure_browser()
    if not login_status:
        return "请先登录小红书账号，才能发布评论"

    if not main_page:
        return "浏览器初始化失败，请重试"

    try:
        # 处理URL
        processed_url = process_url(url)
        print(f"处理后的评论URL: {processed_url}")

        # 访问帖子链接
        await main_page.goto(processed_url, timeout=60000)
        await asyncio.sleep(5)  # 等待页面加载

        # 检查是否加载了错误页面
        error_page = await main_page.evaluate('''
            () => {
                const errorTexts = [
                    "当前笔记暂时无法浏览",
                    "内容不存在",
                    "页面不存在",
                    "内容已被删除"
                ];

                for (const text of errorTexts) {
                    if (document.body.innerText.includes(text)) {
                        return {
                            isError: true,
                            errorText: text
                        };
                    }
                }

                return { isError: false };
            }
        ''')

        if error_page.get("isError", False):
            return f"无法发布评论: {error_page.get('errorText', '未知错误')}"

        # 滚动到页面底部
        await main_page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
        await asyncio.sleep(2)

        # 定位评论输入框
        comment_input = None
        input_selectors = [
            'div[contenteditable="true"]',
            'text="说点什么..."',
            'text="评论发布后所有人都能看到"'
        ]

        for selector in input_selectors:
            try:
                element = await main_page.query_selector(selector)
                if element and await element.is_visible():
                    await element.scroll_into_view_if_needed()
                    await asyncio.sleep(1)
                    comment_input = element
                    break
            except Exception:
                continue

        # 如果常规选择器失败，使用JavaScript查找
        if not comment_input:
            js_result = await main_page.evaluate('''
                () => {
                    const editableElements = Array.from(document.querySelectorAll('[contenteditable="true"]'));
                    return editableElements.length > 0;
                }
            ''')

            if js_result:
                await main_page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
                await asyncio.sleep(1)

                for selector in input_selectors:
                    try:
                        element = await main_page.query_selector(selector)
                        if element and await element.is_visible():
                            comment_input = element
                            break
                    except Exception:
                        continue

        if not comment_input:
            return "未能找到评论输入框，无法发布评论"

        # 输入评论内容（模拟真人打字：逐字符输入，带随机延迟和停顿）
        await comment_input.click()
        await asyncio.sleep(random.uniform(0.8, 1.5))

        for i, char in enumerate(comment):
            await main_page.keyboard.type(char)
            # 每个字符之间随机延迟 80~220ms
            await asyncio.sleep(random.uniform(0.08, 0.22))
            # 每隔 8~15 个字符，模拟停顿思考 0.5~1.5 秒
            if i > 0 and i % random.randint(8, 15) == 0:
                await asyncio.sleep(random.uniform(0.5, 1.5))

        await asyncio.sleep(random.uniform(0.8, 1.5))

        # 发送评论
        send_success = False

        # 方法1: 尝试点击发送按钮
        try:
            send_button = await main_page.query_selector('button:has-text("发送")')
            if send_button and await send_button.is_visible():
                await send_button.click()
                await asyncio.sleep(2)
                send_success = True
        except Exception:
            pass

        # 方法2: 如果方法1失败，尝试使用Enter键
        if not send_success:
            try:
                await main_page.keyboard.press("Enter")
                await asyncio.sleep(2)
                send_success = True
            except Exception:
                pass

        # 方法3: 如果方法2失败，尝试使用JavaScript点击发送按钮
        if not send_success:
            try:
                js_send_result = await main_page.evaluate('''
                    () => {
                        const sendButtons = Array.from(document.querySelectorAll('button'))
                            .filter(btn => btn.textContent && btn.textContent.includes('发送'));
                        if (sendButtons.length > 0) {
                            sendButtons[0].click();
                            return true;
                        }
                        return false;
                    }
                ''')
                await asyncio.sleep(2)
                send_success = js_send_result
            except Exception:
                pass

        if send_success:
            return f"已成功发布评论：{comment}"
        else:
            return f"发布评论失败，请检查评论内容或网络连接"

    except Exception as e:
        return f"发布评论时出错: {str(e)}"
