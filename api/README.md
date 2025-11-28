# 数学问题解答 API

基于 FastAPI 的数学问题解答服务，提供文本和图片两种输入方式。

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件（可选，如果使用默认配置可跳过）：

```env
TTS_APIKEY=your_api_key_here
LATEX_PNG_DIR=./data/output
```

### 3. 启动服务

```bash
python start_api.py
```

或者使用 uvicorn 直接启动：

```bash
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

服务启动后，访问：
- API 文档：http://localhost:8000/docs
- ReDoc 文档：http://localhost:8000/redoc
- 健康检查：http://localhost:8000/health

## API 端点

### 1. 健康检查

```
GET /health
```

返回服务状态。

### 2. 文本解答

```
POST /api/solve/text
```

**请求体：**
```json
{
  "question_text": "已知函数 f(x) = x^2 + 2x + 1，求 f(3) 的值。",
  "topic": "代数",
  "render_latex": false
}
```

**响应：**
```json
{
  "success": true,
  "answer_text": "解答内容...",
  "classification": null,
  "inference_info": {
    "input_tokens": 100,
    "output_tokens": 200
  },
  "rendered_images": [],
  "metadata": {}
}
```

### 3. 图片解答

```
POST /api/solve/image
```

**请求：**
- `file`: 图片文件（multipart/form-data）
- `use_classification`: 是否先进行分类（默认 true）
- `render_latex`: 是否渲染 LaTeX（默认 false）

**响应：**
```json
{
  "success": true,
  "answer_text": "解答内容...",
  "classification": {
    "subject": "代数",
    "format": "计算题",
    "semantic_hint": "一元二次方程"
  },
  "inference_info": {
    "input_tokens": 150,
    "output_tokens": 250
  },
  "rendered_images": [],
  "metadata": {}
}
```

## 使用示例

### Python 示例

```python
import requests

# 文本解答
response = requests.post(
    "http://localhost:8000/api/solve/text",
    json={
        "question_text": "求解方程 x^2 - 5x + 6 = 0",
        "topic": "代数",
        "render_latex": False
    }
)
result = response.json()
print(result["answer_text"])

# 图片解答
with open("question.png", "rb") as f:
    response = requests.post(
        "http://localhost:8000/api/solve/image",
        files={"file": f},
        data={
            "use_classification": True,
            "render_latex": False
        }
    )
result = response.json()
print(result["answer_text"])
```

### cURL 示例

```bash
# 文本解答
curl -X POST "http://localhost:8000/api/solve/text" \
  -H "Content-Type: application/json" \
  -d '{
    "question_text": "求解方程 x^2 - 5x + 6 = 0",
    "topic": "代数"
  }'

# 图片解答
curl -X POST "http://localhost:8000/api/solve/image" \
  -F "file=@question.png" \
  -F "use_classification=true" \
  -F "render_latex=false"
```

## 配置说明

### 环境变量

- `TTS_APIKEY`: ThinkThinkSyn API 密钥
- `LATEX_PNG_DIR`: LaTeX 渲染图片输出目录（默认：`./data/output`）

### 服务器配置

在 `start_api.py` 中可以修改：
- `host`: 监听地址（默认：`0.0.0.0`）
- `port`: 监听端口（默认：`8000`）
- `reload`: 是否启用自动重载（开发模式）

## 生产环境部署

### 使用 Gunicorn + Uvicorn Workers

```bash
pip install gunicorn
gunicorn api.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### 使用 Docker

创建 `Dockerfile`：

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

构建和运行：

```bash
docker build -t math-solver-api .
docker run -p 8000:8000 math-solver-api
```

## 注意事项

1. **API 密钥**：确保设置了正确的 ThinkThinkSyn API 密钥
2. **文件大小**：图片文件建议不超过 10MB
3. **并发处理**：默认情况下，FastAPI 可以处理多个并发请求
4. **CORS**：当前配置允许所有来源，生产环境应限制具体域名

## 故障排除

### 1. 导入错误

确保在项目根目录运行，或设置 `PYTHONPATH`：

```bash
export PYTHONPATH=$PYTHONPATH:.
```

### 2. 端口被占用

修改 `start_api.py` 中的端口号，或使用其他端口：

```bash
uvicorn api.main:app --port 8001
```

### 3. API 密钥错误

检查 `.env` 文件或环境变量中的 `TTS_APIKEY` 是否正确设置。

