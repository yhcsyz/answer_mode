"""文本格式化模块

将大模型输出的文本转换为纯文本格式，处理公式标记。
公式使用 $公式$（行内）或 $$公式$$（块级）标记，内部使用 LaTeX 语法。
"""

import re
from typing import Optional
from pathlib import Path

# 尝试导入配置模块
try:
    from utils.logger import default_logger
    from utils.file_utils import ensure_dir
except ImportError:
    import logging
    logging.basicConfig(level=logging.INFO)
    default_logger = logging.getLogger(__name__)
    
    def ensure_dir(path):
        path = Path(path)
        if not path.exists():
            path.mkdir(parents=True, exist_ok=True)


def convert_latex_to_markdown(text: str) -> str:
    r"""
    将 LaTeX 格式的文本转换为 Markdown 格式（纯文本）
    
    将 LaTeX 的数学环境转换为 Markdown 的公式标记：
    - \[ ... \] → $$ ... $$
    - \( ... \) → $ ... $
    - 保留已有的 $ ... $ 格式
    
    Args:
        text: 原始文本（可能包含 LaTeX 格式）
    
    Returns:
        转换后的纯文本格式
    """
    # 移除 LaTeX 文档结构
    text = re.sub(r'\\documentclass.*?\{[^}]+\}', '', text, flags=re.DOTALL)
    text = re.sub(r'\\usepackage.*?\{[^}]+\}', '', text)
    text = re.sub(r'\\geometry.*?\{[^}]+\}', '', text)
    text = re.sub(r'\\begin\{document\}', '', text)
    text = re.sub(r'\\end\{document\}', '', text)
    
    # 转换 LaTeX 数学环境为 Markdown 格式
    # \[ ... \] → $$ ... $$
    text = re.sub(r'\\\[(.*?)\\\]', r'$$\1$$', text, flags=re.DOTALL)
    
    # \( ... \) → $ ... $
    text = re.sub(r'\\\((.*?)\\\)', r'$\1$', text)
    
    # 处理 LaTeX 章节命令，转换为简单文本
    text = re.sub(r'\\section\*?\{([^}]+)\}', r'\1\n', text)
    text = re.sub(r'\\subsection\*?\{([^}]+)\}', r'\1\n', text)
    text = re.sub(r'\\subsubsection\*?\{([^}]+)\}', r'\1\n', text)
    
    # 处理文本格式命令
    text = re.sub(r'\\textbf\{([^}]+)\}', r'\1', text)
    text = re.sub(r'\\textit\{([^}]+)\}', r'\1', text)
    text = re.sub(r'\\emph\{([^}]+)\}', r'\1', text)
    
    # 处理换行
    text = text.replace('\\\\', '\n')
    text = text.replace('\\par', '\n\n')
    
    # 清理多余空白行
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    return text.strip()


def ensure_markdown_formula_format(text: str) -> str:
    r"""
    确保公式使用正确的 Markdown 格式
    
    检查并修正公式格式：
    - 确保行内公式使用 $ ... $
    - 确保块级公式使用 $$ ... $$
    - 将 LaTeX 格式（\[...\]、\(...\)）转换为 Markdown 格式
    
    Args:
        text: 文本内容
    
    Returns:
        格式化后的文本
    """
    # 如果文本中包含 LaTeX 文档结构，先转换
    if '\\documentclass' in text or '\\begin{document}' in text:
        text = convert_latex_to_markdown(text)
    
    # 确保块级公式使用 $$
    # 匹配 \[...\] 格式，转换为 $$...$$
    text = re.sub(r'\\\[(.*?)\\\]', r'$$\1$$', text, flags=re.DOTALL)
    
    # 确保行内公式使用单个 $
    # 匹配 \(...\) 格式，转换为 $...$
    text = re.sub(r'\\\((.*?)\\\)', r'$\1$', text)
    
    # 如果已经是 $...$ 或 $$...$$ 格式，保持不变
    
    return text


def save_as_text(content: str, output_path: Path, ensure_formula_format: bool = True) -> bool:
    """
    保存内容为纯文本文件（.txt）
    
    Args:
        content: 文本内容
        output_path: 输出文件路径
        ensure_formula_format: 是否确保公式格式正确
    
    Returns:
        是否成功
    """
    try:
        ensure_dir(output_path.parent)
        
        if ensure_formula_format:
            content = ensure_markdown_formula_format(content)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        default_logger.info(f"已保存文本文件: {output_path}")
        return True
    except Exception as e:
        default_logger.error(f"保存文本文件失败: {e}")
        return False

