

import os
from typing import Literal, List, Optional
from pydantic import BaseModel, Field

# ==========================
# 基本 API 配置
# ==========================


# 认证（如果需要）
API_KEY = os.getenv("TTS_APIKEY", "bq8m4hvTBbxRqJ2sA3B8ISEVJclgmsCtJaa4YTlYWYaK4JHIoP8BROjVnQNcs47B")




# ==========================
# 模型相关
# ==========================

# 你系统用 model_filter 来筛选模型
DEFAULT_MODEL_FILTER = "name == Qwen/Qwen3-Omni-30B-A3B-Instruct"

# 默认 JSON Schema 输出启用
ENABLE_JSON_SCHEMA = True


# ==========================
# LaTeX 渲染相关（只输出 PNG 图片）
# ==========================

# PNG 图片输出目录
LATEX_PNG_DIR = os.getenv("LATEX_PNG_DIR", "./data/output")


# ==========================
# 缓存（你说不清楚 → 我给默认禁用）
# ==========================

CACHE_ENABLED = False
CACHE_DIR = "./cache"


# ==========================
# 日志配置（简单 info）
# ==========================

LOG_LEVEL = "INFO"


# ==========================
# HKDSE 数学解题 LaTeX 模板
# ==========================

LATEX_TEMPLATE = r"""
\documentclass{article}
\usepackage{amsmath, amssymb}
\usepackage{geometry}
\geometry{margin=1in}

\begin{document}

\section*{Topic}
{topic}

\section*{Question}
{question}

\section*{Solution}
{solution}

\end{document}
""".strip()




# 题目格式/题型
QFormat = Literal[
    "computation",      # 计算题
    "proof",            # 证明题
    "derivation",       # 推导题
    "multiple_choice",  # 选择题
    "fill_blank"        # 填空题
]

# 数学领域（以 HKDSE 数学主题为主）
Subject = Literal[
    # HKDSE 核心主题
    "algebra",              # 代数 (Algebra)
    "functions",            # 函数 (Functions)
    "trigonometry",         # 三角学 (Trigonometry)
    "calculus",             # 微积分 (Calculus)
    "probability",          # 概率 (Probability)
    "statistics",           # 统计 (Statistics)
    "geometry",             # 几何 (Geometry)
    "vectors",              # 向量 (Vectors)
    "number_patterns",      # 数字模式 (Number Patterns)
    "sequences_series",     # 序列与级数 (Sequences & Series)
    "complex_numbers",      # 复数 (Complex Numbers)
    "matrices",             # 矩阵 (Matrices)
    "polynomials",          # 多项式 (Polynomials)

    # 其他通用主题
    "linear_algebra",       # 线性代数
    "number_theory",        # 数论
    "mixed",                # 混合主题
    "unknown"               # 未知/未分类
]


# ==========================
# HKDSE 数学解题 Prompt（来自 schemas）
# ==========================
'''
"生成一个 matplotlib 图形，包含混排文本和公式。公式需要使用 matplotlib mathtext 渲染，所有公式请使用 raw string (r"...") 和 LaTeX 风格公式 ($...$ 或 $$...$$)。避免使用 matplotlib mathtext 不支持的命令，例如 \text{}、\begin{align}、\newcommand 等。请确保渲染成功并且格式清晰。使用 stix 字体配置，以确保兼容性。" 
'''
HKDSE_GENERAL_SOLVE_PROMPT = r"""
你是一名资深香港中学文凭试（HKDSE）数学科导师。
你的任务是：**根据 HKDSE Past Paper 标准风格，解答数学题，并写出清晰步骤与最终答案。**

【核心要求】
- **只解答下面给出的具体题目，不要解答其他题目**
- **必须仔细阅读题目内容，理解题目的具体要求**
- **你的解答必须直接对应题目中给出的问题**
- 只解题（不出题、不检查学生答案）
- 风格必须符合 HKDSE marking scheme
- 步骤是「DSE 适中长度」
- **输出必须是纯文本格式，可以直接保存为 .txt 文件**
- **不要输出 LaTeX 文档结构（\documentclass、\begin{document} 等），只输出解答内容**
- **公式使用 Markdown 风格的数学标记：$公式$（行内）或 $$公式$$（块级）**

【输出格式规范】（必须严格遵守）

1. 文本格式：
   - 使用普通文本，直接书写中文和英文
   - 使用简单的标题格式：用空行分隔，可以用 "题目："、"解答：" 等标记
   - 使用普通段落，自然换行

2. 数学公式格式（重要）：
   - **行内公式**：必须使用 $ ... $ 包裹
     例如：根据勾股定理 $a^2 + b^2 = c^2$，我们可以得出...
   - **独立公式（块级公式）**：必须使用 $$ ... $$ 包裹
     例如：
     $$
     \int_0^1 x^2 \, dx = \frac{1}{3}
     $$

3. LaTeX 公式语法（必须完整、正确）：
   - \frac{分子}{分母}（不要写成 \frac12 或 \frac 1 2）
   - \sqrt{内容}（不要写成 \sqrtx）
   - \int_{下限}^{上限}（不要省略花括号）
   - \sum_{i=1}^{n}（不要省略花括号）
   - 所有命令参数必须用花括号 {} 包裹

4. 常见错误示例：
   - ❌ 错误：\frac12、\sqrtx、\int_0^1、\sum_i^n
   - ✅ 正确：\frac{1}{2}、\sqrt{x}、\int_{0}^{1}、\sum_{i=1}^{n}

5. 几何与积分题：
   - 勾股定理等几何公式必须用数学环境：
     $$
     OM^2 = OA^2 - AM^2
     $$
   - 变量替换、极限等必须在数学模式中：
     $$
     u = \sin x,\quad du = \cos x \, dx
     $$

【输出结构模板】（请严格按照此格式输出）

**⚠️ 重要提示：请仔细阅读并理解以下题目，然后针对这个具体题目进行解答。不要解答其他题目或给出通用答案。**

题目：
{question}

**请确保你的解答是针对上述题目的，不要解答其他题目或给出通用答案。**

解答：

分析：
（在此写出对题目的分析，明确已知条件和求解目标。必须基于上述题目内容进行分析。）

解题步骤：

1. 步骤1：（说明步骤内容）
   根据...，我们可以得到 $公式$。

2. 步骤2：（说明步骤内容）
   使用...方法，得到：
   $$
   公式内容
   $$

3. 步骤3：（继续步骤）
   ...

最终答案：

$$
答案公式
$$

或

最终答案为：$答案公式$。

【多题目处理】

如果有多道题，使用以下格式：

第1题：题目标题

（题目内容）

解答：

（解答内容）

---

第2题：题目标题

（题目内容）

解答：

（解答内容）

【重要提醒 - 输出格式要求】
- 输出必须是纯文本格式，不要包含 LaTeX 文档结构（\documentclass、\begin{document} 等）
- **文本与公式混排直接写在一个字符串里**，使用 $...$（行内）或 $$...$$（块级）包裹公式
- **公式需要使用 matplotlib mathtext 渲染**，所有公式使用 LaTeX 风格公式（$...$ 或 $$...$$）
- 公式内部使用完整的 LaTeX 语法（\frac{}{}、\sqrt{} 等），所有参数必须用花括号包裹
- 直接使用 UTF-8 中文，不需要转义
- **避免使用 matplotlib mathtext 不支持的命令**，包括但不限于：
  * \text{}（文本命令，mathtext 不支持）
  * \begin{align}、\begin{cases}、\begin{array} 等环境（mathtext 不支持多行对齐环境）
  * \newcommand、\def 等自定义命令（mathtext 不支持）
  * \usepackage、\documentclass 等文档命令（mathtext 不支持）
- **使用基础命令**（mathtext 支持的命令）：\frac{}{}、\sqrt{}、\int、\sum、\prod、\lim、\sin、\cos、\tan、\log、\ln、\exp、\left、\right、\left[、\right]、\left(、\right)、\left\{、\right\} 等
- **确保公式语法正确**，后续用 matplotlib 的 STIX 字体集渲染（使用 stix 字体配置，以确保兼容性）
- **请确保渲染成功并且格式清晰**

【matplotlib mathtext 渲染说明】
- 所有公式将使用 matplotlib mathtext 渲染（使用 STIX 字体配置）
- 公式中的反斜杠不需要转义（代码层面会使用 raw string 处理）
- 文本与公式混排直接写在一个字符串里，matplotlib 会自动识别 $...$ 中的公式
- 这是最稳定、几乎不会报错的 LaTeX 渲染方式

【公式格式示例】
- 行内公式：根据勾股定理，我们有 $a^2 + b^2 = c^2$。
- 块级公式：
  $$
  x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}
  $$
- 文本与公式混排：计算积分 $\int_0^1 x^2 dx$，根据公式得到 $\frac{1}{3}$。

【⚠️ 最重要提醒 - 请务必遵守】
- **请仔细阅读下面给出的题目内容**
- **你的解答必须完全针对这个具体题目**
- **不要忽略题目中的任何条件、数值、表达式或要求**
- **确保你的解答与题目要求完全一致**
- **如果题目给出了具体的函数、数值或表达式，请在解答中使用这些具体内容**
- **不要解答其他题目或给出通用答案**

现在开始解答以下题目：

题目：
{question}

**请针对上述题目进行解答，确保解答与题目完全对应。在开始解答前，请先确认你理解题目的具体要求。**

""".strip()


# ==========================
# 题目分类相关类
# ==========================

class ClassifiedQuestion(BaseModel):
    """分类后的题目信息"""
    subject: Subject = Field(..., description="数学领域")
    format: QFormat = Field(..., description="题型/格式")
    difficulty: Literal["HK_highschool", "unknown"] = "HK_highschool"
    need_diagram: bool = Field(False, description="是否需要/包含图形")
    confidence: float = Field(default=0.5, ge=0, le=1, description="分类置信度")
    
    # 非OCR语义摘要：不是逐字识别，只是让后面路由更稳
    semantic_hint: Optional[str] = Field(
        None, description="题意语义提示（非OCR，允许概括）"
    )


class ClassificationResult(BaseModel):
    """题目分类结果"""
    question_count: int = Field(ge=1, description="题目数量（v1基本=1）")
    questions: List[ClassifiedQuestion]
    language: Literal["zh-HK", "en"] = Field(..., description="目标输出语言")
    has_multiple_parts: bool = Field(False, description="单题是否含多小问")
    notes: Optional[str] = None


# ==========================
# 构建默认 payload（根据你的 API 结构）
# ==========================

def build_llm_payload(prompt: str, medias: dict | None = None, json_schema=None):
    """
    构建符合你现有 tts.completion() 调用格式的 payload
    """
    message = {"role": "user", "content": prompt}

    if medias:
        message["medias"] = medias

    payload = {
        "messages": [message],
        "model_filter": DEFAULT_MODEL_FILTER,
    }

    if json_schema and ENABLE_JSON_SCHEMA:
        payload["json_schema"] = json_schema

    return payload
