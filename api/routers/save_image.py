"""保存图片相关的 API 路由"""

import os
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse

from config.config import LATEX_PNG_DIR
from utils.logger import default_logger
from utils.file_utils import ensure_dir, get_unique_filename

router = APIRouter(prefix="/save-image", tags=["save"])


@router.post("")
async def save_image(
    file: UploadFile = File(..., description="图片文件"),
    type: str = Form("result_image", description="图片类型")
):
    """
    保存图片到后端 output 目录
    
    - **file**: 图片文件（必需）
    - **type**: 图片类型（可选，默认 result_image）
    """
    # 验证文件类型
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="文件必须是图片格式")
    
    try:
        # 确保输出目录存在
        output_dir = Path(LATEX_PNG_DIR)
        ensure_dir(output_dir)
        
        # 生成文件名
        if file.filename:
            base_name = Path(file.filename).stem
            extension = Path(file.filename).suffix or ".png"
        else:
            base_name = "result_image"
            extension = ".png"
        
        # 添加类型前缀
        if type:
            base_name = f"{type}_{base_name}"
        
        # 获取唯一文件名
        output_path = get_unique_filename(output_dir / f"{base_name}{extension}")
        
        # 保存文件
        file_content = await file.read()
        with open(output_path, 'wb') as f:
            f.write(file_content)
        
        default_logger.info(f"图片已保存: {output_path}")
        
        return JSONResponse({
            "success": True,
            "file_path": str(output_path),
            "filename": output_path.name,
            "message": "图片保存成功"
        })
        
    except Exception as e:
        default_logger.error(f"保存图片失败: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
                "message": "图片保存失败"
            }
        )

