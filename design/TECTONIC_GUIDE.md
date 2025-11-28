# Tectonic LaTeX 渲染方案

## 概述

Tectonic 是一个现代化的 LaTeX 引擎，**自动下载所需的 LaTeX 包**，无需安装完整的 LaTeX 发行版（如 MiKTeX 或 TeX Live）。

## 主要特点

✅ **自动下载依赖** - Tectonic 会自动下载所需的 LaTeX 包  
✅ **无需完整 LaTeX 发行版** - 不需要安装 MiKTeX 或 TeX Live  
✅ **现代化引擎** - 基于 XeTeX，支持 Unicode 和现代字体  
✅ **快速编译** - 比传统 LaTeX 引擎更快  
✅ **高质量输出** - 支持完整 LaTeX 功能  

## 安装

### 1. 安装 Tectonic

**Windows:**
1. 访问：https://tectonic-typesetting.github.io/en-US/install.html
2. 下载 Windows 安装程序
3. 运行安装程序
4. 验证安装：
   ```powershell
   tectonic --version
   ```

**Linux:**
```bash
# 使用预编译版本
wget https://github.com/tectonic-typesetting/tectonic/releases/download/tectonic@0.14.1/tectonic-0.14.1-x86_64-unknown-linux-musl.tar.gz
tar -xzf tectonic-*.tar.gz
sudo mv tectonic /usr/local/bin/

# 或使用包管理器（如果可用）
```

**Mac:**
```bash
brew install tectonic
```

### 2. 安装 Python 依赖

```bash
pip install pdf2image
```

### 3. 安装 Poppler（pdf2image 的系统依赖）

**Windows:**
- 下载：https://github.com/oschwartz10612/poppler-windows/releases/
- 解压后将 `bin` 目录添加到 PATH

**Linux:**
```bash
sudo apt-get install poppler-utils
```

**Mac:**
```bash
brew install poppler
```

## 使用方法

### 命令行使用

```bash
# 批量渲染 .tex 文件
python render_tex_tectonic.py --input-dir data/output --output-dir data/output/images

# 指定分辨率
python render_tex_tectonic.py --input-dir data/output --dpi 600

# 保留生成的 PDF 文件
python render_tex_tectonic.py --input-dir data/output --keep-pdf
```

### 代码中使用

```python
from pathlib import Path
from src.latex_to_image_tectonic import render_tex_file_tectonic, render_latex_tectonic

# 从 .tex 文件渲染
tex_file = Path("data/output/question_01.tex")
png_file = render_tex_file_tectonic(tex_file, output_path=Path("output.png"))

# 直接渲染 LaTeX 内容
latex_content = r"""
\documentclass[12pt]{ctexart}
\usepackage{amsmath, amssymb}
\begin{document}
\section*{题目}
求解方程：$x^2 + 5x + 6 = 0$
\end{document}
"""
png_file = render_latex_tectonic(latex_content, output_path=Path("solution.png"))
```

## 工作流程

```
.tex 文件 → Tectonic 编译 → PDF 文件 → pdf2image 转换 → PNG 图片
```

1. **Tectonic 编译**：
   - 自动下载所需的 LaTeX 包
   - 编译 .tex 文件为 PDF
   - 首次使用某个包时需要下载（可能需要时间）

2. **PDF 转 PNG**：
   - 使用 pdf2image 将 PDF 转换为 PNG
   - 支持自定义 DPI

## 自动下载机制

Tectonic 使用在线包仓库，首次使用某个包时会自动下载：

```
第一次使用 amsmath 包：
  [Tectonic] Downloading package: amsmath
  [Tectonic] Package downloaded and cached

后续使用相同包：
  [Tectonic] Using cached package: amsmath
```

**优点**：
- ✅ 无需手动安装包
- ✅ 自动管理依赖
- ✅ 包会被缓存，后续使用更快

**注意事项**：
- ⚠️ 首次使用需要网络连接
- ⚠️ 首次下载可能需要一些时间
- ⚠️ 包会缓存在本地，占用一定磁盘空间

## 与其他方案对比

| 特性 | Tectonic | 本地 pdflatex | Docker | matplotlib |
|------|----------|--------------|--------|-----------|
| **安装复杂度** | 低 | 高 | 中 | 低 |
| **自动下载包** | ✅ | ❌ | ❌ | N/A |
| **渲染质量** | 高 | 高 | 高 | 中 |
| **首次使用速度** | 中（需下载） | 快 | 慢（需拉镜像） | 快 |
| **后续使用速度** | 快 | 快 | 中 | 快 |
| **系统要求** | Tectonic + Poppler | 完整 LaTeX | Docker | 仅 Python |
| **网络要求** | 首次需要 | 不需要 | 首次需要 | 不需要 |

## 优势

### 相比本地 pdflatex：
- ✅ 不需要安装完整的 LaTeX 发行版（节省空间）
- ✅ 自动管理包依赖
- ✅ 安装更简单

### 相比 Docker：
- ✅ 不需要 Docker 环境
- ✅ 启动更快
- ✅ 资源占用更少

### 相比 matplotlib：
- ✅ 支持完整 LaTeX 功能
- ✅ 渲染质量更高
- ✅ 支持复杂公式和文档结构

## 故障排除

### 问题1: Tectonic 未找到

**错误**: `tectonic: command not found`

**解决**:
1. 确认 Tectonic 已安装
2. 检查 PATH 环境变量
3. 重启命令行/PowerShell

### 问题2: 包下载失败

**错误**: `Failed to download package`

**解决**:
1. 检查网络连接
2. Tectonic 使用在线仓库，需要网络访问
3. 某些包可能需要多次尝试

### 问题3: PDF 转 PNG 失败

**错误**: `pdf2image conversion failed`

**解决**:
1. 确认 pdf2image 已安装：`pip install pdf2image`
2. 确认 Poppler 已安装并添加到 PATH
3. 验证 Poppler：`pdftoppm -v`

### 问题4: 编译超时

**错误**: `Tectonic compilation timeout`

**解决**:
1. 首次使用某些包时下载可能需要时间
2. 检查网络连接
3. 复杂文档可能需要更长时间

## 性能优化

### 1. 使用缓存

Tectonic 会自动缓存下载的包，后续使用相同包时会更快。

### 2. 批量处理

批量处理多个文件时，相同包只会下载一次。

### 3. 保留 PDF（可选）

如果后续需要 PDF 文件，使用 `--keep-pdf` 参数：

```bash
python render_tex_tectonic.py --input-dir data/output --keep-pdf
```

## 示例场景

### 场景1: 首次使用

```bash
# 第一次运行，Tectonic 会下载所需的包
python render_tex_tectonic.py --input-dir data/output

# 输出示例：
# [Tectonic] Downloading package: amsmath
# [Tectonic] Downloading package: amssymb
# [Tectonic] Downloading package: ctex
# [成功] 已渲染: output.png
```

### 场景2: 后续使用

```bash
# 第二次运行，使用缓存的包，速度更快
python render_tex_tectonic.py --input-dir data/output

# 输出示例：
# [Tectonic] Using cached package: amsmath
# [成功] 已渲染: output.png
```

## 总结

Tectonic 方案是**平衡了易用性和功能性的最佳选择**：

- ✅ 安装简单（只需 Tectonic + pdf2image）
- ✅ 自动管理依赖
- ✅ 支持完整 LaTeX 功能
- ✅ 高质量渲染
- ✅ 无需完整 LaTeX 发行版

**推荐使用场景**：
- 需要高质量 LaTeX 渲染
- 不想安装完整的 LaTeX 发行版
- 有网络连接（首次使用）
- 需要自动管理包依赖

