# 小红书自动评论系统

通过 Playwright 控制 Chromium 浏览器，自动搜索指定关键词的最新笔记并批量发布预设评论。提供 CLI 和 GUI 两种运行方式，支持打包为 macOS `.app`。

## 环境要求

- Python 3.11+
- macOS（打包功能仅支持 macOS）

## 安装

```bash
pip install -r requirements.txt
playwright install chromium
```

## 运行

**GUI 模式**（推荐）
```bash
python3 gui_main.py
```

**CLI 模式**
```bash
python3 main.py
```

## 配置

编辑 `config.json`：

```json
{
  "keywords": "找学习搭子",
  "comment_delay_minutes": 15,
  "comments": [
    "评论内容1",
    "评论内容2"
  ]
}
```

每次运行从 `comments` 列表中随机选取一条发布。打包版本的配置文件位于 `~/Library/Application Support/XiaohongshuAutoComment/config.json`。

## 使用流程

1. 启动程序后会自动打开浏览器，**手动完成小红书登录**（最长等待 3 分钟）
2. 登录后程序自动跳转到搜索页，**手动点击"最新"筛选器**（有 30 秒操作窗口）
3. 程序抓取笔记链接，按配置的间隔时间依次发布评论

## 打包为 macOS .app

需要 conda `wereus` 环境和 PyInstaller：

```bash
bash build.sh
```

生成文件：`dist/小红书自动评论.app`

## 文件说明

| 文件 | 说明 |
|------|------|
| `xiaohongshu_mcp.py` | 浏览器自动化核心（Playwright） |
| `main.py` | CLI 编排逻辑 |
| `gui_main.py` | Tkinter GUI 界面 |
| `config.json` | 配置模板 |
| `xiaohongshu.spec` | PyInstaller 打包配置 |
| `build.sh` | macOS 打包脚本 |
