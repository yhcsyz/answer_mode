# 开发优先级计划

本文档定义了 ThinkThinkSyn 数学问题解答器的开发优先级和实现顺序。

## 开发阶段

### 阶段 1：基础架构（优先级：最高）
- [x] 项目目录结构
- [ ] 工具模块（utils）
  - [ ] logger.py - 日志工具
  - [ ] file_utils.py - 文件操作工具
  - [ ] async_utils.py - 异步编程工具
- [ ] 配置模块完善（config/config.py）

### 阶段 2：核心功能模块（优先级：高）
- [ ] 文本处理模块（src/text_processing.py）
  - 文本清理和格式化
  - LaTeX 公式识别和提取
  - Prompt 构建
- [ ] 大模型对接模块（src/model_inference.py）
  - ThinkThinkSyn API 调用封装
  - 响应解析
  - 错误处理

### 阶段 3：渲染和分类（优先级：中）
- [ ] LaTeX 渲染模块（src/latex_to_image.py）
  - 单个公式渲染
  - 批量公式渲染
  - 配置参数支持
- [ ] 图片分类模块（src/image_classifier.py）
  - 图片上传和识别
  - 使用 Pydantic schema 约束输出

### 阶段 4：核心解答器（优先级：高）
- [ ] 数学问题解答器（app/solver.py）
  - 整合所有模块
  - 端到端流程实现
  - 结果格式化

### 阶段 5：入口和示例（优先级：中）
- [ ] CLI 入口（main.py）
- [ ] 示例代码（examples/）
  - example.py - 基础使用示例
  - async_example.py - 异步编程示例
  - demo.py - 演示代码

### 阶段 6：测试（优先级：中）
- [ ] 单元测试
  - test_text_processing.py
  - test_model_inference.py
  - test_latex_render.py

## 开发原则

1. **不修改 thinkthinksyn 模块**：保持原有客户端代码不变
2. **异步优先**：所有 I/O 操作使用异步方式
3. **错误处理**：完善的异常处理和日志记录
4. **配置驱动**：通过 config.py 统一管理配置
5. **模块化设计**：每个模块职责单一，易于测试和维护

## 开发顺序

按照上述阶段顺序，每完成一个阶段，进行代码审查和测试，确保功能正常后再进行下一阶段。

