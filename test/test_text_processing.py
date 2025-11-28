"""文本处理模块测试"""
import sys
import os

# 获取当前文件（test_text_processing.py）的目录
current_dir = os.path.dirname(os.path.abspath(__file__))
# 定位到 src 的父目录（假设 test 与 src 同级）
parent_dir = os.path.dirname(current_dir)
# 将父目录加入 sys.path
sys.path.append(parent_dir)

# 之后即可正常导入
from src.text_processing import build_prompt


def test_build_prompt():
    """测试 prompt 构建功能"""
    print("=" * 50)
    print("测试 Prompt 构建功能")
    print("=" * 50)
    
    test_cases = [
        ("求解方程 x 的平方等于 4", "代数"),
        ("计算函数 f(x) = x^2 的导数", "微积分"),
        ("求解方程 $x^2 + 2x + 1 = 0$", None),  # 没有主题
    ]
    
    for question, topic in test_cases:
        prompt = build_prompt(question, topic=topic)
        print(f"题目: {question}")
        print(f"主题: {topic or '未指定'}")
        print(f"Prompt 长度: {len(prompt)}")
        print(f"Prompt 预览（前200字符）:")
        print(prompt[:200] + "...")
        print()


def test_prompt_with_formulas():
    """测试包含公式的 prompt 构建（支持 $公式$ / $$公式$$ 格式）"""
    print("=" * 50)
    print("测试包含公式的 Prompt 构建")
    print("=" * 50)
    
    # 测试各种输入格式（包括普通文本、Markdown 格式公式等）
    test_texts = [
        "求解方程 x 的平方等于 4",
        "求解方程 $x^2 = 4$",  # 行内公式
        "计算积分：$$\\int_0^1 x^2 dx$$",  # 块级公式
        "题目：已知 $f(x) = x^2$，求 $f'(x)$。解答：$f'(x) = 2x$",  # 多个公式
        "  有多余空格的文本  ",
    ]
    
    for text in test_texts:
        prompt = build_prompt(text, topic="代数")
        # 检查原始文本是否原样保留在 prompt 中
        text_in_prompt = text.strip() in prompt or text in prompt
        print(f"输入: {repr(text)}")
        print(f"文本原样保留: {'是' if text_in_prompt else '否'}")
        print(f"Prompt 包含题目: {'是' if 'Question' in prompt or text.strip() in prompt else '否'}")
        # 检查公式格式是否保留
        has_formula = '$' in text and '$' in prompt
        print(f"公式格式保留: {'是' if has_formula else '否'}")
        print()


if __name__ == "__main__":
    test_build_prompt()
    test_prompt_with_formulas()

