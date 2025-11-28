"""异步编程工具模块"""

import asyncio
from typing import Any, Callable, Coroutine, List, Optional, TypeVar

from utils.logger import default_logger

T = TypeVar('T')


async def run_with_timeout(
    coro: Coroutine[Any, Any, T],
    timeout: float,
    default: Optional[T] = None
) -> Optional[T]:
    """
    运行协程并设置超时
    
    Args:
        coro: 要运行的协程
        timeout: 超时时间（秒）
        default: 超时时的默认返回值
    
    Returns:
        协程的返回值，如果超时则返回 default
    """
    try:
        return await asyncio.wait_for(coro, timeout=timeout)
    except asyncio.TimeoutError:
        default_logger.warning(f"操作超时（{timeout}秒）")
        return default
    except Exception as e:
        default_logger.error(f"异步操作出错: {e}")
        raise


async def run_batch(
    coros: List[Coroutine[Any, Any, T]],
    max_concurrent: int = 5
) -> List[T]:
    """
    批量运行协程，限制并发数
    
    Args:
        coros: 协程列表
        max_concurrent: 最大并发数
    
    Returns:
        结果列表（按输入顺序）
    """
    semaphore = asyncio.Semaphore(max_concurrent)
    
    async def run_with_semaphore(coro: Coroutine[Any, Any, T]) -> T:
        async with semaphore:
            return await coro
    
    tasks = [run_with_semaphore(coro) for coro in coros]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # 检查是否有异常
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            default_logger.error(f"批量执行第 {i} 个任务时出错: {result}")
    
    return results


async def retry_async(
    coro_func: Callable[[], Coroutine[Any, Any, T]],
    max_retries: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0
) -> T:
    """
    异步重试装饰器
    
    Args:
        coro_func: 返回协程的函数（无参数）
        max_retries: 最大重试次数
        delay: 初始延迟时间（秒）
        backoff: 延迟时间倍增因子
    
    Returns:
        协程的返回值
    
    Raises:
        最后一次尝试的异常
    """
    last_exception = None
    
    for attempt in range(max_retries + 1):
        try:
            return await coro_func()
        except Exception as e:
            last_exception = e
            if attempt < max_retries:
                wait_time = delay * (backoff ** attempt)
                default_logger.warning(
                    f"第 {attempt + 1} 次尝试失败，{wait_time:.2f} 秒后重试: {e}"
                )
                await asyncio.sleep(wait_time)
            else:
                default_logger.error(f"重试 {max_retries} 次后仍然失败: {e}")
    
    raise last_exception


def run_async(coro: Coroutine[Any, Any, T]) -> T:
    """
    在事件循环中运行协程（同步调用异步函数）
    
    Args:
        coro: 要运行的协程
    
    Returns:
        协程的返回值
    """
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(coro)

