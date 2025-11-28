# 渲染到保存流程分析

## 完整流程

```
1. 显示结果 (showResult)
   ↓
2. 设置 innerHTML (processedHtml)
   ↓
3. 显示结果区域 (resultSection.classList.add('show'))
   ↓
4. 延迟 100ms 后调用 renderMathJax
   ↓
5. MathJax 开始渲染公式
   ↓
6. MathJax 渲染完成 (Promise resolve)
   ↓
7. 延迟 500ms 后调用 autoSaveResultAsImage
   ↓
8. 等待 MathJax 完全渲染
   ↓
9. html2canvas 截图
   ↓
10. 转换为 blob
   ↓
11. 发送到后端
   ↓
12. 后端保存
```

## 可能导致重影的原因

### 1. MathJax 渲染机制问题

**问题描述：**
- MathJax 渲染时会保留原始文本（`$...$`），同时创建渲染后的 SVG/HTML 元素
- 如果截图时两者都可见，就会出现重影

**可能的情况：**
```html
<!-- 原始状态 -->
<p>$x^2 + y^2 = r^2$</p>

<!-- MathJax 渲染后 -->
<p>
  $x^2 + y^2 = r^2$  <!-- 原始文本（可能隐藏） -->
  <span class="MathJax">...</span>  <!-- 渲染后的公式 -->
</p>
```

**解决方案：**
- 在截图前隐藏原始文本
- 或者确保 MathJax 已完全替换原始文本

### 2. 异步渲染竞态条件

**问题描述：**
- `renderMathJax()` 是异步的，但可能还没完全完成就开始截图
- MathJax 的 `typesetPromise` 可能只表示开始渲染，而不是完成

**可能的情况：**
```
时间线：
T0: renderMathJax() 调用
T1: typesetPromise resolve（但渲染可能还在进行）
T2: autoSaveResultAsImage() 开始
T3: html2canvas 截图（此时公式可能还在渲染中）
T4: MathJax 真正完成渲染（但已经截图了）
```

**解决方案：**
- 增加更长的等待时间
- 检查 MathJax 的渲染状态
- 使用 MutationObserver 监听 DOM 变化

### 3. html2canvas 截图时机问题

**问题描述：**
- html2canvas 在克隆 DOM 时，可能捕获到渲染过程中的中间状态
- MathJax 可能在截图时正在更新 DOM

**可能的情况：**
- html2canvas 克隆 DOM → MathJax 正在更新 → 截图包含部分更新的内容
- 原始文本和渲染后的公式同时存在

**解决方案：**
- 在 `onclone` 回调中清理重复元素
- 确保截图前 DOM 已稳定

### 4. MathJax 元素重复创建

**问题描述：**
- 如果多次调用 `typesetPromise`，可能创建多个渲染元素
- 或者 MathJax 在更新时没有正确清理旧元素

**可能的情况：**
```html
<!-- 第一次渲染 -->
<span class="MathJax">公式1</span>

<!-- 第二次渲染（没有清理） -->
<span class="MathJax">公式1</span>
<span class="MathJax">公式2</span>  <!-- 重复 -->
```

**解决方案：**
- 确保只渲染一次
- 在重新渲染前清理旧元素

### 5. CSS 样式问题

**问题描述：**
- MathJax 的 CSS 可能设置了 `visibility: hidden` 隐藏原始文本
- 但 html2canvas 可能仍然捕获到这些元素

**可能的情况：**
```css
.MathJax_Preview {
  visibility: hidden;  /* 在浏览器中隐藏，但截图时可能可见 */
}
```

**解决方案：**
- 在截图前明确隐藏原始文本
- 使用 `display: none` 而不是 `visibility: hidden`

### 6. 延迟时间不足

**问题描述：**
- 500ms 的延迟可能不足以让所有公式完全渲染
- 复杂的公式需要更长的渲染时间

**可能的情况：**
- 简单公式：100ms 完成
- 复杂公式：500ms+ 完成
- 如果延迟太短，复杂公式可能还没完成

**解决方案：**
- 动态检测渲染完成状态
- 根据公式复杂度调整等待时间

### 7. 浏览器渲染优化

**问题描述：**
- 浏览器可能延迟渲染某些元素
- 截图时可能捕获到未完全渲染的内容

**可能的情况：**
- 浏览器优化：延迟渲染不可见区域
- 截图时这些区域可能处于中间状态

**解决方案：**
- 强制浏览器完成渲染（`requestAnimationFrame`）
- 滚动到结果区域确保可见

## 推荐的解决方案

### 方案 1：更完善的等待机制

```javascript
async function waitForMathJaxComplete(element) {
    // 1. 等待 MathJax 启动完成
    if (window.MathJax?.startup?.promise) {
        await window.MathJax.startup.promise;
    }
    
    // 2. 等待所有渲染任务完成
    let allComplete = false;
    let attempts = 0;
    const maxAttempts = 50; // 5秒
    
    while (!allComplete && attempts < maxAttempts) {
        await new Promise(resolve => requestAnimationFrame(resolve));
        
        // 检查是否有未完成的渲染
        const mathItems = window.MathJax?.startup?.document?.math || [];
        allComplete = mathItems.every(item => {
            const state = item.state();
            return state !== window.MathJax.startup.STATE.PENDING &&
                   state !== window.MathJax.startup.STATE.PROCESSING;
        });
        
        attempts++;
    }
    
    // 3. 额外等待确保稳定
    await new Promise(resolve => setTimeout(resolve, 300));
}
```

### 方案 2：清理重复元素

```javascript
function cleanDuplicateMathElements(element) {
    // 隐藏原始文本
    const textNodes = element.querySelectorAll('*');
    textNodes.forEach(node => {
        if (node.textContent && node.textContent.match(/^\$.*\$$/)) {
            // 如果节点只包含公式标记，且已有 MathJax 元素，则隐藏
            const hasMathJax = node.querySelector('.MathJax');
            if (hasMathJax) {
                node.style.display = 'none';
            }
        }
    });
    
    // 移除重复的 MathJax 元素
    const mathElements = element.querySelectorAll('.MathJax');
    const seen = new Set();
    mathElements.forEach(el => {
        const key = el.textContent || el.innerHTML;
        if (seen.has(key)) {
            el.remove();
        } else {
            seen.add(key);
        }
    });
}
```

### 方案 3：使用 onclone 回调

```javascript
html2canvas(element, {
    onclone: (clonedDoc) => {
        const cloned = clonedDoc.getElementById('result-section');
        
        // 1. 隐藏所有原始公式文本
        const walker = clonedDoc.createTreeWalker(
            cloned,
            NodeFilter.SHOW_TEXT,
            null,
            false
        );
        
        let node;
        while (node = walker.nextNode()) {
            if (node.textContent.match(/^\$.*\$$/)) {
                const parent = node.parentElement;
                if (parent && parent.querySelector('.MathJax')) {
                    node.textContent = '';
                }
            }
        }
        
        // 2. 移除重复的 MathJax 元素
        cleanDuplicateMathElements(cloned);
        
        // 3. 确保所有 MathJax 元素可见
        cloned.querySelectorAll('.MathJax').forEach(el => {
            el.style.visibility = 'visible';
            el.style.display = '';
        });
    }
});
```

## 最佳实践

1. **等待机制**：使用动态检测而不是固定延迟
2. **清理元素**：在截图前明确清理重复元素
3. **使用 onclone**：在克隆的 DOM 中处理，不影响原始页面
4. **错误处理**：如果检测超时，仍然尝试截图（可能部分公式未完成）
5. **日志记录**：记录渲染时间，帮助调试

## 调试建议

1. 在浏览器控制台检查 DOM 结构
2. 使用 `getComputedStyle` 检查元素可见性
3. 截图前打印所有 MathJax 元素
4. 比较截图前后的 DOM 结构
5. 检查网络请求，确认图片大小是否异常

