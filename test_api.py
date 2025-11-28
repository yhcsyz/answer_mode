"""测试 FastAPI 接口"""

import requests
import json
from pathlib import Path

BASE_URL = "http://localhost:8000"


def test_health():
    """测试健康检查"""
    print("=" * 50)
    print("测试健康检查端点")
    print("=" * 50)
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    print()


def test_solve_text():
    """测试文本解答"""
    print("=" * 50)
    print("测试文本解答端点")
    print("=" * 50)
    
    data = {
        "question_text": "已知函数 f(x) = x^2 + 2x + 1，求 f(3) 的值。",
        "topic": "代数",
        "render_latex": False
    }
    
    response = requests.post(
        f"{BASE_URL}/api/solve/text",
        json=data
    )
    
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"成功: {result.get('success')}")
    print(f"解答文本: {result.get('answer_text', '')[:200]}...")
    print(f"推理信息: {result.get('inference_info')}")
    print()


def test_solve_image():
    """测试图片解答"""
    print("=" * 50)
    print("测试图片解答端点")
    print("=" * 50)
    
    # 使用测试图片
    test_image = Path("data/input/images/test_image.png")
    if not test_image.exists():
        print(f"测试图片不存在: {test_image}")
        print("跳过图片解答测试")
        return
    
    with open(test_image, "rb") as f:
        files = {"file": ("test_image.png", f, "image/png")}
        data = {
            "use_classification": True,
            "render_latex": False
        }
        
        response = requests.post(
            f"{BASE_URL}/api/solve/image",
            files=files,
            data=data
        )
    
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"成功: {result.get('success')}")
    if result.get('success'):
        print(f"解答文本: {result.get('answer_text', '')[:200]}...")
        print(f"分类信息: {result.get('classification')}")
        print(f"推理信息: {result.get('inference_info')}")
    else:
        print(f"错误: {result.get('error')}")
    print()


if __name__ == "__main__":
    print("开始测试 FastAPI 接口")
    print()
    
    try:
        test_health()
        test_solve_text()
        test_solve_image()
        
        print("=" * 50)
        print("所有测试完成")
        print("=" * 50)
    except requests.exceptions.ConnectionError:
        print("错误: 无法连接到服务器")
        print("请确保 API 服务已启动: python start_api.py")
    except Exception as e:
        print(f"测试出错: {e}")
        import traceback
        traceback.print_exc()

