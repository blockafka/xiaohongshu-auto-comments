#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书自动评论系统 - GUI版本
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import json
import os
import sys
from pathlib import Path
import threading
import shutil
import asyncio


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

        # 复制默认配置文件到用户目录（如果不存在）
        default_config_src = os.path.join(bundle_dir, 'config.json')
        default_config_dst = os.path.join(user_data_dir, 'config.json')

        if not os.path.exists(default_config_dst) and os.path.exists(default_config_src):
            shutil.copy(default_config_src, default_config_dst)

        # 用户数据目录中的配置文件
        config_file = default_config_dst
    else:
        # 开发环境
        bundle_dir = os.path.dirname(os.path.abspath(__file__))
        user_data_dir = bundle_dir
        config_file = os.path.join(bundle_dir, 'config.json')

    return bundle_dir, user_data_dir, config_file


# 执行路径配置
BUNDLE_DIR, USER_DATA_DIR, CONFIG_FILE = get_app_directories()


class XiaohongshuGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("小红书自动评论系统")
        self.root.geometry("600x700")

        # 加载配置
        self.config = self.load_config()

        # 创建界面
        self.create_widgets()

        # 运行状态
        self.is_running = False

    def load_config(self):
        """加载配置文件"""
        default_config = {
            "keywords": "找学习搭子",
            "comment_delay_minutes": 15,
            "comments": [
                "这不就是我本人吗？😭 之前一个人学也这样，后来找到了一起学的伙伴，真的效率翻倍！",
                "太真实了博主！我也是考研党，孤独感真的要命...后来终于找到组织了，一起学真的不一样",
                "找搭子真的好难啊😮‍💨 试了好几个方法终于找到了，虽然花点时间但真的值得"
            ]
        }

        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    default_config.update(user_config)
            except Exception as e:
                self.log(f"⚠️ 读取配置文件失败，使用默认配置: {e}")

        return default_config

    def save_config(self):
        """保存配置到文件"""
        try:
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            self.log("✅ 配置已保存")
            return True
        except Exception as e:
            self.log(f"❌ 保存配置失败: {e}")
            return False

    def create_widgets(self):
        """创建界面组件"""
        # 标题
        title_label = tk.Label(self.root, text="小红书自动评论系统", font=("Arial", 18, "bold"))
        title_label.pack(pady=10)

        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 搜索关键词
        keyword_frame = ttk.LabelFrame(main_frame, text="搜索关键词", padding="5")
        keyword_frame.pack(fill=tk.X, pady=5)

        ttk.Label(keyword_frame, text="关键词:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.keyword_entry = ttk.Entry(keyword_frame, width=40)
        self.keyword_entry.insert(0, self.config.get("keywords", ""))
        self.keyword_entry.grid(row=0, column=1, padx=5, pady=5)

        # 评论间隔时间
        delay_frame = ttk.LabelFrame(main_frame, text="评论间隔（分钟）", padding="5")
        delay_frame.pack(fill=tk.X, pady=5)

        ttk.Label(delay_frame, text="间隔:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.delay_entry = ttk.Entry(delay_frame, width=10)
        self.delay_entry.insert(0, str(self.config.get("comment_delay_minutes", 15)))
        self.delay_entry.grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)

        # 评论列表
        comment_frame = ttk.LabelFrame(main_frame, text="评论列表（每行一条）", padding="5")
        comment_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.comment_text = scrolledtext.ScrolledText(comment_frame, width=60, height=8, font=("Arial", 10))
        self.comment_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 加载评论到文本框
        comments = self.config.get("comments", [])
        self.comment_text.insert("1.0", "\n".join(comments))

        # 日志显示
        log_frame = ttk.LabelFrame(main_frame, text="运行日志", padding="5")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.log_text = scrolledtext.ScrolledText(log_frame, width=60, height=10, state=tk.DISABLED, font=("Courier", 9))
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)

        # 开始按钮
        self.start_button = ttk.Button(button_frame, text="▶ 开始运行", command=self.start_program)
        self.start_button.pack(side=tk.LEFT, padx=5)

        # 保存配置按钮
        save_button = ttk.Button(button_frame, text="💾 保存配置", command=self.save_and_log)
        save_button.pack(side=tk.LEFT, padx=5)

        # 说明标签
        info_label = tk.Label(self.root, text="提示: 点击「开始运行」前请先点击「保存配置」", fg="gray")
        info_label.pack(pady=5)

    def log(self, message):
        """添加日志"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.root.update_idletasks()

    def save_and_log(self):
        """保存配置并显示日志"""
        # 更新配置
        keywords = self.keyword_entry.get().strip()
        delay = self.delay_entry.get().strip()
        comments_text = self.comment_text.get("1.0", tk.END).strip()

        # 验证输入
        if not keywords:
            messagebox.showwarning("警告", "请输入搜索关键词！")
            return

        try:
            delay = int(delay)
            if delay < 1:
                raise ValueError("间隔时间必须大于0")
        except ValueError:
            messagebox.showwarning("警告", "间隔时间必须是数字！")
            return

        comments = [line.strip() for line in comments_text.split("\n") if line.strip()]
        if not comments:
            messagebox.showwarning("警告", "请至少添加一条评论！")
            return

        # 更新配置字典
        self.config["keywords"] = keywords
        self.config["comment_delay_minutes"] = delay
        self.config["comments"] = comments

        # 保存到文件
        if self.save_config():
            messagebox.showinfo("成功", f"配置已保存！\n\n关键词: {keywords}\n间隔: {delay}分钟\n评论数: {len(comments)}条")

    def start_program(self):
        """启动程序"""
        # 先保存配置
        keywords = self.keyword_entry.get().strip()
        delay = self.delay_entry.get().strip()
        comments_text = self.comment_text.get("1.0", tk.END).strip()

        if not keywords:
            messagebox.showwarning("警告", "请输入搜索关键词！")
            return

        try:
            delay = int(delay)
        except ValueError:
            messagebox.showwarning("警告", "间隔时间必须是数字！")
            return

        comments = [line.strip() for line in comments_text.split("\n") if line.strip()]
        if not comments:
            messagebox.showwarning("警告", "请至少添加一条评论！")
            return

        # 更新并保存配置
        self.config["keywords"] = keywords
        self.config["comment_delay_minutes"] = delay
        self.config["comments"] = comments
        self.save_config()

        # 更新按钮状态
        self.start_button.config(state=tk.DISABLED)

        self.is_running = True
        self.log("=" * 50)
        self.log("🚀 程序启动中...")
        self.log(f"📝 搜索关键词: {keywords}")
        self.log(f"⏰ 评论间隔: {delay}分钟")
        self.log(f"💬 评论数量: {len(comments)}条")
        self.log("💡 提示: 关闭浏览器窗口即可停止程序")
        self.log("=" * 50)

        # 在新线程中运行主程序
        self.run_thread = threading.Thread(target=self.run_main_program, daemon=True)
        self.run_thread.start()

    def run_main_program(self):
        """在新线程中运行主程序（直接导入运行）"""
        import io
        import contextlib

        # 修改 sys.path 以确保能找到 main.py
        if BUNDLE_DIR not in sys.path:
            sys.path.insert(0, BUNDLE_DIR)

        try:
            # 动态导入 main 模块
            import main as main_module

            # 重定向 print 输出到日志
            old_stdout = sys.stdout

            class StringOutput:
                def __init__(self, callback):
                    self.callback = callback
                    self.buffer = []

                def write(self, text):
                    if text.strip():
                        self.callback(text.strip())

                def flush(self):
                    pass

            sys.stdout = StringOutput(self.log)

            try:
                # 运行主程序
                asyncio.run(main_module.main())
            finally:
                sys.stdout = old_stdout

        except Exception as e:
            self.log(f"❌ 程序运行出错: {e}")
            import traceback
            self.log(f"错误详情: {traceback.format_exc()}")
        finally:
            self.root.after(0, self.program_finished)

    def program_finished(self):
        """程序结束后的处理"""
        self.is_running = False
        self.start_button.config(state=tk.NORMAL)
        self.log("=" * 50)
        self.log("⏹ 程序已停止")
        self.log("=" * 50)


def main():
    """主函数"""
    root = tk.Tk()
    app = XiaohongshuGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
