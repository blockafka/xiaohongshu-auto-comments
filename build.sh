#!/bin/bash
# 小红书自动评论系统打包脚本

set -e

echo "========================================"
echo "   小红书自动评论系统 - 打包脚本"
echo "========================================"

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 设置 conda 路径
CONDA_EXE="/opt/homebrew/Caskroom/miniconda/base/bin/conda"
WEREUS_ENV="/opt/homebrew/Caskroom/miniconda/base/envs/wereus"

# 步骤0: 设置代理（如果网络不好）
echo -e "${YELLOW}[0/4] 设置网络代理...${NC}"
export http_proxy="http://127.0.0.1:7897"
export https_proxy="http://127.0.0.1:7897"
export ftp_proxy="http://127.0.0.1:7897"
export all_proxy="socks5://127.0.0.1:7897"
export no_proxy="localhost,127.0.0.1"
echo -e "${GREEN}✓ 代理已设置${NC}"

# 步骤1: 激活 conda 环境
echo -e "${YELLOW}[1/4] 激活 wereus 环境...${NC}"
export PATH="$WEREUS_ENV/bin:$PATH"

if [ ! -d "$WEREUS_ENV" ]; then
    echo -e "${RED}错误: wereus 环境不存在${NC}"
    exit 1
fi
echo -e "${GREEN}✓ wereus 环境已激活${NC}"

# 步骤2: 检查 PyInstaller
echo -e "${YELLOW}[2/4] 检查 PyInstaller...${NC}"
pip show pyinstaller > /dev/null 2>&1 || pip install pyinstaller
echo -e "${GREEN}✓ PyInstaller 已就绪${NC}"

# 步骤3: 清理旧的打包文件
echo -e "${YELLOW}[3/4] 清理旧的打包文件...${NC}"
rm -rf build dist
echo -e "${GREEN}✓ 清理完成${NC}"

# 步骤4: 检查 Playwright 浏览器
echo -e "${YELLOW}[4/6] 检查 Playwright 浏览器...${NC}"
BROWSER_CACHE="$HOME/Library/Caches/ms-playwright"
if [ ! -d "$BROWSER_CACHE/chromium-1194" ]; then
    echo -e "${RED}错误: 未找到 Playwright 浏览器${NC}"
    echo "请先运行: playwright install chromium"
    exit 1
fi
echo -e "${GREEN}✓ 找到 Playwright 浏览器${NC}"
du -sh "$BROWSER_CACHE/chromium-1194"

# 步骤5: 开始打包
echo -e "${YELLOW}[5/6] 开始打包 PyInstaller (这可能需要几分钟)...${NC}"
python -m PyInstaller xiaohongshu.spec

if [ $? -ne 0 ]; then
    echo -e "${RED}PyInstaller 打包失败${NC}"
    exit 1
fi
echo -e "${GREEN}✓ PyInstaller 打包完成${NC}"

# 步骤6: 复制 Playwright 浏览器到 app
echo -e "${YELLOW}[6/6] 复制 Playwright 浏览器到 app bundle...${NC}"
APP_BUNDLE="dist/小红书自动评论.app/Contents/MacOS"
mkdir -p "$APP_BUNDLE/ms-playwright"
rm -rf "$APP_BUNDLE/ms-playwright/chromium-1194" 2>/dev/null
cp -r "$BROWSER_CACHE/chromium-1194" "$APP_BUNDLE/ms-playwright/"
echo -e "${GREEN}✓ 浏览器复制完成${NC}"

# 完成
echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}   打包完成！${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "生成的文件:"
echo "  - dist/小红书自动评论.app"
echo ""
echo "文件大小:"
du -sh "dist/小红书自动评论.app"
echo ""
echo "使用方法:"
echo "  1. 双击 小红书自动评论.app 启动"
echo "  2. 首次运行可能需要右键 -> 打开 -> 点击打开"
echo ""
