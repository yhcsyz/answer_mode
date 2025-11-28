"""解答相关的 API 路由"""

import base64
import tempfile
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse

from app.solver import get_solver
from api.schemas import (
    SolveTextRequest, SolveImageRequest, SolveResponse,
    ClassificationInfo, InferenceInfo
)
from utils.logger import default_logger

router = APIRouter(prefix="/solve", tags=["solver"])


@router.post("/text", response_model=SolveResponse)
async def solve_from_text(request: SolveTextRequest):
    """
    从文本输入解答数学问题
    
    - **question_text**: 题目文本（必需）
    - **topic**: 题目主题（可选）
    - **custom_prompt_template**: 自定义 prompt 模板（可选）
    - **render_latex**: 是否将 LaTeX 渲染为图片（默认 False）
    """
    try:
        solver = get_solver()
        result = await solver.solve_from_text(
            question_text=request.question_text,
            topic=request.topic,
            custom_prompt_template=request.custom_prompt_template,
            render_latex=request.render_latex
        )
        
        # 构建响应
        classification_info = None
        if result.classification:
            q = result.classification.questions[0] if result.classification.questions else None
            classification_info = ClassificationInfo(
                subject=q.subject if q else None,
                format=q.format if q else None,
                semantic_hint=q.semantic_hint if q else None,
                questions=[q.model_dump() for q in result.classification.questions] if result.classification.questions else None
            )
        
        inference_info = None
        if result.inference_result:
            inference_info = InferenceInfo(
                input_tokens=result.inference_result.get("input_tokens", 0),
                output_tokens=result.inference_result.get("output_tokens", 0)
            )
        
        return SolveResponse(
            success=True,
            answer_text=result.answer_text,
            classification=classification_info,
            inference_info=inference_info,
            rendered_images=[str(p) for p in result.rendered_images],
            metadata=result.metadata
        )
    except Exception as e:
        default_logger.error(f"文本解答失败: {e}")
        return SolveResponse(
            success=False,
            answer_text="",
            error=str(e)
        )


@router.post("/image", response_model=SolveResponse)
async def solve_from_image(
    file: UploadFile = File(..., description="题目图片文件"),
    use_classification: bool = Form(True, description="是否先进行分类"),
    render_latex: bool = Form(False, description="是否将 LaTeX 渲染为图片")
):
    """
    从图片输入解答数学问题
    
    - **file**: 题目图片文件（必需，支持 PNG、JPG、JPEG 等格式）
    - **use_classification**: 是否先进行分类（默认 True）
    - **render_latex**: 是否将 LaTeX 渲染为图片（默认 False）
    """
    # 验证文件类型
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="文件必须是图片格式")
    
    # 创建临时文件保存上传的图片
    temp_file = None
    try:
        # 读取文件内容
        file_content = await file.read()
        
        # 创建临时文件
        suffix = Path(file.filename).suffix if file.filename else ".png"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(file_content)
            temp_file = Path(tmp.name)
        
        # 调用解答器
        solver = get_solver()
        result = await solver.solve_from_image(
            image_path=temp_file,
            use_classification=use_classification,
            render_latex=render_latex
        )
        
        # 构建响应
        classification_info = None
        if result.classification:
            q = result.classification.questions[0] if result.classification.questions else None
            classification_info = ClassificationInfo(
                subject=q.subject if q else None,
                format=q.format if q else None,
                semantic_hint=q.semantic_hint if q else None,
                questions=[q.model_dump() for q in result.classification.questions] if result.classification.questions else None
            )
        
        inference_info = None
        if result.inference_result:
            inference_info = InferenceInfo(
                input_tokens=result.inference_result.get("input_tokens", 0),
                output_tokens=result.inference_result.get("output_tokens", 0)
            )
        
        return SolveResponse(
            success=True,
            answer_text=result.answer_text,
            classification=classification_info,
            inference_info=inference_info,
            rendered_images=[str(p) for p in result.rendered_images],
            metadata=result.metadata
        )
    except Exception as e:
        default_logger.error(f"图片解答失败: {e}")
        return SolveResponse(
            success=False,
            answer_text="",
            error=str(e)
        )
    finally:
        # 清理临时文件
        if temp_file and temp_file.exists():
            try:
                temp_file.unlink()
            except Exception as e:
                default_logger.warning(f"删除临时文件失败: {e}")

