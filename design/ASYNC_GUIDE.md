# 异步编程指南

本文档介绍项目中异步编程的最佳实践和使用方法。

## 📚 目录

- [为什么使用异步编程](#为什么使用异步编程)
- [核心概念](#核心概念)
- [工具函数](#工具函数)
- [使用示例](#使用示例)
- [最佳实践](#最佳实践)
- [常见问题](#常见问题)

---

## 为什么使用异步编程

### 优势

1. **非阻塞 I/O**：在等待网络请求（如 API 调用）时，可以处理其他任务
2. **高并发**：可以同时处理多个请求，提高吞吐量
3. **资源效率**：相比多线程，异步编程更轻量，资源占用更少

### 适用场景

- ✅ 网络 I/O（API 调用、HTTP 请求）
- ✅ 文件 I/O（大文件读写）
- ✅ 数据库操作
- ❌ CPU 密集型任务（应使用线程池）

---

## 核心概念

### 1. 协程（Coroutine）

使用 `async def` 定义的函数：

```python
async def fetch_data():
    # 异步操作
    result = await some_async_function()
    return result
```

### 2. await 关键字

等待异步操作完成：

```python
result = await fetch_data()  # 等待 fetch_data 完成
```

### 3. 事件循环（Event Loop）

运行异步代码的引擎：

```python
# 方式1：使用 asyncio.run()
asyncio.run(main())

# 方式2：手动管理
loop = asyncio.get_event_loop()
loop.run_until_complete(main())
```

---

## 工具函数

### 1. `run_in_thread(func, *args, **kwargs)`

将同步的 CPU 密集型任务放到线程池中执行，避免阻塞事件循环。

```python
from utils.async_utils import run_in_thread

def cpu_intensive_task(n):
    result = 0
    for i in range(n):
        result += i ** 2
    return result

# 在事件循环中执行，不阻塞
result = await run_in_thread(cpu_intensive_task, 1000000)
```

**使用场景：**
- 图片题型识别前的图像处理
- LaTeX 渲染
- 文件 I/O
- 其他 CPU 密集型任务

### 2. `@async_timeout(seconds)`

为异步函数添加超时控制。

```python
from utils.async_utils import async_timeout

@async_timeout(30)  # 30秒超时
async def api_call():
    # 如果超过30秒未完成，会抛出 asyncio.TimeoutError
    return await some_api()
```

### 3. `@async_retry(max_attempts, delay, backoff)`

为异步函数添加重试机制。

```python
from utils.async_utils import async_retry

@async_retry(max_attempts=3, delay=1.0, backoff=2.0)
async def unreliable_api():
    # 失败后会自动重试，延迟时间递增（1s, 2s, 4s）
    return await api_call()
```

### 4. `gather_with_concurrency_limit(tasks, limit)`

限制并发数量的 `asyncio.gather`。

```python
from utils.async_utils import gather_with_concurrency_limit

tasks = [process_item(item) for item in items]
# 最多同时执行5个任务
results = await gather_with_concurrency_limit(tasks, limit=5)
```

### 5. `safe_await(coro, default, log_error)`

安全地执行协程，捕获异常。

```python
from utils.async_utils import safe_await

result = await safe_await(
    risky_operation(),
    default={"error": "操作失败"},
    log_error=True
)
```

### 6. `create_task_safely(coro, name)`

安全地创建任务，添加错误处理。

```python
from utils.async_utils import create_task_safely

task = create_task_safely(process_data(), name="数据处理")
result = await task
```

---

## 使用示例

### 示例1：批量处理

```python
async def batch_process(problems):
    solver = MathProblemSolver()
    
    # 并发处理所有问题
    tasks = [solver.solve_from_text(p) for p in problems]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    return results
```

### 示例2：限制并发

```python
async def limited_batch_process(problems, max_concurrent=3):
    solver = MathProblemSolver()
    
    tasks = [solver.solve_from_text(p) for p in problems]
    results = await gather_with_concurrency_limit(tasks, limit=max_concurrent)
    
    return results
```

### 示例3：超时和重试

```python
from utils.async_utils import async_timeout, async_retry

@async_timeout(60)  # 60秒超时
@async_retry(max_attempts=3, delay=2.0)  # 失败重试3次
async def reliable_api_call():
    return await api.call()
```

### 示例4：混合异步和同步任务

```python
async def mixed_processing():
    # 异步任务
    api_result = await fetch_from_api()
    
    # CPU 密集型任务（使用线程池）
    processed = await run_in_thread(cpu_intensive_process, api_result)
    
    # 再次异步任务
    saved = await save_to_database(processed)
    
    return saved
```

---

## 最佳实践

### ✅ 推荐做法

1. **使用 `async/await` 进行异步 I/O**
   ```python
   async def fetch_data():
       return await api.get_data()
   ```

2. **CPU 密集型任务使用线程池**
   ```python
   result = await run_in_thread(cpu_task, args)
   ```

3. **添加超时控制**
   ```python
   @async_timeout(30)
   async def api_call():
       return await api.call()
   ```

4. **添加重试机制**
   ```python
   @async_retry(max_attempts=3)
   async def unreliable_call():
       return await api.call()
   ```

5. **使用 `asyncio.gather` 并发执行**
   ```python
   results = await asyncio.gather(task1(), task2(), task3())
   ```

6. **限制并发数量**
   ```python
   results = await gather_with_concurrency_limit(tasks, limit=5)
   ```

### ❌ 避免的做法

1. **不要在异步函数中阻塞事件循环**
   ```python
   # ❌ 错误：会阻塞事件循环
   async def bad_example():
       time.sleep(5)  # 阻塞！
   
   # ✅ 正确：使用 await
   async def good_example():
       await asyncio.sleep(5)  # 非阻塞
   ```

2. **不要在异步函数中直接调用 CPU 密集型任务**
   ```python
   # ❌ 错误：会阻塞事件循环
   async def bad_example():
       result = heavy_computation()  # 阻塞！
   
   # ✅ 正确：使用线程池
   async def good_example():
       result = await run_in_thread(heavy_computation)
   ```

3. **不要忘记处理异常**
   ```python
   # ❌ 错误：未处理异常
   result = await risky_operation()
   
   # ✅ 正确：使用 safe_await 或 try-except
   result = await safe_await(risky_operation(), default={})
   ```

---

## 常见问题

### Q1: 什么时候使用 `asyncio.gather` vs `asyncio.create_task`?

- **`asyncio.gather`**：等待所有任务完成，获取所有结果
- **`asyncio.create_task`**：创建任务但不等待，用于后台任务

```python
# gather：等待所有任务
results = await asyncio.gather(task1(), task2())

# create_task：后台执行，不等待
task = asyncio.create_task(background_job())
# 继续执行其他代码...
result = await task  # 需要时才等待
```

### Q2: 如何调试异步代码？

使用 `asyncio.run()` 和添加日志：

```python
import logging
logging.basicConfig(level=logging.DEBUG)

async def debug_example():
    logger.debug("开始执行")
    result = await some_async_function()
    logger.debug(f"结果: {result}")
    return result

asyncio.run(debug_example())
```

### Q3: 如何处理异步函数的异常？

```python
# 方式1：使用 try-except
try:
    result = await risky_operation()
except Exception as e:
    logger.error(f"操作失败: {e}")

# 方式2：使用 safe_await
result = await safe_await(risky_operation(), default={})
```

### Q4: 如何取消正在运行的异步任务？

```python
task = asyncio.create_task(long_running_task())

# 取消任务
task.cancel()

try:
    await task
except asyncio.CancelledError:
    print("任务已取消")
```

---

## 项目中的异步使用

### 主要异步模块

1. **`model_inference.py`**：API 调用（网络 I/O）
2. **`main.py`**：主流程协调
3. **`image_classifier.py`**：图片题目分类（多模态调用）
4. **`latex_to_image.py`**：渲染处理（使用线程池）

### 异步装饰器使用

```python
# model_inference.py
@async_timeout(120)  # 2分钟超时
@async_retry(max_attempts=3, delay=2.0)  # 重试3次
async def inference(self, prompt: str):
    # ...
```

```python
# main.py
@async_timeout(300)  # 5分钟超时
@async_retry(max_attempts=2, delay=1.0)  # 重试2次
async def solve_from_text(self, text: str):
    # ...
```

---

## 更多资源

- [Python asyncio 官方文档](https://docs.python.org/3/library/asyncio.html)
- [Real Python - Async IO](https://realpython.com/async-io-python/)
- [asyncio 最佳实践](https://docs.python.org/3/library/asyncio-dev.html)

---

**提示**：运行 `python async_example.py` 查看更多实际示例！

