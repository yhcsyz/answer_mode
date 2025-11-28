"""LaTeX 渲染模块（使用 matplotlib）

使用 matplotlib 渲染 LaTeX 公式和文档，无需本地 pdflatex。
适用于简单公式和文本内容。
"""

from pathlib import Path
from typing import Optional, List, Tuple
import re
import tempfile

# 导入 matplotlib
try:
    import matplotlib
    matplotlib.use('Agg')  # 使用非交互式后端
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

# 尝试导入配置模块
try:
    from config.config import LATEX_PNG_DIR
    from utils.logger import default_logger
    from utils.file_utils import ensure_dir, get_unique_filename
except ImportError:
    LATEX_PNG_DIR = '../data/output'
    import logging
    logging.basicConfig(level=logging.INFO)
    default_logger = logging.getLogger(__name__)
    
    def ensure_dir(path):
        path = Path(path)
        if not path.exists():
            path.mkdir(parents=True, exist_ok=True)
    
    def get_unique_filename(path):
        path = Path(path)
        if not path.exists():
            return path
        base = path.stem
        ext = path.suffix
        i = 1
        while True:
            new_path = path.parent / f"{base}_{i}{ext}"
            if not new_path.exists():
                return new_path
            i += 1


class MatplotlibLatexRenderer:
    """使用 matplotlib 渲染 LaTeX 的渲染器"""
    
    def __init__(self):
        """初始化渲染器"""
        if not MATPLOTLIB_AVAILABLE:
            raise ImportError("matplotlib 未安装，请运行: pip install matplotlib")
        
        # 配置 matplotlib 使用最稳定的渲染方式
        # 使用 STIX 字体集，这是最稳定的 mathtext 渲染方式
        matplotlib.rcParams["mathtext.fontset"] = "stix"
        matplotlib.rcParams["font.family"] = "STIXGeneral"
        matplotlib.rcParams['font.sans-serif'] = ['Microsoft JhengHei', 'SimHei', 'Microsoft YaHei', 'Arial', 'DejaVu Sans']
        matplotlib.rcParams['axes.unicode_minus'] = False
        
        default_logger.info("matplotlib LaTeX 渲染器初始化完成（使用 STIX 字体集）")
    
    def render_from_tex_file(
        self,
        tex_file_path: Path,
        output_path: Optional[Path] = None,
        dpi: int = 300,
        figsize: Tuple[float, float] = (12, 8)
    ) -> Optional[Path]:
        """
        从 .tex 文件渲染为 PNG 图片
        
        Args:
            tex_file_path: .tex 文件路径
            output_path: 输出 PNG 路径（可选）
            dpi: 输出分辨率（默认 300）
            figsize: 图片尺寸（默认 (12, 8)）
        
        Returns:
            PNG 文件路径，如果渲染失败则返回 None
        """
        if not tex_file_path.exists():
            default_logger.error(f".tex 文件不存在: {tex_file_path}")
            return None
        
        with open(tex_file_path, 'r', encoding='utf-8') as f:
            latex_content = f.read()
        
        return self.render_latex_content(latex_content, output_path, dpi, figsize)
    
    def render_latex_content(
        self,
        latex_content: str,
        output_path: Optional[Path] = None,
        dpi: int = 300,
        figsize: Tuple[float, float] = (12, 8)
    ) -> Optional[Path]:
        """
        渲染 LaTeX 内容为 PNG 图片
        
        Args:
            latex_content: LaTeX 内容
            output_path: 输出 PNG 路径（可选）
            dpi: 输出分辨率（默认 300）
            figsize: 图片尺寸（默认 (12, 8)）
        
        Returns:
            PNG 文件路径，如果渲染失败则返回 None
        """
        # 确定输出路径
        if output_path is None:
            output_dir = Path(LATEX_PNG_DIR)
            ensure_dir(output_dir)
            output_path = get_unique_filename(output_dir / "latex_document.png")
        else:
            output_path = Path(output_path)
            ensure_dir(output_path.parent)
        
        try:
            # 提取文档内容
            body_content = self._extract_document_body(latex_content)
            
            # 处理内容，保留 $...$ 和 $$...$$ 格式
            processed_content = self._process_latex_content(body_content)
            
            # 按行分割内容
            lines = processed_content.split('\n')
            
            # 计算需要的图片高度（每行约 0.04 单位高度，加上边距）
            num_lines = len([l for l in lines if l.strip()])  # 只计算非空行
            estimated_height = max(8, num_lines * 0.5 + 2)  # 至少 8 英寸
            
            # 创建图形（动态调整高度）
            fig = plt.figure(figsize=(figsize[0], estimated_height), dpi=dpi)
            ax = fig.add_subplot(111)
            ax.axis('off')
            
            # 设置白色背景
            fig.patch.set_facecolor('white')
            ax.set_facecolor('white')
            
            # 设置坐标范围
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
            
            # 逐行渲染文本（文本与公式混排直接写在一个字符串里）
            # 使用 raw string 格式，这是最稳定的渲染方式
            line_height = 0.025  # 每行的高度（相对于图形单位）
            start_y = 0.98  # 从顶部开始
            current_y = start_y
            
            for line in lines:
                if current_y < 0.02:  # 如果超出底部，停止渲染
                    default_logger.warning("内容过长，部分内容未渲染")
                    break
                
                if not line.strip():  # 空行
                    current_y -= line_height * 0.5
                    continue
                
                try:
                    # 使用 raw string 格式，文本与公式混排
                    line_text = rf"{line}"
                    
                    # 渲染每一行（matplotlib 会自动识别 $...$ 中的公式）
                    ax.text(0.05, current_y, line_text,
                           horizontalalignment='left',
                           verticalalignment='top',
                           fontsize=12,
                           wrap=False,  # 不使用 wrap，手动换行
                           transform=ax.transAxes,
                           family='sans-serif')
                    current_y -= line_height
                except Exception as e:
                    # 如果某行渲染失败，记录错误但继续渲染下一行
                    default_logger.warning(f"渲染行失败: {line[:50]}... 错误: {e}")
                    current_y -= line_height
                    continue
            
            plt.tight_layout()
            fig.savefig(output_path, dpi=dpi, bbox_inches='tight',
                       facecolor='white', pad_inches=0.2)
            plt.close(fig)
            
            default_logger.info(f"matplotlib 渲染成功: {output_path}")
            return output_path
            
        except Exception as e:
            default_logger.error(f"matplotlib 渲染失败: {e}")
            import traceback
            traceback.print_exc()
            if 'fig' in locals():
                plt.close(fig)
            return None
    
    def render_formula(
        self,
        formula: str,
        output_path: Optional[Path] = None,
        dpi: int = 300,
        display_mode: bool = True,
        fontsize: int = 24
    ) -> Optional[Path]:
        """
        渲染单个 LaTeX 公式为 PNG 图片
        
        Args:
            formula: LaTeX 公式（不含 $ 符号）
            output_path: 输出 PNG 路径（可选）
            dpi: 输出分辨率（默认 300）
            display_mode: 是否为块级公式（默认 True）
            fontsize: 字体大小（默认 24）
        
        Returns:
            PNG 文件路径，如果渲染失败则返回 None
        """
        # 确定输出路径
        if output_path is None:
            output_dir = Path(LATEX_PNG_DIR)
            ensure_dir(output_dir)
            output_path = get_unique_filename(output_dir / "formula.png")
        else:
            output_path = Path(output_path)
            ensure_dir(output_path.parent)
        
        try:
            # 创建图形
            if display_mode:
                fig = plt.figure(figsize=(10, 2), dpi=dpi)
            else:
                fig = plt.figure(figsize=(8, 1), dpi=dpi)
            
            ax = fig.add_subplot(111)
            ax.axis('off')
            
            # 设置白色背景
            fig.patch.set_facecolor('white')
            ax.set_facecolor('white')
            
            # 使用 raw string + $...$ 格式，这是最稳定的渲染方式
            # 所有公式用 raw string 包裹，避免转义问题
            formula_text = rf"${formula}$"
            
            ax.text(0.5, 0.5, formula_text,
                   horizontalalignment='center',
                   verticalalignment='center',
                   fontsize=fontsize,
                   transform=ax.transAxes)
            
            plt.tight_layout()
            fig.savefig(output_path, dpi=dpi, bbox_inches='tight',
                       facecolor='white', pad_inches=0.1)
            plt.close(fig)
            
            default_logger.info(f"公式渲染成功: {output_path}")
            return output_path
            
        except Exception as e:
            default_logger.error(f"公式渲染失败: {e}")
            import traceback
            traceback.print_exc()
            if 'fig' in locals():
                plt.close(fig)
            return None
    
    def _extract_document_body(self, latex_content: str) -> str:
        """提取文档主体内容"""
        # 移除文档结构
        content = re.sub(r'\\documentclass.*?\{[^}]+\}', '', latex_content, flags=re.DOTALL)
        content = re.sub(r'\\usepackage.*?\{[^}]+\}', '', content)
        content = re.sub(r'\\geometry.*?\{[^}]+\}', '', content)
        content = re.sub(r'\\begin\{document\}', '', content)
        content = re.sub(r'\\end\{document\}', '', content)
        return content.strip()
    
    def _process_latex_content(self, content: str) -> str:
        """处理 LaTeX 内容，转换为 matplotlib 可显示格式
        
        使用最稳定的方式：文本与公式混排直接写在一个字符串里，使用 raw string + $...$
        保留 $...$ 和 $$...$$ 格式，让 matplotlib 的 mathtext 直接处理
        """
        # 处理章节标题
        content = re.sub(r'\\section\*?\{([^}]+)\}', r'\n\n\1\n\n', content)
        content = re.sub(r'\\subsection\*?\{([^}]+)\}', r'\n\n\1\n', content)
        
        # 处理文本格式
        content = re.sub(r'\\textbf\{([^}]+)\}', r'\1', content)
        content = re.sub(r'\\textit\{([^}]+)\}', r'\1', content)
        content = re.sub(r'\\emph\{([^}]+)\}', r'\1', content)
        
        # 处理 LaTeX 数学环境，转换为 $...$ 格式
        # \[ ... \] → $$ ... $$（块级公式）
        content = re.sub(r'\\\[(.*?)\\\]', r'$$\1$$', content, flags=re.DOTALL)
        # \( ... \) → $ ... $（行内公式）
        content = re.sub(r'\\\((.*?)\\\)', r'$\1$', content)
        
        # 处理换行
        content = content.replace('\\\\', '\n')
        content = content.replace('\\par', '\n\n')
        
        # 清理多余空白
        content = re.sub(r'\n{3,}', '\n\n', content)
        
        # 保留 $...$ 和 $$...$$ 格式，直接返回
        return content.strip()
    
    def _is_single_formula(self, content: str) -> bool:
        """
        判断是否为单个公式
        
        Args:
            content: LaTeX 内容
        
        Returns:
            是否为单个公式
        """
        # 去除空白
        content = content.strip()
        
        # 如果包含 \documentclass，不是单个公式
        if '\\documentclass' in content:
            return False
        
        # 如果包含 \section, \subsection 等，不是单个公式
        if re.search(r'\\section|\\subsection|\\paragraph', content):
            return False
        
        # 如果只包含数学公式标记，可能是单个公式
        # 检查是否主要是 $ ... $ 或 \[ ... \] 或 \( ... \)
        math_patterns = [
            r'\$[^$]+\$',  # $ ... $
            r'\\\[.*?\\\]',  # \[ ... \]
            r'\\\(.*?\\\)',  # \( ... \)
        ]
        
        # 计算数学公式内容占比
        math_content = 0
        for pattern in math_patterns:
            matches = re.findall(pattern, content)
            math_content += sum(len(m) for m in matches)
        
        # 如果数学公式内容占比超过 50%，认为是单个公式
        if len(content) > 0:
            return math_content / len(content) > 0.5
        
        return False
    
    def _extract_formula(self, content: str) -> str:
        """
        从内容中提取公式部分
        
        Args:
            content: LaTeX 内容
        
        Returns:
            提取的公式
        """
        # 尝试提取 $ ... $ 中的内容
        inline_match = re.search(r'\$([^$]+)\$', content)
        if inline_match:
            return inline_match.group(1).strip()
        
        # 尝试提取 \[ ... \] 中的内容
        display_match = re.search(r'\\\[(.*?)\\\]', content)
        if display_match:
            return display_match.group(1).strip()
        
        # 尝试提取 \( ... \) 中的内容
        paren_match = re.search(r'\\\((.*?)\\\)', content)
        if paren_match:
            return paren_match.group(1).strip()
        
        # 如果都找不到，返回原内容（去除多余的空白）
        content = re.sub(r'\s+', ' ', content)
        content = re.sub(r'\\[\\[\\]]', '', content)
        
        return content.strip()
    
    def batch_render(
        self,
        latex_items: List[str],
        output_dir: Optional[Path] = None,
        dpi: int = 300
    ) -> List[Optional[Path]]:
        """
        批量渲染 LaTeX 内容
        
        Args:
            latex_items: LaTeX 内容列表
            output_dir: 输出目录（可选）
            dpi: 输出分辨率（默认 300）
        
        Returns:
            渲染结果路径列表，失败项为 None
        """
        if output_dir is None:
            output_dir = Path(LATEX_PNG_DIR)
        ensure_dir(output_dir)
        
        results = []
        for i, item in enumerate(latex_items):
            output_path = output_dir / f"latex_item_{i}.png"
            result = self.render_latex_content(item, output_path, dpi)
            results.append(result)
        
        return results


# 创建全局渲染器实例
renderer = None


def _get_renderer():
    """获取渲染器实例，如果未初始化则尝试初始化"""
    global renderer
    if renderer is None:
        if not MATPLOTLIB_AVAILABLE:
            default_logger.error("matplotlib 未安装，请运行: pip install matplotlib")
            return None
        try:
            renderer = MatplotlibLatexRenderer()
            default_logger.info("matplotlib LaTeX 渲染器初始化完成")
        except Exception as e:
            default_logger.error(f"matplotlib 渲染器初始化失败: {e}")
            import traceback
            traceback.print_exc()
            return None
    return renderer


def render_latex_matplotlib(
    latex_content: str,
    output_path: Optional[Path] = None,
    dpi: int = 300,
    figsize: Tuple[float, float] = (12, 8)
) -> Optional[Path]:
    """
    使用 matplotlib 渲染 LaTeX 内容（便捷函数）
    
    Args:
        latex_content: LaTeX 内容
        output_path: 输出 PNG 路径（可选）
        dpi: 输出分辨率（默认 300）
        figsize: 图片尺寸（默认 (12, 8)）
    
    Returns:
        PNG 文件路径，失败返回 None
    """
    renderer_instance = _get_renderer()
    if not renderer_instance:
        return None
    
    return renderer_instance.render_latex_content(latex_content, output_path, dpi, figsize)


def render_latex_formula(
    formula: str,
    output_path: Optional[Path] = None,
    dpi: int = 300,
    display_mode: bool = True,
    fontsize: int = 24
) -> Optional[Path]:
    """
    渲染单个 LaTeX 公式为 PNG 图片（便捷函数）
    
    Args:
        formula: LaTeX 公式（不含 $ 符号）
        output_path: 输出 PNG 路径（可选）
        dpi: 输出分辨率（默认 300）
        display_mode: 是否为块级公式（默认 True）
        fontsize: 字体大小（默认 24）
    
    Returns:
        PNG 文件路径，失败返回 None
    """
    renderer_instance = _get_renderer()
    if not renderer_instance:
        return None
    
    return renderer_instance.render_formula(formula, output_path, dpi, display_mode, fontsize)


def render_tex_file_matplotlib(
    tex_file_path: Path,
    output_path: Optional[Path] = None,
    dpi: int = 300
) -> Optional[Path]:
    """
    从 .tex 文件渲染为 PNG（便捷函数）
    
    Args:
        tex_file_path: .tex 文件路径
        output_path: 输出 PNG 路径（可选）
        dpi: 输出分辨率（默认 300）
    
    Returns:
        PNG 文件路径，失败返回 None
    """
    renderer_instance = _get_renderer()
    if not renderer_instance:
        return None
    
    return renderer_instance.render_from_tex_file(tex_file_path, output_path, dpi)


def render_latex(
    latex_content: str,
    output_path: Optional[Path] = None,
    dpi: int = 300,
    figsize: Tuple[float, float] = (12, 8)
) -> Optional[Path]:
    """
    渲染 LaTeX 内容为 PNG 图片（便捷函数，兼容 latex_to_image.py）
    
    Args:
        latex_content: LaTeX 内容
        output_path: 输出 PNG 文件路径（可选）
        dpi: 输出分辨率（默认 300）
        figsize: 图片尺寸（默认 (12, 8)，已弃用，保留以兼容旧接口）
    
    Returns:
        PNG 文件路径，如果渲染失败则返回 None
    """
    renderer_instance = _get_renderer()
    if not renderer_instance:
        return None
    
    # 自动判断是公式还是文档
    if renderer_instance._is_single_formula(latex_content):
        formula = renderer_instance._extract_formula(latex_content)
        return renderer_instance.render_formula(formula, output_path, dpi)
    else:
        return renderer_instance.render_latex_content(latex_content, output_path, dpi, figsize)


def batch_render_latex(
    latex_items: List[str],
    output_dir: Optional[Path] = None,
    dpi: int = 300
) -> List[Optional[Path]]:
    """
    批量渲染 LaTeX 内容（便捷函数，兼容 latex_to_image.py）
    
    Args:
        latex_items: LaTeX 内容列表
        output_dir: 输出目录（可选）
        dpi: 输出分辨率（默认 300）
    
    Returns:
        渲染结果路径列表，失败项为 None
    """
    renderer_instance = _get_renderer()
    if not renderer_instance:
        return [None] * len(latex_items)
    
    return renderer_instance.batch_render(latex_items, output_dir, dpi)

