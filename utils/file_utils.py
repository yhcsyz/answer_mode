"""文件操作工具模块"""

import json
from pathlib import Path
from typing import Any, Dict, Optional

from utils.logger import default_logger


def ensure_dir(path: Path) -> Path:
    """
    确保目录存在，如果不存在则创建
    
    Args:
        path: 目录路径
    
    Returns:
        目录路径
    """
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_json(data: Dict[str, Any], file_path: Path, indent: int = 2) -> None:
    """
    保存数据为 JSON 文件
    
    Args:
        data: 要保存的数据
        file_path: 文件路径
        indent: JSON 缩进空格数
    """
    file_path = Path(file_path)
    ensure_dir(file_path.parent)
    
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=indent)
        default_logger.debug(f"已保存 JSON 文件: {file_path}")
    except Exception as e:
        default_logger.error(f"保存 JSON 文件失败 {file_path}: {e}")
        raise


def load_json(file_path: Path) -> Optional[Dict[str, Any]]:
    """
    从 JSON 文件加载数据
    
    Args:
        file_path: 文件路径
    
    Returns:
        加载的数据，如果文件不存在或加载失败则返回 None
    """
    file_path = Path(file_path)
    
    if not file_path.exists():
        default_logger.warning(f"JSON 文件不存在: {file_path}")
        return None
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        default_logger.debug(f"已加载 JSON 文件: {file_path}")
        return data
    except Exception as e:
        default_logger.error(f"加载 JSON 文件失败 {file_path}: {e}")
        return None


def save_text(content: str, file_path: Path) -> None:
    """
    保存文本内容到文件
    
    Args:
        content: 文本内容
        file_path: 文件路径
    """
    file_path = Path(file_path)
    ensure_dir(file_path.parent)
    
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        default_logger.debug(f"已保存文本文件: {file_path}")
    except Exception as e:
        default_logger.error(f"保存文本文件失败 {file_path}: {e}")
        raise


def load_text(file_path: Path) -> Optional[str]:
    """
    从文件加载文本内容
    
    Args:
        file_path: 文件路径
    
    Returns:
        文本内容，如果文件不存在或加载失败则返回 None
    """
    file_path = Path(file_path)
    
    if not file_path.exists():
        default_logger.warning(f"文本文件不存在: {file_path}")
        return None
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        default_logger.debug(f"已加载文本文件: {file_path}")
        return content
    except Exception as e:
        default_logger.error(f"加载文本文件失败 {file_path}: {e}")
        return None


def get_unique_filename(base_path: Path, suffix: str = "") -> Path:
    """
    获取唯一的文件名（如果文件已存在，则添加数字后缀）
    
    Args:
        base_path: 基础文件路径
        suffix: 可选的后缀（在扩展名之前）
    
    Returns:
        唯一的文件路径
    """
    base_path = Path(base_path)
    
    if not base_path.exists():
        return base_path
    
    stem = base_path.stem
    ext = base_path.suffix
    parent = base_path.parent
    
    counter = 1
    while True:
        if suffix:
            new_name = f"{stem}{suffix}_{counter}{ext}"
        else:
            new_name = f"{stem}_{counter}{ext}"
        new_path = parent / new_name
        
        if not new_path.exists():
            return new_path
        
        counter += 1

