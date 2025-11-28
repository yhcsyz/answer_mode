# LaTeX 渲染方案 - 三个版本对比

## 版本概览

提供了三个独立的 LaTeX 渲染版本，适用于不同场景：

### 版本1: matplotlib 版本
- **文件**: `src/latex_to_image_matplotlib.py`
- **脚本**: `render_tex_matplotlib.py`
- **特点**: 纯 Python，无需外部依赖，快速渲染

### 版本2: Tectonic 版本（推荐）
- **文件**: `src/latex_to_image_tectonic.py`
- **脚本**: `render_tex_tectonic.py`
- **特点**: 自动下载依赖，无需完整 LaTeX 发行版，高质量渲染

### 版本3: PyLaTeX 版本
- **文件**: `src/latex_to_image_pylatex.py`
- **脚本**: `render_tex_pylatex.py`
- **特点**: 支持完整 LaTeX 文档，需要 Docker 或在线服务

## 详细对比

| 特性 | matplotlib 版本 | Tectonic 版本 | PyLaTeX 版本 |
|------|----------------|--------------|-------------|
| **依赖** | 仅需 matplotlib | Tectonic + pdf2image | pylatex + Docker/在线服务 |
| **安装** | `pip install matplotlib` | 安装 Tectonic + `pip install pdf2image` | `pip install pylatex requests pdf2image` |
| **渲染质量** | 中等（简单公式和文本） | 高（完整 LaTeX 支持） | 高（完整 LaTeX 支持） |
| **渲染速度** | 快 | 快（首次需下载包） | 中等（Docker）或快（在线） |
| **自动下载包** | N/A | ✅ 自动下载 | ❌ 需要手动管理 |
| **适用场景** | 简单公式、文本内容 | 完整 LaTeX 文档（推荐） | 完整 LaTeX 文档、复杂公式 |
| **系统要求** | 无 | Tectonic + Poppler | Docker（推荐）或在线服务 |
| **中文支持** | ✅ 支持 | ✅ 支持 | ✅ 支持 |
| **网络要求** | 不需要 | 首次需要 | 在线服务需要 |

## 安装

### matplotlib 版本

```bash
pip install matplotlib
```

### Tectonic 版本（推荐）

```bash
# 1. 安装 Tectonic（见 TECTONIC_GUIDE.md）
# Windows: 从官网下载安装程序
# Mac: brew install tectonic
# Linux: 下载预编译版本

# 2. 安装 Python 依赖
pip install pdf2image

# 3. 安装 Poppler（pdf2image 的系统依赖）
# Windows: 下载并添加到 PATH
# Linux: sudo apt-get install poppler-utils
# Mac: brew install poppler
```

### PyLaTeX 版本

```bash
# 基础依赖
pip install pylatex requests

# 如果使用 Docker 渲染（推荐）
pip install pdf2image

# 拉取 Docker 镜像（首次使用）
docker pull texlive/texlive:latest
```

## 使用方法

### matplotlib 版本

#### 命令行使用

```bash
# 批量渲染 .tex 文件
python render_tex_matplotlib.py --input-dir data/output --output-dir data/output/images

# 指定分辨率
python render_tex_matplotlib.py --input-dir data/output --dpi 600
```

#### 代码中使用

```python
from pathlib import Path
from src.latex_to_image_matplotlib import render_tex_file_matplotlib, render_latex_matplotlib

# 从 .tex 文件渲染
tex_file = Path("data/output/question_01.tex")
png_file = render_tex_file_matplotlib(tex_file, output_path=Path("output.png"))

# 直接渲染 LaTeX 内容
latex_content = r"""
\section*{题目}
求解方程：$x^2 + 5x + 6 = 0$

\section*{解答}
\[
x^2 + 5x + 6 = (x + 2)(x + 3) = 0
\]
"""
png_file = render_latex_matplotlib(latex_content, output_path=Path("solution.png"))
```

### Tectonic 版本（推荐）

#### 命令行使用

```bash
# 批量渲染 .tex 文件
python render_tex_tectonic.py --input-dir data/output --output-dir data/output/images

# 指定分辨率
python render_tex_tectonic.py --input-dir data/output --dpi 600

# 保留生成的 PDF 文件
python render_tex_tectonic.py --input-dir data/output --keep-pdf
```

#### 代码中使用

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

### PyLaTeX 版本

#### 命令行使用

```bash
# 批量渲染 .tex 文件（使用 Docker）
python render_tex_pylatex.py --input-dir data/output --output-dir data/output/images

# 指定分辨率
python render_tex_pylatex.py --input-dir data/output --dpi 600
```

#### 代码中使用

```python
from pathlib import Path
from src.latex_to_image_pylatex import render_tex_file_pylatex, render_latex_pylatex

# 从 .tex 文件渲染
tex_file = Path("data/output/question_01.tex")
png_file = render_tex_file_pylatex(tex_file, output_path=Path("output.png"))

# 直接渲染 LaTeX 内容
latex_content = r"""
\documentclass[12pt]{ctexart}
\usepackage{amsmath, amssymb}
\begin{document}
\section*{题目}
求解方程：$x^2 + 5x + 6 = 0$
\end{document}
"""
png_file = render_latex_pylatex(latex_content, output_path=Path("solution.png"))
```

## 渲染方式说明

### matplotlib 版本

**工作原理**:
1. 解析 LaTeX 内容
2. 转换为 matplotlib 可显示的格式
3. 使用 matplotlib 渲染为 PNG

**优点**:
- ✅ 无需外部依赖
- ✅ 渲染速度快
- ✅ 支持中文
- ✅ 支持简单公式

**限制**:
- ❌ 不支持复杂 LaTeX 命令
- ❌ 数学公式渲染质量有限
- ❌ 不支持完整 LaTeX 文档结构

### PyLaTeX 版本

**工作原理**:
1. 使用 PyLaTeX 处理 LaTeX 文档
2. 通过 Docker 或在线服务编译为 PDF
3. 转换为 PNG 图片

**渲染方式优先级**:
1. **Docker 容器**（推荐）
   - 使用 `texlive/texlive` 镜像
   - 支持完整 LaTeX 文档
   - 需要 Docker 环境

2. **在线服务**（回退）
   - 使用 CodeCogs API
   - 仅支持简单公式
   - 需要网络连接

**优点**:
- ✅ 支持完整 LaTeX 文档
- ✅ 高质量渲染
- ✅ 支持所有 LaTeX 命令
- ✅ 支持复杂公式

**限制**:
- ❌ 需要 Docker 或在线服务
- ❌ Docker 首次使用需要下载镜像（约 4GB）

## 选择建议

### 使用 matplotlib 版本，如果：
- ✅ 只需要渲染简单公式和文本
- ✅ 不想安装任何外部工具
- ✅ 需要快速渲染
- ✅ 对渲染质量要求不高

### 使用 Tectonic 版本（推荐），如果：
- ✅ 需要渲染完整 LaTeX 文档
- ✅ 需要高质量渲染
- ✅ 不想安装完整的 LaTeX 发行版
- ✅ 希望自动管理包依赖
- ✅ 有网络连接（首次使用）

### 使用 PyLaTeX 版本，如果：
- ✅ 需要渲染完整 LaTeX 文档
- ✅ 有 Docker 环境
- ✅ 不想安装 Tectonic
- ✅ 需要支持复杂 LaTeX 命令

## 示例场景

### 场景1: 快速预览简单公式

```python
# 使用 matplotlib 版本
from src.latex_to_image_matplotlib import render_latex_matplotlib

formula = r"$x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}$"
render_latex_matplotlib(formula, output_path=Path("formula.png"))
```

### 场景2: 渲染完整解答文档

```python
# 使用 PyLaTeX 版本
from src.latex_to_image_pylatex import render_tex_file_pylatex

# 大模型已输出 .tex 文件
tex_file = Path("data/output/solution.tex")
render_tex_file_pylatex(tex_file, output_path=Path("solution.png"))
```

## 故障排除

### matplotlib 版本问题

**问题**: 公式显示不正确
- **解决**: matplotlib 的数学渲染有限，复杂公式可能无法正确显示

**问题**: 中文显示乱码
- **解决**: 确保系统安装了中文字体（SimHei、Microsoft YaHei）

### PyLaTeX 版本问题

**问题**: Docker 渲染失败
- **解决**: 
  1. 确认 Docker 已安装并运行
  2. 拉取镜像: `docker pull texlive/texlive:latest`
  3. 检查 Docker 权限

**问题**: 在线服务渲染失败
- **解决**: 
  1. 检查网络连接
  2. 在线服务仅支持简单公式，复杂文档需要使用 Docker

## 性能对比

| 操作 | matplotlib | PyLaTeX (Docker) | PyLaTeX (在线) |
|------|-----------|-----------------|---------------|
| 简单公式 | ~0.1s | ~5s | ~1s |
| 完整文档 | ~0.2s | ~10s | 不支持 |
| 批量处理 | 快 | 中等 | 快 |

## 总结

- **快速简单**: 使用 matplotlib 版本
- **高质量完整**: 使用 PyLaTeX 版本（Docker）
- **无 Docker**: 使用 PyLaTeX 版本（在线服务，仅公式）

根据您的具体需求选择合适的版本！

