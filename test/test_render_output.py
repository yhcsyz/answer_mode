"""测试渲染 output 目录中的文本文件为图片

读取 data/output 目录中的所有 .txt 文件，使用 matplotlib 渲染为 PNG 图片。
"""

import sys
import os
from pathlib import Path

# 获取当前文件目录
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

from src.latex_to_image_matplotlib import render_latex_matplotlib
from utils.logger import default_logger


def find_txt_files(output_dir: Path) -> list[Path]:
    """查找所有 .txt 文件"""
    txt_files = list(output_dir.glob("*.txt"))
    return sorted(txt_files)


def render_txt_to_image(txt_file: Path, output_dir: Path) -> Path | None:
    """
    将 txt 文件渲染为 PNG 图片
    
    Args:
        txt_file: 输入的 .txt 文件路径
        output_dir: 输出目录
    
    Returns:
        渲染后的 PNG 文件路径，失败返回 None
    """
    try:
        # 读取文本内容
        with open(txt_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if not content.strip():
            default_logger.warning(f"文件为空，跳过: {txt_file}")
            return None
        
        # 生成输出文件名（将 .txt 替换为 .png）
        output_filename = txt_file.stem + ".png"
        output_path = output_dir / output_filename
        
        # 使用 matplotlib 渲染
        default_logger.info(f"正在渲染: {txt_file.name} -> {output_filename}")
        result_path = render_latex_matplotlib(
            latex_content=content,
            output_path=output_path,
            dpi=300,
            figsize=(12, 8)
        )
        
        if result_path and result_path.exists():
            default_logger.info(f"[成功] 渲染完成: {result_path}")
            return result_path
        else:
            default_logger.error(f"[失败] 渲染失败: {txt_file.name}")
            return None
            
    except Exception as e:
        default_logger.error(f"[错误] 渲染 {txt_file.name} 时出错: {e}")
        import traceback
        traceback.print_exc()
        return None


def main():
    """主函数：批量渲染 output 目录中的 txt 文件"""
    print("=" * 60)
    print("测试：渲染 output 目录中的文本文件为图片")
    print("=" * 60)
    print()
    
    # 确定输入和输出目录
    project_root = Path(parent_dir)
    output_dir = project_root / "data" / "output"
    
    if not output_dir.exists():
        print(f"[错误] 输出目录不存在: {output_dir}")
        return
    
    # 查找所有 .txt 文件
    txt_files = find_txt_files(output_dir)
    
    if not txt_files:
        print(f"[提示] 在 {output_dir} 中未找到 .txt 文件")
        return
    
    print(f"找到 {len(txt_files)} 个 .txt 文件:")
    for txt_file in txt_files:
        print(f"  - {txt_file.name}")
    print()
    
    # 批量渲染
    success_count = 0
    fail_count = 0
    
    for txt_file in txt_files:
        result = render_txt_to_image(txt_file, output_dir)
        if result:
            success_count += 1
        else:
            fail_count += 1
        print()
    
    # 输出统计
    print("=" * 60)
    print("渲染完成统计:")
    print(f"  成功: {success_count} 个")
    print(f"  失败: {fail_count} 个")
    print(f"  总计: {len(txt_files)} 个")
    print("=" * 60)
    
    if success_count > 0:
        print(f"\n渲染的图片保存在: {output_dir}")
        print("生成的 PNG 文件:")
        png_files = sorted(output_dir.glob("*.png"))
        for png_file in png_files:
            if png_file.stem in [txt.stem for txt in txt_files]:
                print(f"  - {png_file.name}")


if __name__ == "__main__":
    main()

