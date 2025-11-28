"""数学问题解答器

整合所有模块，实现端到端的数学问题解答流程。
支持文本输入和图片输入。
"""

from pathlib import Path
from typing import Optional, Dict, Any, Literal, List

from config.config import (
    ClassificationResult, ClassifiedQuestion,
    Subject, QFormat, LATEX_PNG_DIR
)
from src.text_processing import build_prompt
from src.model_inference import ModelInference, InferenceResult, get_inference
from src.image_classifier import classify_question_image
from src.latex_to_image_matplotlib import render_latex_formula, render_latex, render_latex_matplotlib
from utils.logger import default_logger

try:
    from PIL import Image
    PIL_AVAILABLE = True
except Exception:
    PIL_AVAILABLE = False


class SolverResult:
    """解答结果类"""
    
    def __init__(
        self,
        answer_text: str,
        classification: Optional[ClassificationResult] = None,
        inference_result: Optional[InferenceResult] = None,
        rendered_images: Optional[List[Path]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        初始化解答结果
        
        Args:
            answer_text: 解答文本（通常是 LaTeX 格式）
            classification: 题目分类结果（如果输入是图片）
            inference_result: 模型推理结果（包含 token 信息等）
            rendered_images: 渲染的图片路径列表（如果有）
            metadata: 其他元数据
        """
        self.answer_text = answer_text
        self.classification = classification
        self.inference_result = inference_result
        self.rendered_images = rendered_images or []
        self.metadata = metadata or {}
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "answer_text": self.answer_text,
            "classification": self.classification.model_dump() if self.classification else None,
            "inference_result": {
                "input_tokens": self.inference_result.get("input_tokens", 0) if self.inference_result else 0,
                "output_tokens": self.inference_result.get("output_tokens", 0) if self.inference_result else 0,
            } if self.inference_result else None,
            "rendered_images": [str(p) for p in self.rendered_images],
            "metadata": self.metadata
        }


class MathSolver:
    """数学问题解答器主类"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        初始化解答器
        
        Args:
            api_key: API 密钥（可选）
        """
        self.inference = ModelInference(api_key=api_key)
        default_logger.info("数学问题解答器初始化完成")
    
    async def solve_from_text(
        self,
        question_text: str,
        topic: Optional[str] = None,
        custom_prompt_template: Optional[str] = None,
        render_latex: bool = False
    ) -> SolverResult:
        """
        从文本输入解答数学问题
        
        Args:
            question_text: 题目文本
            topic: 题目主题（可选，用于构建 prompt）
            custom_prompt_template: 自定义 prompt 模板（可选）
            render_latex: 是否将 LaTeX 渲染为图片
        
        Returns:
            SolverResult 对象，包含解答结果
        """
        default_logger.info(f"开始解答文本题目（主题: {topic or '未指定'}）")
        
        # 构建 prompt
        prompt = build_prompt(
            question=question_text,
            topic=topic,
            custom_prompt_template=custom_prompt_template
        )
        
        # 调用大模型推理
        try:
            inference_result = await self.inference.inference(
                prompt=prompt,
                topic=topic or "文本题目"
            )
        except Exception as e:
            default_logger.error(f"解答失败: {e}")
            raise
        
        answer_text = inference_result["answer_text"]
        
        # 格式化文本（转换为纯文本格式，公式用 $...$ 或 $$...$$ 标记）
        from src.text_formatter import ensure_markdown_formula_format
        answer_text = ensure_markdown_formula_format(answer_text)
        
        # 可选：渲染公式为图片（使用 matplotlib）
        rendered_images = []
        if render_latex:
            rendered_images = await self._render_latex_from_answer(answer_text)
        
        # 构建结果
        result = SolverResult(
            answer_text=answer_text,
            inference_result=inference_result,
            rendered_images=rendered_images,
            metadata={
                "input_type": "text",
                "topic": topic
            }
        )
        
        default_logger.info("文本题目解答完成")
        return result
    
    async def solve_from_image(
        self,
        image_path: Path,
        use_classification: bool = True,
        render_latex: bool = False
    ) -> SolverResult:
        """
        从图片输入解答数学问题
        
        Args:
            image_path: 题目图片路径
            use_classification: 是否先进行分类（如果为 False，直接解答）
            render_latex: 是否将 LaTeX 渲染为图片
        
        Returns:
            SolverResult 对象，包含解答结果和分类信息
        """
        image_path = Path(image_path)
        default_logger.info(f"开始解答图片题目: {image_path}")
        
        classification = None
        topic = None
        
        # 可选：先进行分类
        if use_classification:
            try:
                classification = await classify_question_image(
                    image_path,
                    inference=self.inference
                )
                
                if classification and classification.questions:
                    q = classification.questions[0]
                    topic = q.semantic_hint or q.subject
                    default_logger.info(
                        f"分类结果: 领域={q.subject}, 题型={q.format}, "
                        f"主题={topic}"
                    )
            except Exception as e:
                default_logger.warning(f"分类失败，继续解答: {e}")
        
        # 转换图片为 base64
        from src.image_classifier import image_to_base64
        image_base64 = image_to_base64(image_path)
        if not image_base64:
            raise ValueError(f"无法读取图片文件: {image_path}")
        
        # 构建 medias 参数
        medias = {
            0: {
                "type": "image",
                "content": image_base64
            }
        }
        
        # 构建 prompt（使用分类信息）
        if topic:
            prompt = build_prompt(
                question="请分析图片中的数学题目并解答。",
                topic=topic
            )
        else:
            prompt = build_prompt(
                question="请分析图片中的数学题目并解答。",
                topic="未知主题"
            )
        
        # 调用大模型推理
        try:
            inference_result = await self.inference.inference(
                prompt=prompt,
                medias=medias,
                topic=topic or "图片题目"
            )
        except Exception as e:
            default_logger.error(f"解答失败: {e}")
            raise
        
        answer_text = inference_result["answer_text"]
        
        # 格式化文本（转换为纯文本格式，公式用 $...$ 或 $$...$$ 标记）
        from src.text_formatter import ensure_markdown_formula_format
        answer_text = ensure_markdown_formula_format(answer_text)
        
        # 可选：渲染公式为图片（使用 matplotlib）
        rendered_images: List[Path] = []
        if render_latex:
            # 对于图片题，优先生成「题目图片 + 解答文字」合成图
            combined = self._render_image_with_answer(image_path, answer_text)
            if combined:
                rendered_images.append(combined)
            else:
                # 回退：仅渲染解答文本
                rendered_images = await self._render_latex_from_answer(answer_text)
        
        # 构建结果
        result = SolverResult(
            answer_text=answer_text,
            classification=classification,
            inference_result=inference_result,
            rendered_images=rendered_images,
            metadata={
                "input_type": "image",
                "image_path": str(image_path),
                "use_classification": use_classification
            }
        )
        
        default_logger.info("图片题目解答完成")
        return result
    
    async def _render_latex_from_answer(
        self,
        answer_text: str
    ) -> List[Path]:
        """
        从解答文本中提取并渲染公式为图片（使用 matplotlib）
        
        Args:
            answer_text: 解答文本（纯文本格式，包含 $公式$ 或 $$公式$$）
        
        Returns:
            渲染的图片路径列表
        """
        rendered_images = []
        
        # 提取 Markdown 格式的公式（$...$ 和 $$...$$）
        import re
        
        # 提取行内公式 $ ... $（排除 $$）
        inline_pattern = r'(?<!\$)\$([^$\n]+)\$(?!\$)'
        inline_formulas = re.findall(inline_pattern, answer_text)
        
        # 提取块级公式 $$ ... $$
        display_pattern = r'\$\$([^$]+)\$\$'
        display_formulas = re.findall(display_pattern, answer_text, re.DOTALL)
        
        # 使用 matplotlib 渲染所有公式
        for i, formula in enumerate(inline_formulas + display_formulas):
            try:
                is_display = formula in display_formulas
                image_path = render_latex_formula(
                    formula=formula.strip(),
                    dpi=300,
                    display_mode=is_display
                )
                if image_path:
                    rendered_images.append(image_path)
                    default_logger.debug(f"公式 {i+1} 渲染成功: {image_path}")
            except Exception as e:
                default_logger.warning(f"公式 {i+1} 渲染失败: {e}")
        
        return rendered_images

    def _render_image_with_answer(
        self,
        image_path: Path,
        answer_text: str
    ) -> Optional[Path]:
        """
        将题目原始图片与解答文字一起渲染到同一张图片中。

        流程：
        1. 先用 LaTeX 渲染解答文本为 PNG
        2. 再将题目图片与解答图片在垂直方向拼接
        """
        if not PIL_AVAILABLE:
            default_logger.warning("Pillow 未安装，无法生成图片+解答合成图")
            return None

        try:
            image_path = Path(image_path)
            if not image_path.exists():
                default_logger.error(f"题目图片不存在，无法合成: {image_path}")
                return None

            # 1. 渲染解答文本为 PNG（使用 matplotlib）
            output_dir = Path(LATEX_PNG_DIR)
            output_dir.mkdir(parents=True, exist_ok=True)

            solution_path = output_dir / f"{image_path.stem}_solution.png"
            # 使用 matplotlib 渲染纯文本（包含 $公式$ 格式）
            solution_img_path = render_latex_matplotlib(answer_text, solution_path)
            if not solution_img_path or not solution_img_path.exists():
                default_logger.error("解答文本渲染失败，无法生成合成图")
                return None

            # 2. 打开原始题目图片和解答图片
            q_img = Image.open(image_path).convert("RGBA")
            a_img = Image.open(solution_img_path).convert("RGBA")

            # 对齐宽度，按较大宽度缩放另一张
            max_width = max(q_img.width, a_img.width)

            def _resize_to_width(img: Image.Image, width: int) -> Image.Image:
                if img.width == width:
                    return img
                ratio = width / img.width
                new_size = (width, int(img.height * ratio))
                return img.resize(new_size, Image.LANCZOS)

            q_img = _resize_to_width(q_img, max_width)
            a_img = _resize_to_width(a_img, max_width)

            # 3. 垂直拼接，两者之间预留少量间距
            padding = 20
            total_height = q_img.height + padding + a_img.height
            combined = Image.new("RGBA", (max_width, total_height), (255, 255, 255, 255))

            combined.paste(q_img, (0, 0))
            combined.paste(a_img, (0, q_img.height + padding))

            combined_path = output_dir / f"{image_path.stem}_combined.png"
            combined.convert("RGB").save(combined_path, format="PNG")

            default_logger.info(f"题目图片+解答合成图生成成功: {combined_path}")
            return combined_path

        except Exception as e:
            default_logger.error(f"生成图片+解答合成图失败: {e}")
            import traceback
            traceback.print_exc()
            return None


# 全局解答器实例（单例模式）
_solver_instance: Optional[MathSolver] = None


def get_solver(api_key: Optional[str] = None) -> MathSolver:
    """
    获取全局解答器实例（单例模式）
    
    Args:
        api_key: API 密钥（可选，仅在首次创建时使用）
    
    Returns:
        MathSolver 实例
    """
    global _solver_instance
    if _solver_instance is None:
        _solver_instance = MathSolver(api_key=api_key)
    return _solver_instance

