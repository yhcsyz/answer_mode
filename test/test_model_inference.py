"""大模型对接模块测试"""
import sys
import os
import asyncio

# 获取当前文件（test_model_inference.py）的目录
current_dir = os.path.dirname(os.path.abspath(__file__))
# 定位到 src 的父目录（假设 test 与 src 同级）
parent_dir = os.path.dirname(current_dir)
# 将父目录加入 sys.path
sys.path.append(parent_dir)

from src.model_inference import ModelInference, get_inference
from src.text_processing import build_prompt


async def test_inference():
    """测试基本推理功能"""
    print("=" * 50)
    print("测试基本推理功能")
    print("=" * 50)
    
    inference = ModelInference()
    
    # 构建 prompt
    question = "求解方程 x^2 = 4"
    prompt = build_prompt(question, topic="代数")
    
    print(f"题目: {question}")
    print(f"Prompt 长度: {len(prompt)}")
    print("开始调用大模型...")
    
    try:
        result = await inference.inference(prompt, topic="代数")
        print(f"\n推理成功！")
        print(f"解答文本长度: {len(result['answer_text'])}")
        print(f"输入 tokens: {result['input_tokens']}")
        print(f"输出 tokens: {result['output_tokens']}")
        print(f"\n解答文本预览（前500字符）:")
        print(result['answer_text'][:500] + "...")
    except Exception as e:
        print(f"推理失败: {e}")


async def test_inference_from_text():
    """测试从文本直接推理"""
    print("\n" + "=" * 50)
    print("测试从文本直接推理")
    print("=" * 50)
    
    inference = ModelInference()
    
    text = "求解方程 x^2 = 4"
    print(f"输入文本: {text}")
    print("开始调用大模型...")
    
    try:
        result = await inference.inference_from_text(text, topic="代数")
        print(f"\n推理成功！")
        print(f"解答文本长度: {len(result['answer_text'])}")
        print(f"解答文本预览（前300字符）:")
        print(result['answer_text'][:300] + "...")
    except Exception as e:
        print(f"推理失败: {e}")


async def test_stream_inference():
    """测试流式推理"""
    print("\n" + "=" * 50)
    print("测试流式推理")
    print("=" * 50)
    
    inference = ModelInference()
    
    question = "求解方程 x^2 = 4"
    prompt = build_prompt(question, topic="代数")
    
    print(f"题目: {question}")
    print("开始流式调用大模型...")
    print("\n流式输出:")
    print("-" * 50)
    
    try:
        full_text = ""
        async for chunk in inference.stream_inference(prompt, topic="代数"):
            print(chunk, end='', flush=True)
            full_text += chunk
        
        print("\n" + "-" * 50)
        print(f"\n流式推理完成，总长度: {len(full_text)}")
    except Exception as e:
        print(f"\n流式推理失败: {e}")


async def test_get_inference():
    """测试单例模式"""
    print("\n" + "=" * 50)
    print("测试单例模式")
    print("=" * 50)
    
    inference1 = get_inference()
    inference2 = get_inference()
    
    print(f"inference1 id: {id(inference1)}")
    print(f"inference2 id: {id(inference2)}")
    print(f"是否为同一实例: {inference1 is inference2}")


async def main():
    """运行所有测试"""
    # 注意：这些测试需要有效的 API Key
    # 如果没有配置 API Key，测试会失败
    
    print("注意：这些测试需要有效的 API Key")
    print("如果没有配置 API Key，请先设置环境变量 LLM_API_KEY\n")
    
    # 测试单例模式（不需要 API）
    await test_get_inference()
    
    # 以下测试需要 API Key
    await test_inference()
    await test_inference_from_text()
    await test_stream_inference()


if __name__ == "__main__":
    asyncio.run(main())

