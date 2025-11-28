# 在线 LaTeX 渲染方案（不依赖本地 pdflatex）

## 概述

本方案提供了**不依赖本地 pdflatex** 的 LaTeX 渲染解决方案，适用于：
- 大模型已输出 `.tex` 文件
- 不想安装本地 LaTeX 环境
- 需要快速渲染为 PNG 图片

## 方案特点

✅ **无需本地安装 pdflatex**  
✅ **无需安装 Poppler**  
✅ **支持批量处理 .tex 文件**  
✅ **多种渲染方式自动回退**

## 安装依赖

只需要安装 Python 包：

```bash
pip install requests matplotlib
```

或者使用项目 requirements.txt：

```bash
pip install -r requirements.txt
```

## 使用方法

### 方法1: 批量渲染 .tex 文件

```bash
# 渲染指定目录下的所有 .tex 文件
python render_tex_files.py --input-dir data/output --output-dir data/output/images

# 指定分辨率
python render_tex_files.py --input-dir data/output --dpi 600
```

### 方法2: 在代码中使用

```python
from pathlib import Path
from src.latex_to_image_online import render_tex_file, render_latex_online

# 从 .tex 文件渲染
tex_file = Path("data/output/question_01.tex")
png_file = render_tex_file(tex_file, output_path=Path("output.png"))

# 直接渲染 LaTeX 内容
latex_content = r"""
\section*{题目}
求解方程：$x^2 + 5x + 6 = 0$

\section*{解答}
\[
x^2 + 5x + 6 = (x + 2)(x + 3) = 0
\]
因此，$x = -2$ 或 $x = -3$。
"""
png_file = render_latex_online(latex_content, output_path=Path("solution.png"))
```

## 渲染方式

系统会按以下顺序尝试渲染：

### 1. 在线 API（推荐）
- **CodeCogs API**：适用于简单公式
- **优点**：无需本地依赖，速度快
- **限制**：仅支持简单公式，不支持完整文档

### 2. Docker 容器（可选）
- 如果系统安装了 Docker
- 使用 `texlive/texlive` 镜像编译
- **优点**：支持完整 LaTeX 文档
- **限制**：需要 Docker，首次使用需要下载镜像

### 3. matplotlib 回退
- 使用 matplotlib 渲染文本和简单公式
- **优点**：纯 Python，无需外部依赖
- **限制**：功能有限，不支持复杂 LaTeX 命令

## 与批处理脚本集成

修改 `batch_process_images.py`，使用在线渲染：

```python
# 在 batch_process_images.py 中
from src.latex_to_image_online import render_latex_online

# 替换原来的 render_latex
result_path = render_latex_online(latex_content, output_path)
```

## 示例：处理大模型输出的 .tex 文件

```python
from pathlib import Path
from src.latex_to_image_online import render_tex_file

# 假设大模型输出的 .tex 文件在 data/output 目录
output_dir = Path("data/output")
image_dir = output_dir / "images"
image_dir.mkdir(exist_ok=True)

# 查找所有 .tex 文件
for tex_file in output_dir.glob("*.tex"):
    # 渲染为 PNG
    png_file = image_dir / f"{tex_file.stem}.png"
    result = render_tex_file(tex_file, png_file)
    
    if result:
        print(f"✓ {tex_file.name} -> {result.name}")
    else:
        print(f"✗ {tex_file.name} 渲染失败")
```

## 性能对比

| 方案 | 速度 | 质量 | 依赖 | 适用场景 |
|------|------|------|------|----------|
| 本地 pdflatex | 快 | 高 | 需要安装 | 完整文档，高质量 |
| 在线 API | 中 | 中 | 仅 requests | 简单公式 |
| Docker | 中 | 高 | 需要 Docker | 完整文档，无本地安装 |
| matplotlib | 快 | 低 | 仅 matplotlib | 简单文本和公式 |

## 注意事项

1. **在线 API 限制**：
   - CodeCogs API 仅支持简单公式
   - 完整文档需要使用 Docker 或本地 pdflatex

2. **Docker 使用**：
   - 首次使用需要拉取镜像：`docker pull texlive/texlive:latest`
   - 需要 Docker 服务运行

3. **matplotlib 限制**：
   - 不支持复杂 LaTeX 命令
   - 主要用于文本和简单公式显示

## 推荐方案

根据您的需求选择：

- **简单公式**：使用在线 API（默认）
- **完整文档**：使用 Docker 或本地 pdflatex
- **快速预览**：使用 matplotlib 回退

## 故障排除

### 问题：在线 API 渲染失败

**解决**：
1. 检查网络连接
2. 尝试使用 Docker 方案
3. 回退到 matplotlib

### 问题：Docker 渲染失败

**解决**：
1. 确认 Docker 已安装并运行
2. 拉取镜像：`docker pull texlive/texlive:latest`
3. 检查 Docker 权限

### 问题：matplotlib 渲染质量差

**解决**：
1. 这是预期行为，matplotlib 仅用于简单显示
2. 对于高质量渲染，使用 Docker 或本地 pdflatex



# 🎯 项目开发优先级计划


基于你的7天计划和现有代码基础，以下是**按优先级排序**的开发路线。

---

## 📊 优先级总览（P0 = 最高优先级）

| 优先级 | 模块 | 对应Day | 原因 |
|--------|------|---------|------|
| **P0** | Day 1: 项目框架搭建 | Day 1 | 必须先有结构才能开发 |
| **P0** | Day 4: 大模型对接模块（核心） | Day 4 | 已有基础，快速验证可行性 |
| **P1** | Day 2: 文本输入处理模块 | Day 2 | 简单，可快速跑通流程 |
| **P1** | Day 5: Latex渲染模块 | Day 5 | 独立模块，不影响其他开发 |
| **P2** | Day 3: 图片题型识别示例 | Day 3 | 可选能力，演示多模态分类 |
| **P2** | Day 6: 整合所有模块 | Day 6 | 依赖前面所有模块完成 |
| **P3** | Day 7: 测试 + 文档 | Day 7 | 最后完善 |

---

## 🔥 P0 优先级（必须优先完成）

### 1. Day 1: 项目框架搭建 ⭐⭐⭐⭐⭐
**为什么最高优先级？**
- 必须先有清晰的项目结构
- 定义好接口和数据流
- 为后续开发打好基础

**关键任务：**
- ✅ 创建项目目录结构
- ✅ 定义统一的数据格式（输入/输出）
- ✅ 创建配置文件 `config.py`
- ✅ 完善 README（包含架构图）

**建议调整：**
- 可以**并行**开始 Day 4 的部分工作（因为已有 ThinkThinkSyn 客户端基础）

---

### 2. Day 4: 大模型对接模块（核心） ⭐⭐⭐⭐⭐
**为什么也是 P0？**
- **你已经有 ThinkThinkSyn 客户端了！** 这是最大的优势
- 可以**快速验证**整个流程的可行性
- 先跑通核心链路，再补充其他功能

**关键任务：**
- ✅ 基于现有 `ThinkThinkSyn.completion()` 封装
- ✅ 定义统一的模型输出格式
- ✅ 写一个**最小可行版本（MVP）**：纯文本 → LLM → 输出

**建议：**
- **Day 1 和 Day 4 可以并行进行**
- 先用简单文本测试，验证 LLM 能否返回 Latex

---

## ⚡ P1 优先级（核心功能，相对简单）

### 3. Day 2: 文本输入处理模块 ⭐⭐⭐⭐
**为什么 P1？**
- 相对简单，不依赖外部复杂库
- 可以快速实现，验证流程
- 为后续图片题型识别模块提供统一格式

**关键任务：**
- ✅ 文本清理和格式化
- ✅ 公式识别（正则匹配 `$...$` 等）
- ✅ 定义统一的 prompt 模板

**建议：**
- 可以先实现**基础版本**，后续再优化

---

### 4. Day 5: Latex → 图片渲染模块 ⭐⭐⭐⭐
**为什么 P1？**
- 独立模块，不影响其他开发
- 技术成熟（matplotlib），风险低
- 是最终输出的关键环节

**关键任务：**
- ✅ 使用 matplotlib 渲染 Latex
- ✅ 支持单个/多个公式
- ✅ 配置 DPI、字体大小等参数

**建议：**
- 可以**提前开发**（不依赖其他模块）
- 先用硬编码的 Latex 测试渲染效果

---

## 🔶 P2 优先级（技术难度较高，可延后）

### 5. Day 3: 图片题型识别示例 ⭐⭐⭐
**为什么 P2？**
- 多模态模型调用仍需一定探索
- 主要用于演示题目图片 → 分类结果的流程
- 不影响主线文本推理，可按需实现

**关键任务：**
- ✅ 准备示例题目图片
- ✅ 设计题目分类 schema（题型/主题/难度）
- ✅ 编写调用 `classify_question_image` 的脚本或入口
- ✅ 打印/保存分类结果

**建议：**
- 先跑通单张图片分类示例，再考虑批量化
- 若无图片需求，可跳过该模块

---

### 6. Day 6: 整合所有模块 ⭐⭐⭐
**为什么 P2？**
- 必须等前面模块都完成
- 主要是串联工作，技术难度不高

**关键任务：**
- ✅ 在 `main.py` 中串联所有模块
- ✅ 统一日志系统
- ✅ 实现 CLI 或简单 API

---

## 📝 P3 优先级（最后完善）

### 7. Day 7: 测试 + 文档 ⭐⭐
**为什么 P3？**
- 在功能都完成后再做
- 可以边开发边写文档

---

## 🚀 推荐的开发顺序（优化版）

### 第1-2天：并行开发
```
Day 1 上午：项目框架搭建
Day 1 下午 + Day 2：文本处理模块 + 大模型对接（MVP）
```

### 第3天：Latex 渲染
```
Day 3：Latex → 图片渲染模块
（此时可以测试：文本 → LLM → Latex → 图片的完整流程）
```

### 第3天：图片题型识别
```
Day 3：构建 `image_classifier` 示例
(示例：图片 → 大模型分类 → 返回题目类型)
```

### 第6天：整合
```
Day 6：整合所有模块，完善 main.py
```

### 第7天：测试和文档
```
Day 7：测试用例 + 完善 README + Demo
```

---

## 💡 关键建议

### 1. **利用现有优势**
- 你已经有了 `ThinkThinkSyn` 客户端
- 可以先跳过 API 对接，直接测试 LLM 功能
- **建议先实现最小可行版本（MVP）**：文本 → LLM → Latex → 图片

### 2. **分阶段验证**
- **阶段1**：纯文本流程（Day 1-2-4-5）
- **阶段2**：图片题型识别示例（Day 3，可选）
- **阶段3**：整合优化（Day 6-7）

### 3. **风险控制**
- 图片题型识别依赖多模态模型，注意 QPS 与费用
- 若图片模块未完成，不影响主线文本流程
- Latex 渲染是成熟技术，风险低

### 4. **快速迭代**
- 每天都要有**可运行的版本**
- 不要等到所有模块完成再测试
- 边开发边测试，及时发现问题

---

## 📋 每日检查清单

### Day 1 结束
- [ ] 项目结构完整
- [ ] README 包含架构说明
- [ ] 能运行 `python main.py --help`

### Day 2 结束
- [ ] 文本处理模块可用
- [ ] 能调用 LLM 并得到响应

### Day 3 结束（如果先做 Latex）
- [ ] 能渲染 Latex 为图片
- [ ] 或者 图片题型识别示例可运行

### Day 4 结束
- [ ] 完整的文本 → LLM → Latex → 图片流程跑通

### Day 5 结束
- [ ] 图片题型识别示例完善（或 Latex 渲染完成）

### Day 6 结束
- [ ] 所有模块整合完成
- [ ] 支持文本和图片两种输入

### Day 7 结束
- [ ] 有测试用例
- [ ] README 完整
- [ ] 可以演示 Demo

---

## 🎯 总结

**最优开发顺序：**
1. **Day 1**：框架搭建（必须）
2. **Day 2 + Day 4**：文本处理 + LLM 对接（并行，快速验证）
3. **Day 5**：Latex 渲染（独立，风险低）
4. **Day 3**：图片题型识别示例（可选）
5. **Day 6**：整合（串联所有模块）
6. **Day 7**：测试文档（最后完善）

**核心原则：**
- ✅ 先跑通核心流程（文本 → LLM → Latex → 图片）
- ✅ 图片题型识别按需引入
- ✅ 每天都要有可运行的版本
- ✅ 利用现有 ThinkThinkSyn 客户端优势

