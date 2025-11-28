"""简单的 LaTeX 公式渲染测试（使用 matplotlib）

测试纯文本格式（$公式$ / $$公式$$）的渲染功能
"""
import sys
import os
from pathlib import Path

# 获取当前文件目录
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

from src.latex_to_image_matplotlib import render_latex_formula, render_latex_matplotlib
from src.text_formatter import ensure_markdown_formula_format, save_as_text


def test_basic():
    """基础测试：单个公式渲染"""
    print("=" * 60)
    print("LaTeX 公式渲染测试（matplotlib 方式）")
    print("=" * 60)
    print()
    
    # 检查依赖
    print("1. 检查依赖...")
    try:
        import matplotlib
        print("   matplotlib: [已安装]")
    except ImportError:
        print("   matplotlib: [未安装]（请运行: pip install matplotlib）")
        return
    
    print("\n2. 测试简单公式渲染...")
    
    # 测试简单公式（使用 raw string + $...$ 和 $$...$$ 格式）
    # 使用 raw string 避免转义问题，这是最稳定的渲染方式
    test_formulas = [
        (r"$x^2 + y^2 = r^2$", False, "行内公式"),
        (r"$$\int_0^1 x^2 dx = \frac{1}{3}$$", True, "块级公式"),
        (r"$$\sum_{i=1}^n i = \frac{n(n+1)}{2}$$", True, "求和公式"),
        (r"$E = mc^2$", False, "简单公式"),
        (r"$$\frac{-b \pm \sqrt{b^2 - 4ac}}{2a}$$", True, "二次方程求根公式"),
    ]
    
    output_dir = Path(parent_dir) / "data" / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    success_count = 0
    for idx, (formula, display, desc) in enumerate(test_formulas, 1):
        print(f"\n   测试 {idx}: {desc}")
        print(f"   公式: {formula}")
        output_path = output_dir / f"formula_{idx}_{desc.replace(' ', '_')}.png"
        
        try:
            # 提取公式内容（去掉 $ 标记）
            formula_content = formula.strip()
            if formula_content.startswith('$$') and formula_content.endswith('$$'):
                formula_content = formula_content[2:-2].strip()
            elif formula_content.startswith('$') and formula_content.endswith('$'):
                formula_content = formula_content[1:-1].strip()
            
            result = render_latex_formula(
                formula_content,
                output_path=output_path,
                dpi=300,
                display_mode=display
            )
            
            if result and result.exists():
                size = result.stat().st_size
                print(f"   [成功] 渲染成功: {result}")
                print(f"   文件大小: {size:,} 字节")
                success_count += 1
            else:
                print("   [失败] 渲染失败")
        except Exception as e:
            print(f"   [错误] 渲染出错: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print(f"测试完成！成功: {success_count}/{len(test_formulas)}")
    print("=" * 60)


def test_text_format():
    """测试文本格式化"""
    print("\n" + "=" * 60)
    print("测试文本格式化（纯文本 + $公式$ / $$公式$$）")
    print("=" * 60)
    
    # 测试文本内容（包含公式）
    # 文本与公式混排直接写在一个字符串里，使用 $...$ 和 $$...$$ 格式
    # 注意：公式中的反斜杠不需要转义，Python 会自动处理
    test_texts = [
        {
            "name: 简单文本,
            "content: "这是一个简单的文本，包含行内公式 r"$x^2 + y^2 = r^2$" 和块级公式 r"$$\\int_0^1 x^2 dx = \\frac{1}{3}$$"
        },
        {
            "name": "多公式文本",
            "content": "题目：求解方程\n\n解答：\n根据题意，我们有 $2x + 5 = 15$。\n\n移项得：$2x = 10$\n\n因此：$$x = 5$$\n\n最终答案为：$x = 5$"
        },
        {
            "name": "中文文本",
            "content": "题目：计算积分\n\n解答：\n我们需要计算 $$\\int_0^1 x^2 dx$$\n\n根据积分公式：\n$$\\int_0^1 x^2 dx = \\left[ \\frac{x^3}{3} \\right]_0^1 = \\frac{1}{3}$$\n\n因此，答案为 $\\frac{1}{3}$。"
        }
    ]
    
    output_dir = Path(parent_dir) / "data" / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    for idx, test_case in enumerate(test_texts, 1):
        print(f"\n   测试 {idx}: {test_case['name']}")
        
        # 确保公式格式正确
        formatted_text = ensure_markdown_formula_format(test_case['content'])
        
        # 保存为文本文件
        txt_path = output_dir / f"test_text_{idx}_{test_case['name']}.txt"
        if save_as_text(formatted_text, txt_path):
            print(f"   [成功] 已保存文本文件: {txt_path}")
        else:
            print(f"   [失败] 保存文本文件失败")
        
        # 使用 matplotlib 渲染为图片
        png_path = output_dir / f"test_text_{idx}_{test_case['name']}.png"
        result = render_latex_matplotlib(formatted_text, png_path, dpi=300)
        
        if result and result.exists():
            size = result.stat().st_size
            print(f"   [成功] 已渲染图片: {result}")
            print(f"   文件大小: {size:,} 字节")
        else:
            print(f"   [失败] 渲染图片失败")


def test_document():
    """测试完整文档渲染（纯文本格式）"""
    print("\n" + "=" * 60)
    print("测试完整文档渲染（纯文本格式）")
    print("=" * 60)
    
    # 纯文本格式的文档（包含 $公式$ 和 $$公式$$）
    # 文本与公式混排直接写在一个字符串里
    text_document = "题目：数学问题解答\n\n解答：\n\n问题 1：求解方程\n\n解方程：$2x + 5 = 15$\n\n解答：\n移项得：$2x = 10$\n因此：$$x = 5$$\n\n问题 2：计算积分\n\n计算积分：$$\\int_0^1 x^2 dx$$\n\n解答：\n根据积分公式：\n$$\\int_0^1 x^2 dx = \\left[ \\frac{x^3}{3} \\right]_0^1 = \\frac{1}{3}$$\n\n因此，答案为 $\\frac{1}{3}$。\n\n问题 3：求和公式\n\n计算：$$\\sum_{i=1}^{n} i = ?$$\n\n解答：\n根据求和公式：\n$$\\sum_{i=1}^{n} i = \\frac{n(n+1)}{2}$$\n\n当 $n = 10$ 时，结果为 $\\frac{10 \\times 11}{2} = 55$。\n"
    
    output_dir = Path(parent_dir) / "data" / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 确保公式格式正确
    formatted_text = ensure_markdown_formula_format(text_document)
    
    # 保存为文本文件
    txt_path = output_dir / "test_document.txt"
    if save_as_text(formatted_text, txt_path):
        print(f"[成功] 已保存文本文件: {txt_path}")
    else:
        print("[失败] 保存文本文件失败")
    
    # 使用 matplotlib 渲染为图片
    png_path = output_dir / "test_document.png"
    try:
        result = render_latex_matplotlib(formatted_text, png_path, dpi=300)
        
        if result and result.exists():
            size = result.stat().st_size
            print(f"[成功] 文档渲染成功: {result}")
            print(f"文件大小: {size:,} 字节")
        else:
            print("[失败] 文档渲染失败")
    except Exception as e:
        print(f"[错误] 文档渲染出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_basic()
    test_text_format()
    test_document()
