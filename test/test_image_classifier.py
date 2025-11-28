"""图片分类模块测试"""
import sys
import os
import asyncio
from pathlib import Path

# 获取当前文件目录
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

from src.image_classifier import (
    classify_question_image, image_to_base64,
    build_classification_prompt, get_classification_json_schema
)


def test_image_to_base64():
    """测试图片转 base64"""
    print("=" * 60)
    print("测试图片转 base64")
    print("=" * 60)
    
    # 检查是否有测试图片
    test_image = Path("data/input/test_image.png")
    if not test_image.exists():
        print(f"   [跳过] 测试图片不存在: {test_image}")
        print("   请将测试图片放到 data/input/ 目录")
        return
    
    try:
        base64_str = image_to_base64(test_image)
        if base64_str:
            print(f"   [成功] 转换成功")
            print(f"   Base64 长度: {len(base64_str)} 字符")
            print(f"   前缀: {base64_str[:50]}...")
        else:
            print("   [失败] 转换失败")
    except Exception as e:
        print(f"   [错误] 转换出错: {e}")


def test_build_prompt():
    """测试 prompt 构建"""
    print("\n" + "=" * 60)
    print("测试分类 Prompt 构建")
    print("=" * 60)
    
    prompt = build_classification_prompt()
    print(f"Prompt 长度: {len(prompt)}")
    print(f"Prompt 预览（前200字符）:")
    print(prompt[:200] + "...")


def test_json_schema():
    """测试 JSON Schema"""
    print("\n" + "=" * 60)
    print("测试 JSON Schema")
    print("=" * 60)
    
    schema = get_classification_json_schema()
    print(f"Schema 类型: {type(schema)}")
    print(f"必需字段: {schema.get('required', [])}")
    print(f"问题字段数: {len(schema['properties']['questions']['items']['properties'])}")


async def test_classify_image():
    """测试图片分类功能"""
    print("\n" + "=" * 60)
    print("测试图片分类功能")
    print("=" * 60)
    
    # 检查是否有测试图片
    test_image = Path("data/input/test_image.png")
    if not test_image.exists():
        print(f"   [跳过] 测试图片不存在: {test_image}")
        print("   请将测试图片放到 data/input/ 目录")
        return
    
    print(f"   图片路径: {test_image}")
    print("   开始分类...")
    
    try:
        result = await classify_question_image(test_image)
        
        if result:
            print(f"\n   [成功] 分类成功！")
            print(f"   题目数量: {result.question_count}")
            print(f"   语言: {result.language}")
            print(f"   是否多小问: {result.has_multiple_parts}")
            
            if result.questions:
                q = result.questions[0]
                print(f"\n   第一个题目信息:")
                print(f"     数学领域: {q.subject}")
                print(f"     题型: {q.format}")
                print(f"     难度: {q.difficulty}")
                print(f"     需要图形: {q.need_diagram}")
                print(f"     置信度: {q.confidence}")
                if q.semantic_hint:
                    print(f"     语义提示: {q.semantic_hint}")
        else:
            print("   [失败] 分类失败")
    except Exception as e:
        print(f"   [错误] 分类出错: {e}")
        import traceback
        traceback.print_exc()


async def main():
    """运行所有测试"""
    print("图片分类模块测试")
    print("=" * 60)
    print()
    
    # 基础功能测试（不需要 API）
    test_image_to_base64()
    test_build_prompt()
    test_json_schema()
    
    # 完整分类测试（需要 API Key 和测试图片）
    await test_classify_image()
    
    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)
    print("\n注意：完整分类测试需要：")
    print("1. 有效的 API Key")
    print("2. 测试图片（放到 data/input/test_image.png）")


if __name__ == "__main__":
    asyncio.run(main())

