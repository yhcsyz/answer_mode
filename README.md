# ThinkThinkSyn 数学问题解答器

一个基于 ThinkThinkSyn AI API 的数学问题解答工具，支持文本输入，并提供题目图片类型识别示例，自动生成解答与 LaTeX 渲染图片。

## 🎯 功能特性

- ✅ **文本输入处理**：自动清理文本、识别公式、构建 prompt
- ✅ **大模型推理**：基于 ThinkThinkSyn API 进行问题解答
- ✅ **LaTeX 渲染**：将公式渲染为高质量 PNG 图片
- ✅ **图片题型识别**：上传题目图片由大模型判断题目类型
- ✅ **完整流程**：从输入到输出的端到端解决方案

## 📋 

py313_env\Scripts\Activate.ps1  

```
thinkthinksyn-main/
├── main.py                   # CLI 入口（命令行接口）
├── app/                      # 应用核心模块
│   ├── __init__.py
│   └── solver.py            # 数学问题解答器核心实现
├── src/                      # 核心功能模块
│   ├── __init__.py
│   ├── text_processing.py   # 文本处理模块
│   ├── model_inference.py   # 大模型对接模块
│   ├── latex_to_image_matplotlib.py    # LaTeX 渲染模块（matplotlib 版本）
│   └── image_classifier.py  # 图片题型识别模块
├── config/                   # 配置模块
│   ├── __init__.py
│   └── config.py            # 配置文件
├── examples/                 # 示例代码
│   ├── __init__.py
│   ├── example.py            # 基础使用示例
│   ├── async_example.py     # 异步编程示例
│   └── demo.py              # 演示代码
├── utils/                    # 工具函数
│   ├── __init__.py
│   ├── logger.py            # 日志工具
│   ├── file_utils.py        # 文件操作工具
│   └── async_utils.py      # 异步编程工具
├── test/                     # 测试文件
│   ├── test_utils.py
│   ├── test_text_processing.py
│   ├── test_model_inference.py
│   └── test_latex_render.py
├── design/                   # 设计文档目录
│   ├── README.md            # 设计文档说明
│   ├── PRIORITY_PLAN.md     # 开发优先级计划
│   └── ASYNC_GUIDE.md       # 异步编程指南
├── data/                     # 数据目录
│   ├── input/               # 输入文件
│   └── output/              # 输出文件
└── requirements.txt          # 依赖列表
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API Key

创建 `.env` 文件或设置环境变量：

```bash
export TTS_APIKEY="your_api_key_here"
```

或在 `.env` 文件中：
```
TTS_APIKEY=your_api_key_here
```

### 3. 运行示例

#### 文本输入

```bash
python main.py --text "求解方程 $x^2 + 2x + 1 = 0$"
```

#### 使用 Python 代码

```python
import asyncio
from main import MathProblemSolver

async def main():
    solver = MathProblemSolver()
    
    result = await solver.solve_from_text("求解方程 $x^2 = 4$")
    print(result['answer_text'])

asyncio.run(main())
```

#### 图片题目类型识别（示例脚本）

```bash
python test/testimage.py
```

或使用 `src.image_classifier.classify_question_image` 自定义调用。

## 📖 模块说明

### 1. 文本处理模块 (`text_processing.py`)

- 清理和格式化输入文本
- 识别和提取 LaTeX 公式
- 构建发送给大模型的 prompt

```python
from src.text_processing import process_text

result = process_text("求解方程 $x^2 = 4$")
print(result['formulas'])  # 提取的公式列表
print(result['prompt'])    # 构建的 prompt
```

### 2. 大模型对接模块 (`model_inference.py`)

- 调用 ThinkThinkSyn API 进行推理
- 解析模型输出，提取解答和 LaTeX 公式

```python
from src.model_inference import ModelInference

inference = ModelInference()
result = await inference.inference_from_text("求解方程 $x^2 = 4$")
print(result['answer_text'])
print(result['latex_formulas'])
```

### 3. LaTeX 渲染模块 (`latex_to_image_matplotlib.py`)

- 将 LaTeX 公式渲染为 PNG 图片
- 支持单个和多个公式渲染
- 可配置 DPI、字体大小等参数

```python
from src.latex_to_image_matplotlib import render_latex

path = render_latex("x^2 + y^2 = r^2", "output.png")
```

### 4. 图片题目分类模块 (`image_classifier.py`)

- 将题目图片发送给大模型，返回题目类型 / 主题 / 难度
- 使用 Pydantic schema 约束输出格式
- 可直接调用，也可参考 `test/testimage.py`

```python
from pathlib import Path
from src.image_classifier import classify_question_image

result = await classify_question_image(Path("test/picture.png"))
print(result.question_type, result.topic)
```

## 🧪 运行测试

```bash
# 测试文本处理模块
python test/test_text_processing.py

# 测试模型推理模块
python test/test_model_inference.py

# 测试 LaTeX 渲染模块
python test/test_latex_render.py
```

## ⚙️ 配置说明

编辑 `config.py` 可以修改：

- **模型配置**：temperature、max_tokens、system_prompt
- **文本处理**：公式识别模式、清理选项
- **渲染配置**：DPI、字体大小、输出格式

## 📝 输出格式

处理结果包含以下字段：

```python
{
    "cleaned_text": "清理后的文本",
    "formulas": [{"type": "inline", "latex": "x^2", "original": "$x^2$"}],
    "prompt": "构建的 prompt",
    "answer_text": "模型返回的解答文本",
    "latex_formulas": ["x^2 = 4", "y = mx + b"],
    "steps": ["步骤1", "步骤2"],
    "rendered_images": ["data/output/formula_0.png", ...],
    "input_tokens": 100,
    "output_tokens": 200
}
```

## 📚 设计文档

项目设计文档位于 `design/` 目录：

- **[开发优先级计划](design/PRIORITY_PLAN.md)** - 7天开发计划的优先级排序和开发路线
- **[异步编程指南](design/ASYNC_GUIDE.md)** - 异步编程最佳实践和使用指南

更多设计文档请查看 [design/README.md](design/README.md)。

## 📄 许可证

本项目基于 ThinkThinkSyn API 客户端构建。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

**注意**：使用前请确保已配置正确的 ThinkThinkSyn API Key。
