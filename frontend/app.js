// API 配置
const API_BASE_URL = localStorage.getItem('api_url') || 'http://localhost:8000';

// MathJax 渲染函数（返回 Promise）
function renderMathJax(element) {
    if (!element) return Promise.resolve();
    
    return new Promise((resolve, reject) => {
        // 检查 MathJax 是否已加载
        if (window.MathJax) {
            // 等待 MathJax 完全初始化
            if (window.MathJax.startup && window.MathJax.startup.promise) {
                window.MathJax.startup.promise.then(() => {
                    if (window.MathJax.typesetPromise) {
                        MathJax.typesetPromise([element])
                            .then(() => resolve())
                            .catch(function(err) {
                                console.error('MathJax rendering error:', err);
                                reject(err);
                            });
                    } else if (window.MathJax.typeset) {
                        MathJax.typeset([element]);
                        resolve();
                    } else {
                        resolve();
                    }
                });
            } else if (window.MathJax.typesetPromise) {
                // 直接使用 typesetPromise
                MathJax.typesetPromise([element])
                    .then(() => resolve())
                    .catch(function(err) {
                        console.error('MathJax rendering error:', err);
                        reject(err);
                    });
            } else if (window.MathJax.typeset) {
                // 使用 typeset
                MathJax.typeset([element]);
                resolve();
            } else {
                // 等待 MathJax 加载
                setTimeout(() => {
                    renderMathJax(element).then(resolve).catch(reject);
                }, 100);
            }
        } else {
            // MathJax 还没加载，等待加载
            setTimeout(() => {
                renderMathJax(element).then(resolve).catch(reject);
            }, 100);
        }
    });
}

// 预览状态
let previewVisible = false;

// 插入公式
function insertFormula(type) {
    const textarea = document.getElementById('question-text');
    const start = textarea.selectionStart;
    const end = textarea.selectionEnd;
    const text = textarea.value;
    
    let formulaText = '';
    if (type === 'inline') {
        formulaText = '$公式$';
    } else {
        formulaText = '$$\n公式\n$$';
    }
    
    const newText = text.substring(0, start) + formulaText + text.substring(end);
    textarea.value = newText;
    
    // 设置光标位置
    if (type === 'inline') {
        textarea.setSelectionRange(start + 1, start + 3);
    } else {
        textarea.setSelectionRange(start + 3, start + 5);
    }
    
    textarea.focus();
    updatePreview();
}

// 切换预览
function togglePreview() {
    previewVisible = !previewVisible;
    const previewContainer = document.getElementById('preview-container');
    const textarea = document.getElementById('question-text');
    const gridContainer = textarea.parentElement.parentElement;
    
    if (previewVisible) {
        previewContainer.style.display = 'block';
        gridContainer.style.gridTemplateColumns = '1fr 1fr';
        updatePreview();
    } else {
        previewContainer.style.display = 'none';
        gridContainer.style.gridTemplateColumns = '1fr';
    }
}

// 更新预览
function updatePreview() {
    if (!previewVisible) return;
    
    const textarea = document.getElementById('question-text');
    const previewContent = document.getElementById('preview-content');
    const text = textarea.value;
    
    if (!text.trim()) {
        previewContent.innerHTML = '<div style="color: #999; font-style: italic;">输入内容后预览将显示在这里...</div>';
        return;
    }
    
    // 使用相同的处理函数
    const html = processMathText(text);
    previewContent.innerHTML = html;
    
    // 触发 MathJax 渲染
    renderMathJax(previewContent);
}

// 初始化
document.addEventListener('DOMContentLoaded', function() {
    document.getElementById('api-url').textContent = API_BASE_URL;
    
    // 设置文件拖拽
    setupFileDragDrop();
    
    // 等待 MathJax 加载完成
    if (window.MathJax && window.MathJax.startup && window.MathJax.startup.promise) {
        window.MathJax.startup.promise.then(() => {
            console.log('MathJax is ready');
        });
    }
    
    // 监听文本输入变化
    const textarea = document.getElementById('question-text');
    if (textarea) {
        textarea.addEventListener('input', updatePreview);
        textarea.addEventListener('keyup', updatePreview);
    }
});

// 切换标签页
function switchTab(tab) {
    // 更新标签按钮
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
    
    if (tab === 'text') {
        document.querySelector('.tab:first-child').classList.add('active');
        document.getElementById('text-tab').classList.add('active');
    } else {
        document.querySelector('.tab:last-child').classList.add('active');
        document.getElementById('image-tab').classList.add('active');
    }
}

// 设置文件拖拽
function setupFileDragDrop() {
    const fileUpload = document.querySelector('.file-upload');
    const fileInput = document.getElementById('image-file');
    
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        fileUpload.addEventListener(eventName, preventDefaults, false);
    });
    
    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }
    
    ['dragenter', 'dragover'].forEach(eventName => {
        fileUpload.addEventListener(eventName, () => {
            fileUpload.querySelector('.file-upload-label').style.borderColor = '#667eea';
            fileUpload.querySelector('.file-upload-label').style.background = '#f0f0ff';
        });
    });
    
    ['dragleave', 'drop'].forEach(eventName => {
        fileUpload.addEventListener(eventName, () => {
            fileUpload.querySelector('.file-upload-label').style.borderColor = '#e0e0e0';
            fileUpload.querySelector('.file-upload-label').style.background = '';
        });
    });
    
    fileUpload.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        if (files.length > 0) {
            fileInput.files = files;
            handleFileSelect({ target: { files: files } });
        }
    });
}

// 处理文件选择
function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) {
        const fileName = document.getElementById('file-name');
        fileName.textContent = `已选择: ${file.name} (${(file.size / 1024).toFixed(2)} KB)`;
        
        // 预览图片
        const reader = new FileReader();
        reader.onload = function(e) {
            // 可以在这里添加图片预览功能
        };
        reader.readAsDataURL(file);
    }
}

// 文本解答
async function solveFromText() {
    const questionText = document.getElementById('question-text').value.trim();
    const topic = document.getElementById('topic').value.trim();
    const renderLatex = document.getElementById('render-latex-text').checked;
    
    if (!questionText) {
        alert('请输入题目文本');
        return;
    }
    
    showLoading(true);
    hideResult();
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/solve/text`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                question_text: questionText,
                topic: topic || null,
                render_latex: renderLatex
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showResult(data);
        } else {
            showError(data.error || '解答失败');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('请求失败: ' + error.message);
    } finally {
        showLoading(false);
    }
}

// 图片解答
async function solveFromImage() {
    const fileInput = document.getElementById('image-file');
    const file = fileInput.files[0];
    
    if (!file) {
        alert('请选择图片文件');
        return;
    }
    
    const useClassification = document.getElementById('use-classification').checked;
    const renderLatex = document.getElementById('render-latex-image').checked;
    
    showLoading(true);
    hideResult();
    
    try {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('use_classification', useClassification);
        formData.append('render_latex', renderLatex);
        
        const response = await fetch(`${API_BASE_URL}/api/solve/image`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            showResult(data);
        } else {
            showError(data.error || '解答失败');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('请求失败: ' + error.message);
    } finally {
        showLoading(false);
    }
}

// 显示结果
function showResult(data) {
    const resultSection = document.getElementById('result-section');
    const resultContent = document.getElementById('result-content');
    const resultInfo = document.getElementById('result-info');
    const classificationInfo = document.getElementById('classification-info');
    
    // 显示推理信息
    let infoHtml = '';
    if (data.inference_info) {
        infoHtml = `
            <span>📊 输入: ${data.inference_info.input_tokens} tokens</span>
            <span>📊 输出: ${data.inference_info.output_tokens} tokens</span>
        `;
    }
    resultInfo.innerHTML = infoHtml;
    
    // 显示分类信息
    if (data.classification) {
        const cls = data.classification;
        classificationInfo.innerHTML = `
            <div class="classification-info">
                <h4>🏷️ 题目分类</h4>
                <p><strong>领域:</strong> ${cls.subject || 'N/A'}</p>
                <p><strong>题型:</strong> ${cls.format || 'N/A'}</p>
                ${cls.semantic_hint ? `<p><strong>主题:</strong> ${cls.semantic_hint}</p>` : ''}
            </div>
        `;
    } else {
        classificationInfo.innerHTML = '';
    }
    
    // 处理解答文本，将公式标记转换为 MathJax 格式
    let answerText = data.answer_text || '';
    
    // 处理文本，支持混合的公式和文本
    const processedHtml = processMathText(answerText);
    resultContent.innerHTML = processedHtml;
    
    // 显示结果区域
    resultSection.classList.add('show');
    
    // 触发 MathJax 渲染（将 $...$ 和 $$...$$ 标记转换为可视化的数学公式）
    // 使用 setTimeout 确保 DOM 已更新后再触发 MathJax 扫描
    setTimeout(() => {
        // 渲染 MathJax，并等待渲染完成后再保存图片
        renderMathJax(resultContent).then(() => {
            // MathJax 渲染完成后，自动保存为图片
            // 额外等待一段时间确保所有内容都已渲染
            setTimeout(() => {
                autoSaveResultAsImage();
            }, 500);
        }).catch(() => {
            // 如果渲染失败，仍然尝试保存（可能公式已部分渲染）
            setTimeout(() => {
                autoSaveResultAsImage();
            }, 1000);
        });
    }, 100);
}

// 显示错误
function showError(message) {
    const resultSection = document.getElementById('result-section');
    const resultContent = document.getElementById('result-content');
    const resultInfo = document.getElementById('result-info');
    const classificationInfo = document.getElementById('classification-info');
    
    resultInfo.innerHTML = '';
    classificationInfo.innerHTML = '';
    resultContent.innerHTML = `<div class="error">❌ ${escapeHtml(message)}</div>`;
    
    resultSection.classList.add('show');
}

// 隐藏结果
function hideResult() {
    const resultSection = document.getElementById('result-section');
    resultSection.classList.remove('show');
}

// 显示/隐藏加载状态
function showLoading(show) {
    const loading = document.getElementById('loading');
    const buttons = document.querySelectorAll('button');
    
    if (show) {
        loading.style.display = 'block';
        buttons.forEach(btn => btn.disabled = true);
    } else {
        loading.style.display = 'none';
        buttons.forEach(btn => btn.disabled = false);
    }
}

// 清空文本输入
function clearTextInput() {
    document.getElementById('question-text').value = '';
    document.getElementById('topic').value = '';
    document.getElementById('render-latex-text').checked = false;
    hideResult();
}

// 清空图片输入
function clearImageInput() {
    document.getElementById('image-file').value = '';
    document.getElementById('file-name').textContent = '';
    document.getElementById('use-classification').checked = true;
    document.getElementById('render-latex-image').checked = false;
    hideResult();
}

// 处理包含数学公式的文本
function processMathText(text) {
    if (!text) return '';
    
    let html = '';
    const lines = text.split('\n');
    
    let inBlockFormula = false;
    let blockFormulaContent = [];
    
    lines.forEach((line, index) => {
        const trimmedLine = line.trim();
        
        // 检查是否是块级公式的开始或结束
        if (trimmedLine === '$$') {
            if (inBlockFormula) {
                // 结束块级公式
                const formula = blockFormulaContent.join('\n');
                html += `<div class="math-display" style="text-align: center; margin: 20px 0; padding: 15px; background: #f9f9f9; border-radius: 8px;">$$${escapeHtml(formula)}$$</div>`;
                blockFormulaContent = [];
                inBlockFormula = false;
            } else {
                // 开始块级公式
                inBlockFormula = true;
            }
            return;
        }
        
        // 检查是否是单行的块级公式（$$...$$）
        if (trimmedLine.startsWith('$$') && trimmedLine.endsWith('$$') && trimmedLine.length > 4) {
            // 单行块级公式
            const formula = trimmedLine.slice(2, -2).trim();
            html += `<div class="math-display" style="text-align: center; margin: 20px 0; padding: 15px; background: #f9f9f9; border-radius: 8px;">$$${escapeHtml(formula)}$$</div>`;
            return;
        }
        
        // 如果正在块级公式中，收集内容
        if (inBlockFormula) {
            blockFormulaContent.push(line);
            return;
        }
        
        // 处理普通文本行
        if (!trimmedLine) {
            html += '<br>';
            return;
        }
        
        // 检查是否包含行内公式或块级公式标记
        if (trimmedLine.includes('$$')) {
            // 处理包含块级公式标记的行（但不在块级公式模式中）
            const parts = line.split('$$');
            let result = '';
            for (let i = 0; i < parts.length; i++) {
                if (i % 2 === 0) {
                    // 普通文本部分
                    result += escapeHtml(parts[i]);
                } else {
                    // 公式部分
                    result += `$$${escapeHtml(parts[i])}$$`;
                }
            }
            html += `<p>${result}</p>`;
        } else {
            // 普通文本，可能包含行内公式 $...$
            html += `<p>${escapeHtml(line)}</p>`;
        }
    });
    
    // 如果最后还在块级公式中（没有闭合），也要处理
    if (inBlockFormula && blockFormulaContent.length > 0) {
        const formula = blockFormulaContent.join('\n');
        html += `<div class="math-display" style="text-align: center; margin: 20px 0; padding: 15px; background: #f9f9f9; border-radius: 8px;">$$${escapeHtml(formula)}$$</div>`;
    }
    
    return html;
}

// 自动保存结果为图片
async function autoSaveResultAsImage() {
    const resultSection = document.getElementById('result-section');
    
    if (!resultSection || !resultSection.classList.contains('show')) {
        return;
    }
    
    // 检查 html2canvas 是否加载
    if (typeof html2canvas === 'undefined') {
        console.warn('html2canvas 未加载，无法自动保存图片');
        return;
    }
    
    try {
        // 等待 MathJax 完全渲染完成
        // 确保所有公式都已正确渲染，避免截图时出现重影
        if (window.MathJax && window.MathJax.startup && window.MathJax.startup.promise) {
            await window.MathJax.startup.promise;
        }
        
        // 等待 MathJax 完成所有渲染任务
        // 检查是否有正在进行的渲染任务（包括后半部分的公式）
        let renderComplete = false;
        let checkCount = 0;
        const maxChecks = 50; // 增加到 50 次（5秒），确保后半部分也能完成
        
        while (!renderComplete && checkCount < maxChecks) {
            // 使用 requestAnimationFrame 确保浏览器完成渲染
            await new Promise(resolve => requestAnimationFrame(resolve));
            
            // 检查 MathJax 是否还在渲染
            if (window.MathJax && window.MathJax.startup) {
                // 等待所有队列中的任务完成
                if (window.MathJax.startup.document && window.MathJax.startup.document.math) {
                    const mathItems = window.MathJax.startup.document.math;
                    let hasPending = false;
                    
                    // 检查所有公式项，包括后半部分的
                    for (let i = 0; i < mathItems.length; i++) {
                        const item = mathItems[i];
                        const state = item.state();
                        if (state === window.MathJax.startup.STATE.PENDING || 
                            state === window.MathJax.startup.STATE.PROCESSING) {
                            hasPending = true;
                            console.log(`⏳ 公式 ${i} 还在渲染中，状态: ${state}`);
                            break;
                        }
                    }
                    
                    if (!hasPending) {
                        // 再检查一次，确保所有元素都已渲染到 DOM
                        const allMathElements = resultSection.querySelectorAll('.MathJax, .MathJax_Display, .MathJax_SVG');
                        const allTextWithFormula = resultSection.textContent.match(/\$\$?[^$]*\$\$?/g) || [];
                        
                        // 如果还有未渲染的公式文本，继续等待
                        if (allTextWithFormula.length > 0 && allMathElements.length < allTextWithFormula.length) {
                            console.log(`⏳ 还有 ${allTextWithFormula.length - allMathElements.length} 个公式未渲染`);
                            hasPending = true;
                        } else {
                            renderComplete = true;
                            console.log(`✅ 所有公式渲染完成，共 ${allMathElements.length} 个`);
                        }
                    }
                } else {
                    renderComplete = true;
                }
            } else {
                renderComplete = true;
            }
            
            if (!renderComplete) {
                await new Promise(resolve => setTimeout(resolve, 100));
                checkCount++;
            }
        }
        
        if (checkCount >= maxChecks) {
            console.warn('⚠️ 等待超时，可能还有公式未完全渲染');
        }
        
        // 额外等待一段时间确保所有内容都已稳定（特别是后半部分）
        await new Promise(resolve => setTimeout(resolve, 800));
        
        // 使用 html2canvas 将结果区域转换为图片
        // 使用更精确的配置避免重影
        const canvas = await html2canvas(resultSection, {
            backgroundColor: '#ffffff',
            scale: 2, // 提高清晰度
            logging: false,
            useCORS: true,
            allowTaint: false,
            width: resultSection.scrollWidth,
            height: resultSection.scrollHeight,
            removeContainer: false, // 不移除容器
            imageTimeout: 0, // 不超时
            onclone: (clonedDoc) => {
                // 在克隆的文档中，清理可能导致重影的元素
                const clonedSection = clonedDoc.getElementById('result-section');
                if (!clonedSection) return;
                
                console.log('🧹 开始清理克隆 DOM 中的重复元素...');
                
                // 1. 隐藏所有原始公式文本（$...$ 或 $$...$$）
                // 遍历所有文本节点，找到公式标记并隐藏
                const allTextNodes = [];
                const walker = clonedDoc.createTreeWalker(
                    clonedSection,
                    NodeFilter.SHOW_TEXT,
                    null,
                    false
                );
                
                let textNode;
                while (textNode = walker.nextNode()) {
                    const text = textNode.textContent.trim();
                    // 检查是否是公式标记（行内或块级）
                    if (text.match(/^\$\$?[^$]*\$\$?$/)) {
                        const parent = textNode.parentElement;
                        // 如果父元素已经有 MathJax 渲染的元素，则清空原始文本
                        if (parent) {
                            const hasMathJax = parent.querySelector('.MathJax') || 
                                             parent.querySelector('.MathJax_Display') ||
                                             parent.querySelector('.MathJax_SVG') ||
                                             parent.closest('.MathJax');
                            if (hasMathJax) {
                                textNode.textContent = '';
                            }
                        }
                    }
                }
                
                // 2. 移除重复的 MathJax 元素（更全面的检查）
                const mathElements = clonedSection.querySelectorAll('.MathJax, .MathJax_Display, .MathJax_SVG, [class*="MathJax"]');
                const seenFormulas = new Map();
                const elementsToRemove = [];
                
                mathElements.forEach((el) => {
                    // 获取公式的位置和内容作为唯一标识
                    const rect = el.getBoundingClientRect();
                    const content = el.textContent || el.innerHTML || '';
                    const key = `${Math.round(rect.top)}_${Math.round(rect.left)}_${content.substring(0, 50)}`;
                    
                    if (seenFormulas.has(key)) {
                        // 发现重复，标记为删除
                        console.log('🗑️ 发现重复的 MathJax 元素，位置:', rect.top, rect.left);
                        elementsToRemove.push(el);
                    } else {
                        seenFormulas.set(key, el);
                    }
                });
                
                // 移除重复元素
                elementsToRemove.forEach(el => el.remove());
                
                // 3. 隐藏 MathJax 预览元素
                const previewElements = clonedSection.querySelectorAll('.MathJax_Preview, .MathJax_Preview_HTML');
                previewElements.forEach(el => {
                    el.style.display = 'none';
                    el.style.visibility = 'hidden';
                    el.style.opacity = '0';
                });
                
                // 4. 确保所有有效的 MathJax 元素可见
                const visibleMathElements = clonedSection.querySelectorAll('.MathJax, .MathJax_Display, .MathJax_SVG');
                visibleMathElements.forEach(el => {
                    const style = window.getComputedStyle(el);
                    if (style.display === 'none' || style.visibility === 'hidden') {
                        el.style.visibility = 'visible';
                        el.style.display = '';
                    }
                });
                
                console.log(`✅ 清理完成: 移除了 ${elementsToRemove.length} 个重复元素`);
            }
        });
        
        // 将 canvas 转换为 blob
        canvas.toBlob(async (blob) => {
            if (!blob) {
                console.error('图片生成失败');
                return;
            }
            
            // 创建 FormData 发送到后端
            const formData = new FormData();
            const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5);
            const filename = `result_${timestamp}.png`;
            formData.append('file', blob, filename);
            formData.append('type', 'result_image');
            
            // 发送到后端保存
            try {
                console.log('📤 开始发送图片到后端...', `${API_BASE_URL}/api/save-image`);
                
                const response = await fetch(`${API_BASE_URL}/api/save-image`, {
                    method: 'POST',
                    body: formData
                });
                
                console.log('📥 收到后端响应:', response.status, response.statusText);
                
                if (!response.ok) {
                    const errorText = await response.text();
                    console.error('❌ 后端响应错误:', response.status, errorText);
                    throw new Error(`HTTP ${response.status}: ${errorText}`);
                }
                
                const data = await response.json();
                console.log('📦 响应数据:', data);
                
                if (data.success) {
                    console.log(`✅ 结果已自动保存为图片: ${data.file_path}`);
                    // 可选：在页面上显示保存成功的提示
                    showSaveNotification(data.file_path);
                } else {
                    console.error('❌ 保存失败:', data.error || data.message);
                    showSaveNotification(`保存失败: ${data.error || data.message}`, true);
                }
            } catch (error) {
                console.error('❌ 发送图片到后端失败:', error);
                console.error('错误详情:', error.message, error.stack);
                showSaveNotification(`保存失败: ${error.message}`, true);
            }
        }, 'image/png', 0.95);
        
    } catch (error) {
        console.error('自动保存图片失败:', error);
    }
}

// 显示保存成功通知
function showSaveNotification(filePath, isError = false) {
    // 创建通知元素
    const notification = document.createElement('div');
    const bgColor = isError ? '#f44336' : '#4CAF50';
    const icon = isError ? '❌' : '✅';
    const title = isError ? '保存失败' : '图片已自动保存';
    
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${bgColor};
        color: white;
        padding: 15px 20px;
        border-radius: 8px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        z-index: 10000;
        font-size: 14px;
        max-width: 300px;
        animation: slideIn 0.3s ease-out;
    `;
    
    const displayText = typeof filePath === 'string' ? filePath.split('/').pop() : filePath;
    notification.innerHTML = `
        <div style="display: flex; align-items: center; gap: 10px;">
            <span>${icon}</span>
            <div>
                <div style="font-weight: 600;">${title}</div>
                <div style="font-size: 12px; opacity: 0.9; margin-top: 4px;">${displayText}</div>
            </div>
        </div>
    `;
    
    // 添加动画样式
    if (!document.getElementById('save-notification-style')) {
        const style = document.createElement('style');
        style.id = 'save-notification-style';
        style.textContent = `
            @keyframes slideIn {
                from {
                    transform: translateX(100%);
                    opacity: 0;
                }
                to {
                    transform: translateX(0);
                    opacity: 1;
                }
            }
        `;
        document.head.appendChild(style);
    }
    
    document.body.appendChild(notification);
    
    // 3秒后自动移除
    setTimeout(() => {
        notification.style.animation = 'slideIn 0.3s ease-out reverse';
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 300);
    }, 3000);
}

// HTML 转义
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// 修改 API 地址
function changeApiUrl() {
    const currentUrl = API_BASE_URL;
    const newUrl = prompt('请输入新的 API 地址:', currentUrl);
    if (newUrl && newUrl.trim()) {
        localStorage.setItem('api_url', newUrl.trim());
        location.reload();
    }
}

