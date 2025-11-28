"""高级 LaTeX 渲染测试（使用 matplotlib）

测试纯文本格式（$公式$ / $$公式$$）的高级渲染功能
"""

import os
import sys
import unittest
from pathlib import Path

# 添加项目根目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

# 设置输出目录为data/output
OUTPUT_DIR = Path(parent_dir) / "data" / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

from src.latex_to_image_matplotlib import (
    render_latex_formula,
    render_latex_matplotlib,
    MatplotlibLatexRenderer
)
from src.text_formatter import ensure_markdown_formula_format, save_as_text


class TestAdvancedLatexRendering(unittest.TestCase):
    """高级 LaTeX 渲染测试类（matplotlib）"""
    
    def setUp(self):
        """测试前准备"""
        # 检查依赖
        try:
            import matplotlib
        except ImportError:
            self.skipTest("matplotlib 未安装")
        
        self.temp_dir = OUTPUT_DIR
        try:
            self.renderer = MatplotlibLatexRenderer()
        except Exception as e:
            self.skipTest(f"matplotlib 渲染器初始化失败: {e}")
    
    def tearDown(self):
        """测试后清理"""
        # 不需要删除输出目录，保留测试结果以便查看
        pass
    
    def test_render_single_formula(self):
        """测试渲染单个公式（$公式$ 格式）"""
        formula = "x^2 + y^2 = r^2"
        output_path = self.temp_dir / "test_formula.png"
        
        result = render_latex_formula(formula, output_path, dpi=300)
        
        self.assertIsNotNone(result, "渲染结果不应为 None")
        self.assertTrue(result.exists(), f"输出文件应存在: {result}")
        self.assertGreater(result.stat().st_size, 0, "输出文件大小应大于 0")
    
    def test_render_display_formula(self):
        """测试渲染块级公式（$$公式$$ 格式）"""
        formula = "\\sum_{i=1}^{n} i = \\frac{n(n+1)}{2}"
        output_path = self.temp_dir / "test_display_formula.png"
        
        result = render_latex_formula(formula, output_path, display_mode=True, dpi=300)
        
        self.assertIsNotNone(result)
        self.assertTrue(result.exists())
        self.assertGreater(result.stat().st_size, 0)
    
    def test_render_text_with_formulas(self):
        """测试渲染包含公式的纯文本"""
        text_content = """题目：求解方程

解答：
根据题意，我们有 $2x + 5 = 15$。

移项得：$2x = 10$

因此：$$x = 5$$

最终答案为：$x = 5$"""
        
        # 确保公式格式正确
        formatted_text = ensure_markdown_formula_format(text_content)
        
        # 保存为文本文件
        txt_path = self.temp_dir / "test_text_with_formulas.txt"
        self.assertTrue(save_as_text(formatted_text, txt_path), "应能保存文本文件")
        
        # 渲染为图片
        output_path = self.temp_dir / "test_text_with_formulas.png"
        result = render_latex_matplotlib(formatted_text, output_path, dpi=300)
        
        self.assertIsNotNone(result)
        self.assertTrue(result.exists())
        self.assertGreater(result.stat().st_size, 0)
    
    def test_render_mixed_content(self):
        """测试渲染混合内容（文字+公式）"""
        mixed_content = """数学问题解答

问题 1：解方程

解方程：$2x + 5 = 15$

解答：
解：$2x = 10 \\implies x = 5$

问题 2：计算积分

计算积分：$\\int_0^1 x^2 \\, dx$

解答：
$$\\int_0^1 x^2 \\, dx = \\left[ \\frac{x^3}{3} \\right]_0^1 = \\frac{1}{3}$$"""
        
        formatted_text = ensure_markdown_formula_format(mixed_content)
        output_path = self.temp_dir / "test_mixed_content.png"
        
        result = render_latex_matplotlib(formatted_text, output_path, dpi=300)
        
        self.assertIsNotNone(result)
        self.assertTrue(result.exists())
        self.assertGreater(result.stat().st_size, 0)
    
    def test_batch_render(self):
        """测试批量渲染公式"""
        formulas = [
            ("x^2 + 2x + 1 = 0", False),
            ("\\int_{-\\infty}^{\\infty} e^{-x^2} dx = \\sqrt{\\pi}", True),
            ("\\frac{d}{dx} \\sin(x) = \\cos(x)", False),
        ]
        
        results = []
        for idx, (formula, display) in enumerate(formulas):
            output_path = self.temp_dir / f"batch_formula_{idx+1}.png"
            result = render_latex_formula(formula, output_path, dpi=300, display_mode=display)
            results.append(result)
        
        self.assertEqual(len(results), len(formulas), "批量渲染结果数量应匹配")
        for i, result in enumerate(results):
            self.assertIsNotNone(result, f"第 {i+1} 个结果不应为 None")
            if result:
                self.assertTrue(result.exists(), f"第 {i+1} 个输出文件应存在")
    
    def test_equation_with_text(self):
        """测试包含文字的公式"""
        content = """求导问题

问题：
已知 $f(x) = x^2$，求 $f'(x)$。

解答：
根据求导公式，$f'(x) = 2x$。

验证：
当 $x = 3$ 时，$f(3) = 9$，$f'(3) = 6$。"""
        
        formatted_text = ensure_markdown_formula_format(content)
        output_path = self.temp_dir / "test_equation_with_text.png"
        
        result = render_latex_matplotlib(formatted_text, output_path, dpi=300)
        
        self.assertIsNotNone(result)
        self.assertTrue(result.exists())
        self.assertGreater(result.stat().st_size, 0)
    
    def test_complex_formula(self):
        """测试复杂公式渲染"""
        complex_content = """复杂公式示例

拉普拉斯算子：
$$\\nabla^2 f = \\frac{\\partial^2 f}{\\partial x^2} + \\frac{\\partial^2 f}{\\partial y^2} + \\frac{\\partial^2 f}{\\partial z^2}$$

斯托克斯定理：
$$\\oint_{C} \\vec{F} \\cdot d\\vec{r} = \\iint_{S} (\\nabla \\times \\vec{F}) \\cdot d\\vec{S}$$"""
        
        formatted_text = ensure_markdown_formula_format(complex_content)
        output_path = self.temp_dir / "test_complex_formula.png"
        
        result = render_latex_matplotlib(formatted_text, output_path, dpi=300)
        
        self.assertIsNotNone(result)
        self.assertTrue(result.exists())
        self.assertGreater(result.stat().st_size, 0)
    
    def test_renderer_class(self):
        """测试 MatplotlibLatexRenderer 类"""
        renderer = MatplotlibLatexRenderer()
        formula = "x = \\frac{-b \\pm \\sqrt{b^2 - 4ac}}{2a}"
        output_path = self.temp_dir / "test_renderer_class.png"
        
        result = renderer.render_formula(formula, output_path, dpi=300, display_mode=True)
        
        self.assertIsNotNone(result)
        self.assertTrue(result.exists())
        self.assertGreater(result.stat().st_size, 0)
    
    def test_formula_format_conversion(self):
        """测试公式格式转换"""
        # 测试 LaTeX 格式转换为 Markdown 格式
        latex_text = """题目：求解方程

解答：
根据题意，我们有 \\(2x + 5 = 15\\)。

移项得：\\(2x = 10\\)

因此：\\[x = 5\\]"""
        
        formatted_text = ensure_markdown_formula_format(latex_text)
        
        # 检查是否包含 $ 或 $$ 标记
        self.assertIn('$', formatted_text, "应包含 $ 标记")
        
        # 保存并渲染
        txt_path = self.temp_dir / "test_format_conversion.txt"
        self.assertTrue(save_as_text(formatted_text, txt_path))
        
        png_path = self.temp_dir / "test_format_conversion.png"
        result = render_latex_matplotlib(formatted_text, png_path, dpi=300)
        
        self.assertIsNotNone(result)
        self.assertTrue(result.exists())
    
    def test_chinese_support(self):
        """测试中文支持"""
        chinese_content = """中文测试

题目：
求解方程：$x^2 + 5x + 6 = 0$

解答：
使用因式分解法：
$$x^2 + 5x + 6 = (x + 2)(x + 3) = 0$$

因此，$x = -2$ 或 $x = -3$。

最终答案：
$x = -2$ 或 $x = -3$"""
        
        formatted_text = ensure_markdown_formula_format(chinese_content)
        output_path = self.temp_dir / "test_chinese.png"
        
        result = render_latex_matplotlib(formatted_text, output_path, dpi=300)
        
        self.assertIsNotNone(result)
        self.assertTrue(result.exists())
        self.assertGreater(result.stat().st_size, 0)
    
    def test_multiple_questions(self):
        """测试多题目渲染"""
        multi_question_content = """综合解答汇总

第 1 题：代数方程

求解：$x^2 - 5x + 6 = 0$

解答：
$$x^2 - 5x + 6 = (x-2)(x-3) = 0$$
因此 $x = 2$ 或 $x = 3$。

---

第 2 题：积分计算

计算：$$\\int_0^1 x^2 dx$$

解答：
$$\\int_0^1 x^2 dx = \\frac{1}{3}$$

---

第 3 题：求和

计算：$$\\sum_{i=1}^{10} i$$

解答：
$$\\sum_{i=1}^{10} i = \\frac{10 \\times 11}{2} = 55$$"""
        
        formatted_text = ensure_markdown_formula_format(multi_question_content)
        
        # 保存为文本
        txt_path = self.temp_dir / "test_multiple_questions.txt"
        self.assertTrue(save_as_text(formatted_text, txt_path))
        
        # 渲染为图片
        output_path = self.temp_dir / "test_multiple_questions.png"
        result = render_latex_matplotlib(formatted_text, output_path, dpi=300)
        
        self.assertIsNotNone(result)
        self.assertTrue(result.exists())
        self.assertGreater(result.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
