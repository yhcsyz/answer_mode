"""图片分类模块

负责将题目图片发送给大模型，返回题目类型、主题、难度等信息。
使用 Pydantic schema 约束输出格式。
"""

import base64
from pathlib import Path
from typing import Optional

from config.config import (
    ClassificationResult, ClassifiedQuestion,
    ENABLE_JSON_SCHEMA
)
from src.model_inference import ModelInference, get_inference
from utils.logger import default_logger


def image_to_base64(image_path: Path) -> Optional[str]:
    """
    将图片文件转换为 base64 编码字符串
    
    Args:
        image_path: 图片文件路径
    
    Returns:
        base64 编码的字符串（data URI 格式），如果失败则返回 None
    """
    try:
        image_path = Path(image_path)
        if not image_path.exists():
            default_logger.error(f"图片文件不存在: {image_path}")
            return None
        
        # 读取图片文件
        with open(image_path, 'rb') as f:
            image_data = f.read()
        
        # 转换为 base64
        base64_data = base64.b64encode(image_data).decode('utf-8')
        
        # 根据文件扩展名确定 MIME 类型
        ext = image_path.suffix.lower()
        mime_types = {
            '.png': 'image/png',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.gif': 'image/gif',
            '.webp': 'image/webp',
        }
        mime_type = mime_types.get(ext, 'image/png')
        
        # 返回 data URI 格式
        data_uri = f"data:{mime_type};base64,{base64_data}"
        
        default_logger.debug(f"图片转换为 base64 成功: {image_path}")
        return data_uri
        
    except Exception as e:
        default_logger.error(f"图片转换失败 {image_path}: {e}")
        return None


def build_classification_prompt() -> str:
    """
    构建题目分类的 prompt
    
    Returns:
        分类 prompt 文本
    """
    return """请分析这张数学题目图片，并返回以下信息：

1. 题目类型/格式（computation/proof/derivation/multiple_choice/fill_blank）
2. 数学领域（从以下选项中选择：algebra, functions, trigonometry, calculus, probability, statistics, geometry, vectors, number_patterns, sequences_series, complex_numbers, matrices, polynomials, linear_algebra, number_theory, mixed, unknown）
3. 难度（HK_highschool/unknown）
4. 是否需要图形（true/false）
5. 题目的语义提示（简要概括题意）
6. 目标输出语言（zh-HK/en）
7. 是否包含多个小问（true/false）

请严格按照 JSON Schema 格式返回结果。"""


def get_classification_json_schema() -> dict:
    """
    获取分类结果的 JSON Schema（用于约束模型输出）
    
    Returns:
        JSON Schema 字典
    """
    return {
        "type": "object",
        "properties": {
            "question_count": {
                "type": "integer",
                "minimum": 1,
                "description": "题目数量（v1基本=1）"
            },
            "questions": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "subject": {
                            "type": "string",
                            "enum": [
                                "algebra", "functions", "trigonometry", "calculus",
                                "probability", "statistics", "geometry", "vectors",
                                "number_patterns", "sequences_series", "complex_numbers",
                                "matrices", "polynomials", "linear_algebra",
                                "number_theory", "mixed", "unknown"
                            ],
                            "description": "数学领域"
                        },
                        "format": {
                            "type": "string",
                            "enum": [
                                "computation", "proof", "derivation",
                                "multiple_choice", "fill_blank"
                            ],
                            "description": "题型/格式"
                        },
                        "difficulty": {
                            "type": "string",
                            "enum": ["HK_highschool", "unknown"],
                            "description": "难度"
                        },
                        "need_diagram": {
                            "type": "boolean",
                            "description": "是否需要/包含图形"
                        },
                        "confidence": {
                            "type": "number",
                            "minimum": 0,
                            "maximum": 1,
                            "description": "分类置信度"
                        },
                        "semantic_hint": {
                            "type": "string",
                            "description": "题意语义提示（非OCR，允许概括）"
                        }
                    },
                    "required": ["subject", "format"]
                },
                "minItems": 1
            },
            "language": {
                "type": "string",
                "enum": ["zh-HK", "en"],
                "description": "目标输出语言"
            },
            "has_multiple_parts": {
                "type": "boolean",
                "description": "单题是否含多小问"
            },
            "notes": {
                "type": "string",
                "description": "备注"
            }
        },
        "required": ["question_count", "questions", "language"]
    }


async def classify_question_image(
    image_path: Path,
    inference: Optional[ModelInference] = None
) -> Optional[ClassificationResult]:
    """
    对题目图片进行分类，返回题目类型、主题、难度等信息
    
    Args:
        image_path: 题目图片路径
        inference: 模型推理实例（可选，如果为 None 则使用默认实例）
    
    Returns:
        ClassificationResult 对象，如果分类失败则返回 None
    """
    image_path = Path(image_path)
    
    if not image_path.exists():
        default_logger.error(f"图片文件不存在: {image_path}")
        return None
    
    # 转换图片为 base64
    image_base64 = image_to_base64(image_path)
    if not image_base64:
        return None
    
    # 构建 medias 参数
    medias = {
        0: {
            "type": "image",
            "content": image_base64
        }
    }
    
    # 构建 prompt
    prompt = build_classification_prompt()
    
    # 获取 JSON Schema
    json_schema = get_classification_json_schema() if ENABLE_JSON_SCHEMA else None
    
    # 获取推理实例
    if inference is None:
        inference = get_inference()
    
    default_logger.info(f"开始分类题目图片: {image_path}")
    
    try:
        # 调用大模型进行分类
        result = await inference.inference(
            prompt=prompt,
            medias=medias,
            json_schema=json_schema,
            topic="图片分类"
        )
        
        # 解析返回的 JSON
        answer_text = result['answer_text']
        
        # 尝试解析 JSON
        import json
        try:
            # 尝试提取 JSON（可能包含 markdown 代码块）
            if '```json' in answer_text:
                json_str = answer_text.split('```json')[1].split('```')[0].strip()
            elif '```' in answer_text:
                json_str = answer_text.split('```')[1].split('```')[0].strip()
            else:
                json_str = answer_text.strip()
            
            data = json.loads(json_str)
            
            # 验证并转换为 Pydantic 模型
            classification_result = ClassificationResult(**data)
            
            default_logger.info(f"图片分类成功: {image_path}")
            return classification_result
            
        except json.JSONDecodeError as e:
            default_logger.error(f"解析分类结果 JSON 失败: {e}")
            default_logger.error(f"返回文本: {answer_text[:500]}")
            return None
        except Exception as e:
            default_logger.error(f"创建分类结果对象失败: {e}")
            return None
            
    except Exception as e:
        default_logger.error(f"图片分类失败: {e}")
        return None

