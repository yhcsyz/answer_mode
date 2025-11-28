"""API 请求和响应模型"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class SolveTextRequest(BaseModel):
    """文本解答请求"""
    question_text: str = Field(..., description="题目文本")
    topic: Optional[str] = Field(None, description="题目主题（可选）")
    custom_prompt_template: Optional[str] = Field(None, description="自定义 prompt 模板（可选）")
    render_latex: bool = Field(False, description="是否将 LaTeX 渲染为图片")


class SolveImageRequest(BaseModel):
    """图片解答请求"""
    use_classification: bool = Field(True, description="是否先进行分类")
    render_latex: bool = Field(False, description="是否将 LaTeX 渲染为图片")


class ClassificationInfo(BaseModel):
    """分类信息"""
    subject: Optional[str] = None
    format: Optional[str] = None
    semantic_hint: Optional[str] = None
    questions: Optional[List[Dict[str, Any]]] = None


class InferenceInfo(BaseModel):
    """推理信息"""
    input_tokens: int = 0
    output_tokens: int = 0


class SolveResponse(BaseModel):
    """解答响应"""
    success: bool = Field(..., description="是否成功")
    answer_text: str = Field(..., description="解答文本")
    classification: Optional[ClassificationInfo] = Field(None, description="分类信息（仅图片输入）")
    inference_info: Optional[InferenceInfo] = Field(None, description="推理信息")
    rendered_images: List[str] = Field(default_factory=list, description="渲染的图片路径列表")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="其他元数据")
    error: Optional[str] = Field(None, description="错误信息（如果失败）")


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str = "ok"
    message: str = "API is running"

