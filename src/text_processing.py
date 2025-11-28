"""文本处理模块

只负责构建发送给大模型的 prompt。
输入文本保持原样，不做任何处理。
"""

from typing import Optional

from config.config import HKDSE_GENERAL_SOLVE_PROMPT
from utils.logger import default_logger


def build_prompt(
    question: str,
    topic: Optional[str] = None,
    custom_prompt_template: Optional[str] = None
) -> str:
    """
    构建发送给大模型的 prompt
    
    Args:
        question: 题目文本（保持原样，不做处理）
        topic: 题目主题（可选）
        custom_prompt_template: 自定义 prompt 模板（可选，默认使用 HKDSE_GENERAL_SOLVE_PROMPT）
    
    Returns:
        构建好的 prompt
    """
    template = custom_prompt_template or HKDSE_GENERAL_SOLVE_PROMPT
    
    # 替换 {{topic}} 占位符
    if topic:
        template = template.replace("{{topic}}", topic)
    else:
        template = template.replace("{{topic}}", "未知主题")
    
    # 替换 {question} 占位符（直接使用原始输入，不做任何处理）
    # 注意：prompt 模板中可能有多处 {question}，需要全部替换
    template = template.replace("{question}", question)
    
    # 记录构建的 prompt（用于调试）
    default_logger.debug(f"Prompt 构建完成，长度: {len(template)}")
    default_logger.debug(f"题目内容: {question[:200]}...")  # 只记录前200字符
    
    return template
