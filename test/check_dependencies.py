import matplotlib.pyplot as plt
import matplotlib as mpl

# 设置全局字体为微软雅黑
mpl.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 设置数学公式字体为 STIX（最稳定，避免字体缺失问题）
plt.rcParams['mathtext.fontset'] = 'stix'
plt.rcParams['font.family'] = 'STIXGeneral'


text_for_matplotlib = r"""
Problem:  
Given the function $f(x) = x^3 - 3x^2 + 2x$, find its maximum and minimum values on the interval $[0, 3]$.

Solution:

Analysis:  
We need to find the maximum and minimum values of the function $f(x)$ on the closed interval $[0, 3]$. Since $f(x)$ is a polynomial function, it is continuous and differentiable. Therefore, the maximum and minimum values must occur at the endpoints or critical points. We need to first find the derivative to locate the critical points, then compare the function values.

Solution Steps:

1. Step 1: Find the derivative  
   Differentiating the function $f(x)$, we get:  
   $$
   f'(x) = 3x^2 - 6x + 2
   $$

2. Step 2: Find the critical points  
   Setting $f'(x) = 0$, we have:  
   $$
   3x^2 - 6x + 2 = 0
   $$  
   Solving this equation:  
   $$
   x = \frac{6 \pm \sqrt{(-6)^2 - 4 \cdot 3 \cdot 2}}{2 \cdot 3} = \frac{6 \pm \sqrt{36 - 24}}{6} = \frac{6 \pm \sqrt{12}}{6} = \frac{6 \pm 2\sqrt{3}}{6} = \frac{3 \pm \sqrt{3}}{3}
   $$  
   So the critical points are:  
   $$
   x = \frac{3 - \sqrt{3}}{3} \quad \text{and} \quad x = \frac{3 + \sqrt{3}}{3}
   $$

3. Step 3: Check if the critical points are within the interval $[0, 3]$  
   Since $\sqrt{3} \approx 1.732$,  
   $$
   \frac{3 - \sqrt{3}}{3} \approx \frac{3 - 1.732}{3} = \frac{1.268}{3} \approx 0.423 \in [0,3]
   $$  
   $$
   \frac{3 + \sqrt{3}}{3} \approx \frac{3 + 1.732}{3} = \frac{4.732}{3} \approx 1.577 \in [0,3]
   $$  
   Both critical points are within the interval.

4. Step 4: Calculate the function values at the endpoints and critical points  
   Calculate $f(0)$, $f(3)$, $f\left(\frac{3 - \sqrt{3}}{3}\right)$, and $f\left(\frac{3 + \sqrt{3}}{3}\right)$:

   - $f(0) = 0^3 - 3 \cdot 0^2 + 2 \cdot 0 = 0$  
   - $f(3) = 3^3 - 3 \cdot 3^2 + 2 \cdot 3 = 27 - 27 + 6 = 6$  
   - Calculate $f\left(\frac{3 - \sqrt{3}}{3}\right)$:  
     Let $x_1 = \frac{3 - \sqrt{3}}{3}$,  
     Substituting into $f(x)$:  
     $$
     f(x_1) = x_1^3 - 3x_1^2 + 2x_1
     $$  
     To simplify the calculation, we use numerical approximation:  
     $x_1 \approx 0.4226$,  
     $f(x_1) \approx (0.4226)^3 - 3(0.4226)^2 + 2(0.4226) \approx 0.0757 - 0.5345 + 0.8452 \approx 0.3864$

   - Calculate $f\left(\frac{3 + \sqrt{3}}{3}\right)$:  
     $x_2 \approx 1.5774$,  
     $f(x_2) \approx (1.5774)^3 - 3(1.5774)^2 + 2(1.5774) \approx 3.951 - 7.465 + 3.155 \approx -0.359$

5. Step 5: Compare all function values  
   We have:  
   - $f(0) = 0$  
   - $f(3) = 6$  
   - $f(x_1) \approx 0.386$  
   - $f(x_2) \approx -0.359$

   So the maximum value is $f(3) = 6$, and the minimum value is $f(x_2) \approx -0.359$

Final Answer:

The maximum value of the function $f(x)$ on the interval $[0, 3]$ is $6$, and the minimum value is approximately $-0.359$.

$$
\boxed{\text{Maximum: }6,\quad \text{Minimum: }-0.359}
$$
"""


# 计算需要的图片高度
lines = text_for_matplotlib.split('\n')
num_lines = len([l for l in lines if l.strip()])
estimated_height = max(10, num_lines * 0.4 + 2)

fig = plt.figure(figsize=(8, estimated_height))
ax = fig.add_subplot(111)
ax.axis('off')  # 关闭坐标轴，仅显示文本

# 设置白色背景
fig.patch.set_facecolor('white')
ax.set_facecolor('white')

# 设置坐标范围
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)

# 逐行渲染文本（不使用 wrap，避免破坏数学公式）
line_height = 0.025  # 每行的高度（相对于图形单位）
start_y = 0.98  # 从顶部开始
current_y = start_y

for line in lines:
    if current_y < 0.02:  # 如果超出底部，停止渲染
        break
    
    if not line.strip():  # 空行
        current_y -= line_height * 0.5
        continue
    
    try:
        # 使用 raw string 格式，文本与公式混排
        line_text = rf"{line}"
        
        # 渲染每一行（matplotlib 会自动识别 $...$ 中的公式）
        ax.text(0.02, current_y, line_text,
               horizontalalignment='left',
               verticalalignment='top',
               fontsize=12,
               wrap=False,  # 不使用 wrap，避免破坏公式
               transform=ax.transAxes,
               family='STIXGeneral')
        current_y -= line_height
    except Exception as e:
        # 如果某行渲染失败，记录错误但继续渲染下一行
        print(f"渲染行失败: {line[:50]}... 错误: {e}")
        current_y -= line_height
        continue

plt.tight_layout()
plt.show()
