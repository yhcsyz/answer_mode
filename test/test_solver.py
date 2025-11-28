"""核心解答器测试（输出纯文本格式，公式用 $...$ 或 $$...$$ 标记，后续用 matplotlib 渲染）"""
import sys
import os
import asyncio
from pathlib import Path

# 获取当前文件目录
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

from app.solver import MathSolver, SolverResult, get_solver


async def test_solve_from_text(combined_answers: list[tuple[str, str]] | None = None):
    """测试文本输入解答（覆盖多种题型，并汇总输出）"""
    print("=" * 60)
    print("测试文本输入解答（多题型）")
    print("=" * 60)
    
    solver = MathSolver()
    if combined_answers is None:
        combined_answers = []
    
    text_cases = [
        {
            "title": "代数 - 一元二次方程",
            "topic": "algebra",
            "question": "求解方程：x^2 + 5x + 6 = 0。给出完整的解题步骤。",
        },
        {
            "title": "几何 - 圆几何",
            "topic": "geometry",
            "question": (
                "在平面上有一圆，圆心 O，半径 5。\n"
                "弦 AB 长度为 6，求弦 AB 到圆心 O 的距离，并说明推导过程。"
            ),
        },
        {
            "title": "三角 - 正弦定理",
            "topic": "trigonometry",
            "question": (
                "已知三角形 ABC 中，a=7, b=10, 角A=45°，"
                "使用正弦定理解出角B，并给出角C 以及三角形面积。"
            ),
        },
        {
            "title": "微积分 - 定积分",
            "topic": "calculus",
            "question": "计算定积分：∫_0^{π/2} sin(x) * cos(x) dx，并化简结果。",
        },
        {
            "title": "概率 - 条件概率",
            "topic": "probability",
            "question": (
                "袋中有 3 个红球和 2 个蓝球，不放回抽取两次。\n"
                "求第一次抽到红球且第二次抽到蓝球的概率。"
            ),
        },
        {
            "title": "统计 - 均值方差",
            "topic": "statistics",
            "question": (
                "给定数据集 {4, 6, 8, 10, 12}，计算其算术平均数与方差，"
                "并说明计算步骤。"
            ),
        },
    ]
    
    for idx, case in enumerate(text_cases, 1):
        print(f"\n--- 案例 {idx}: {case['title']} ---")
        try:
            result = await solver.solve_from_text(
                question_text=case["question"],
                topic=case["topic"],
                render_latex=False
            )
            
            print(f"[成功] 解答完成，输出长度 {len(result.answer_text)} 字符")
            print("解答预览（前300字符）:")
            print(result.answer_text[:300])

            # 保存为文本文件到 output 目录
            output_dir = Path(parent_dir) / "data" / "output"
            output_dir.mkdir(parents=True, exist_ok=True)
            
            from src.text_formatter import save_as_text
            # 使用更清晰的文件名：包含题目类型和序号
            safe_title = case['title'].replace(' ', '_').replace(':', '_')
            txt_path = output_dir / f"text_answer_{idx}_{safe_title}.txt"
            if save_as_text(result.answer_text, txt_path):
                print(f"[成功] 已保存该题解答: {txt_path}")
            else:
                print("[警告] 该题解答保存失败")
            
            # 可选：使用 matplotlib 渲染为图片（如果需要）
            # 注意：render_latex 参数在 solve_from_text 中已处理

            if combined_answers is not None:
                combined_answers.append((f"文本题 - {case['title']}", result.answer_text))
            
            if result.inference_result:
                print(
                    f"Token 使用 - 输入: {result.inference_result.get('input_tokens', 0)}, "
                    f"输出: {result.inference_result.get('output_tokens', 0)}"
                )
            
        except Exception as e:
            print(f"[错误] 解答失败: {e}")
            import traceback
            traceback.print_exc()

    # 统一混合输出为一个文本文件
    if combined_answers:
        print("\n" + "=" * 60)
        print("开始生成【所有解答的混合输出】")
        print("=" * 60)

        parts: list[str] = ["综合解答汇总\n\n"]
        for idx, (title, answer) in enumerate(combined_answers, 1):
            parts.append(f"第 {idx} 题：{title}\n\n")
            parts.append(answer)
            parts.append("\n\n" + "-" * 40 + "\n\n")

        combined_text = "".join(parts)

        # 输出路径：data/output/all_text_answers.txt
        output_dir = Path(parent_dir) / "data" / "output"
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / "all_text_answers.txt"

        from src.text_formatter import save_as_text
        if save_as_text(combined_text, output_path):
            print(f"\n[成功] 已生成所有解答的混合文件: {output_path}")
        else:
            print("\n[警告] 混合文件生成失败。")


async def test_solve_from_image(combined_answers: list[tuple[str, str]] | None = None):
    """测试图片输入解答"""
    print("\n" + "=" * 60)
    print("测试图片输入解答")
    print("=" * 60)
    
    solver = MathSolver()
    if combined_answers is None:
        combined_answers = []
    
    # 检查是否有测试图片
    test_image = Path("data/input/test_image.png")
    if not test_image.exists():
        print(f"[跳过] 测试图片不存在: {test_image}")
        print("请将测试图片放到 data/input/ 目录")
        return
    
    try:
        result = await solver.solve_from_image(
            image_path=test_image,
            use_classification=True,
            render_latex=False
        )
        
        print(f"\n[成功] 解答完成！")
        print(f"解答文本长度: {len(result.answer_text)} 字符")
        
        if result.classification:
            print(f"\n分类信息:")
            print(f"  题目数量: {result.classification.question_count}")
            print(f"  语言: {result.classification.language}")
            if result.classification.questions:
                q = result.classification.questions[0]
                print(f"  数学领域: {q.subject}")
                print(f"  题型: {q.format}")
                title = f"图片题 - {q.subject} - {q.format}"
            else:
                title = "图片题 - 未分类"
        else:
            title = "图片题"
        
        print(f"\n解答预览（前500字符）:")
        print(result.answer_text[:500])
        
        # 保存为文本文件
        output_dir = Path(parent_dir) / "data" / "output"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        from src.text_formatter import save_as_text
        txt_path = output_dir / "image_answer.txt"
        if save_as_text(result.answer_text, txt_path):
            print(f"\n[成功] 已保存图片题解答: {txt_path}")
        else:
            print("\n[警告] 图片题解答保存失败")
        
        if result.inference_result:
            print(f"\nToken 使用:")
            print(f"  输入: {result.inference_result.get('input_tokens', 0)}")
            print(f"  输出: {result.inference_result.get('output_tokens', 0)}")
        
        print(f"\n元数据: {result.metadata}")
        
        # 添加到合并列表
        if combined_answers is not None:
            combined_answers.append((title, result.answer_text))
        
    except Exception as e:
        print(f"[错误] 解答失败: {e}")
        import traceback
        traceback.print_exc()


async def test_solve_with_latex_rendering():
    """测试带 LaTeX 渲染的解答"""
    print("\n" + "=" * 60)
    print("测试带 LaTeX 渲染的解答")
    print("=" * 60)
    
    solver = MathSolver()
    
    question = "计算：$\\int_0^1 x^2 dx$"
    
    try:
        result = await solver.solve_from_text(
            question_text=question,
            topic="calculus",
            render_latex=True
        )
        
        print(f"[成功] 解答完成！")
        print(f"解答文本长度: {len(result.answer_text)} 字符")
        print(f"渲染的图片数量: {len(result.rendered_images)}")
        
        # 保存为文本文件
        output_dir = Path(parent_dir) / "data" / "output"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        from src.text_formatter import save_as_text
        txt_path = output_dir / "latex_rendering_answer.txt"
        if save_as_text(result.answer_text, txt_path):
            print(f"[成功] 已保存 LaTeX 渲染题解答: {txt_path}")
        else:
            print("[警告] LaTeX 渲染题解答保存失败")
        
        if result.rendered_images:
            print(f"\n渲染的图片:")
            for i, img_path in enumerate(result.rendered_images, 1):
                print(f"  {i}. {img_path}")
        
    except Exception as e:
        print(f"[错误] 解答失败: {e}")
        import traceback
        traceback.print_exc()


async def test_get_solver():
    """测试单例模式"""
    print("\n" + "=" * 60)
    print("测试单例模式")
    print("=" * 60)
    
    solver1 = get_solver()
    solver2 = get_solver()
    
    if solver1 is solver2:
        print("[成功] 单例模式工作正常")
    else:
        print("[失败] 单例模式未正常工作")


async def main():
    """运行所有测试"""
    print("核心解答器测试")
    print("=" * 60)
    print()
    
    combined_answers: list[tuple[str, str]] = []
    
    # 基础功能测试
    await test_solve_from_text(combined_answers)
    
    # 图片解答测试（需要测试图片）
    await test_solve_from_image(combined_answers)
    
    # LaTeX 渲染测试
    await test_solve_with_latex_rendering()
    
    # 单例模式测试
    await test_get_solver()

    # 统一混合输出
    if combined_answers:
        print("\n" + "=" * 60)
        print("开始生成【文本与图片解答混合输出】")
        print("=" * 60)

        parts: list[str] = ["综合解答汇总\n\n"]
        for idx, (title, answer) in enumerate(combined_answers, 1):
            parts.append(f"第 {idx} 题：{title}\n\n")
            parts.append(answer)
            parts.append("\n\n" + "-" * 40 + "\n\n")

        combined_text = "".join(parts)

        output_dir = Path(parent_dir) / "data" / "output"
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / "all_solutions.txt"

        from src.text_formatter import save_as_text
        if save_as_text(combined_text, output_path):
            print(f"\n[成功] 已生成混合文件: {output_path}")
        else:
            print("\n[警告] 混合文件生成失败。")
    
    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)
    print("\n注意：完整测试需要：")
    print("1. 有效的 API Key")
    print("2. 测试图片（可选，放到 data/input/test_image.png）")
    print("3. matplotlib（用于 LaTeX 渲染）")


if __name__ == "__main__":
    asyncio.run(main())

