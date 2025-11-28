# LaTeX 渲染依赖安装指南

## 当前状态

根据测试输出，您的环境缺少以下依赖：
- ✅ Python 3.13：已安装
- ✅ pdf2image：已安装
- ✅ pylatex：已安装
- ❌ pdflatex：**未安装**（必需）
- ❌ Poppler：**未安装**（必需）

## 安装步骤

### 1. 安装 MiKTeX（LaTeX 发行版，包含 pdflatex）

**Windows 安装：**

1. 访问 MiKTeX 官网：https://miktex.org/download
2. 下载 Windows 安装程序（推荐下载完整版）
3. 运行安装程序，选择：
   - **安装位置**：建议使用默认位置
   - **安装模式**：选择"为所有用户安装"或"仅为当前用户安装"
   - **包安装**：选择"自动安装缺失的包"
4. 安装完成后，**重启命令行/PowerShell**，使 PATH 环境变量生效
5. 验证安装：
   ```powershell
   pdflatex --version
   ```

**Linux 安装：**
```bash
sudo apt-get update
sudo apt-get install texlive-latex-base texlive-latex-extra
```

**Mac 安装：**
```bash
brew install basictex
# 或下载完整版 MacTeX: https://www.tug.org/mactex/
```

### 2. 安装 Poppler（pdf2image 的系统依赖）

**Windows 安装：**

1. 访问 Poppler for Windows：https://github.com/oschwartz10612/poppler-windows/releases/
2. 下载最新版本的 zip 文件（例如：`Release-XX.XX.X-X.zip`）
3. 解压到任意目录（例如：`C:\poppler`）
4. 将 `bin` 目录添加到系统 PATH：
   - 打开"系统属性" → "高级" → "环境变量"
   - 在"系统变量"中找到 `Path`，点击"编辑"
   - 点击"新建"，添加 `C:\poppler\Library\bin`（根据实际解压路径调整）
   - 点击"确定"保存
5. **重启命令行/PowerShell**
6. 验证安装：
   ```powershell
   pdftoppm -v
   ```

**Linux 安装：**
```bash
sudo apt-get install poppler-utils
```

**Mac 安装：**
```bash
brew install poppler
```

### 3. 验证所有依赖

运行诊断脚本：
```powershell
py -3.13 check_dependencies.py
```

或运行测试：
```powershell
py -3.13 test_python313.py
```

## 快速检查清单

安装完成后，运行以下命令验证：

```powershell
# 检查 Python 包
py -3.13 -c "from pdf2image import convert_from_path; from pylatex import Document; print('Python 包: OK')"

# 检查 pdflatex
pdflatex --version

# 检查 Poppler
pdftoppm -v
```

## 常见问题

### Q: 安装 MiKTeX 后仍然提示 pdflatex 未找到

**A:** 需要重启命令行/PowerShell，或手动添加 MiKTeX 的 bin 目录到 PATH：
- MiKTeX 默认路径：`C:\Users\<用户名>\AppData\Local\Programs\MiKTeX\miktex\bin\x64`
- 或：`C:\Program Files\MiKTeX\miktex\bin\x64`

### Q: 安装 Poppler 后仍然提示未找到

**A:** 
1. 确认已添加到 PATH 环境变量
2. 重启命令行/PowerShell
3. 确认添加的是 `bin` 目录，不是根目录

### Q: 不想安装系统依赖，有其他方案吗？

**A:** 当前实现必须使用 pdflatex + pdf2image。如果需要纯 Python 方案，可以考虑：
- 使用 `matplotlib` 渲染简单公式（功能有限）
- 使用在线 LaTeX 渲染服务（需要网络）

## 安装完成后

安装完所有依赖后，运行测试：

```powershell
# 简单测试
py -3.13 test/test_latex_simple.py

# 完整测试
py -3.13 test/test_latex_advanced.py

# 解答器测试
py -3.13 test/test_solver.py
```

所有测试应该能够正常运行，不再被跳过。

