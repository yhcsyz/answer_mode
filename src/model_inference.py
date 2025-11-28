"""大模型对接模块

负责调用 ThinkThinkSyn API 进行推理，解析响应，处理错误。
"""

from typing import Optional, TypedDict, AsyncGenerator

from thinkthinksyn import ThinkThinkSyn
from thinkthinksyn.data_types import CompletionInput, CompletionOutput, CompletionStreamOutput

from config.config import API_KEY, DEFAULT_MODEL_FILTER, ENABLE_JSON_SCHEMA, build_llm_payload
from utils.logger import default_logger
from utils.async_utils import retry_async


class InferenceResult(TypedDict):
    """推理结果"""
    answer_text: str  # 模型返回的解答文本
    input_tokens: int  # 输入 token 数量
    output_tokens: int  # 输出 token 数量
    raw_output: CompletionOutput  # 原始输出（用于调试）


class ModelInference:
    """大模型推理类"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        初始化模型推理器
        
        Args:
            api_key: API 密钥，如果为 None 则使用配置文件中的 API_KEY
        """
        self.api_key = api_key or API_KEY
        self.client = ThinkThinkSyn(apikey=self.api_key)
        default_logger.info("模型推理器初始化完成")
    
    async def inference(
        self,
        prompt: str,
        topic: Optional[str] = None,
        json_schema: Optional[dict] = None,
        medias: Optional[dict] = None,
        max_retries: int = 3
    ) -> InferenceResult:
        """
        调用大模型进行推理
        
        Args:
            prompt: 发送给模型的 prompt
            topic: 题目主题（可选，用于日志）
            json_schema: JSON Schema 约束（可选）
            medias: 媒体内容（可选，如图片）
            max_retries: 最大重试次数
        
        Returns:
            推理结果，包含解答文本、token 数量等
        
        Raises:
            Exception: 当 API 调用失败时抛出异常
        """
        # 构建 payload
        payload = build_llm_payload(prompt, medias=medias, json_schema=json_schema)
        
        # 如果没有 json_schema 但启用了 JSON Schema，则不添加
        if json_schema is None and not ENABLE_JSON_SCHEMA:
            payload.pop('json_schema', None)
        
        default_logger.info(f"开始调用大模型推理（主题: {topic or '未指定'}）")
        
        # 使用重试机制调用 API
        async def _call_api():
            return await self.client.completion(**payload)
        
        try:
            raw_output = await retry_async(_call_api, max_retries=max_retries)
        except Exception as e:
            default_logger.error(f"大模型推理失败: {e}")
            raise
        
        # 解析响应
        answer_text = raw_output.get('text', '').strip()
        input_tokens = raw_output.get('input_token_count', 0)
        output_tokens = raw_output.get('output_token_count', 0)
        
        default_logger.info(
            f"推理完成：输出长度 {len(answer_text)}, "
            f"输入 tokens: {input_tokens}, 输出 tokens: {output_tokens}"
        )
        
        return {
            "answer_text": answer_text,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "raw_output": raw_output
        }
    
    async def inference_from_text(
        self,
        text: str,
        topic: Optional[str] = None,
        json_schema: Optional[dict] = None,
        max_retries: int = 3
    ) -> InferenceResult:
        """
        从文本直接进行推理（使用文本作为 prompt）
        
        Args:
            text: 输入文本（将直接作为 prompt）
            topic: 题目主题（可选）
            json_schema: JSON Schema 约束（可选）
            max_retries: 最大重试次数
        
        Returns:
            推理结果
        """
        return await self.inference(
            prompt=text,
            topic=topic,
            json_schema=json_schema,
            max_retries=max_retries
        )
    
    async def stream_inference(
        self,
        prompt: str,
        topic: Optional[str] = None,
        json_schema: Optional[dict] = None,
        medias: Optional[dict] = None
    ) -> AsyncGenerator[str, None]:
        """
        流式调用大模型进行推理
        
        Args:
            prompt: 发送给模型的 prompt
            topic: 题目主题（可选）
            json_schema: JSON Schema 约束（可选）
            medias: 媒体内容（可选）
        
        Yields:
            每个 chunk 的文本内容
        """
        # 构建 payload
        payload = build_llm_payload(prompt, medias=medias, json_schema=json_schema)
        
        if json_schema is None and not ENABLE_JSON_SCHEMA:
            payload.pop('json_schema', None)
        
        default_logger.info(f"开始流式调用大模型推理（主题: {topic or '未指定'}）")
        
        try:
            async for chunk in self.client.stream_completion(**payload):
                if chunk.get('event') == 'message':
                    yield chunk.get('data', '')
        except Exception as e:
            default_logger.error(f"流式推理失败: {e}")
            raise


# 全局实例（可选，方便直接使用）
_default_inference: Optional[ModelInference] = None


def get_inference(api_key: Optional[str] = None) -> ModelInference:
    """
    获取模型推理实例（单例模式）
    
    Args:
        api_key: API 密钥，如果为 None 则使用配置文件中的 API_KEY
    
    Returns:
        模型推理实例
    """
    global _default_inference
    if _default_inference is None or (api_key and api_key != _default_inference.api_key):
        _default_inference = ModelInference(api_key=api_key)
    return _default_inference

