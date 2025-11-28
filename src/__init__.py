"""核心功能模块"""

# 只导入latex相关功能，避免依赖其他模块
from .latex_to_image_matplotlib import (
    render_latex, render_latex_formula
)