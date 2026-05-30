"""
OpenRocket智能多格式桥接Skill - 主入口
支持JSON/Python/PARAMS/自然语言4种输入格式
核心原则：只做格式识别与转换，不做任何业务逻辑
"""

import sys
import json
from typing import Dict, Any

# 导入OpenRocket SDK和格式解析器
from openrocket_sdk import bridge
from format_parser import FormatParser


def main(input_text: str) -> Dict[str, Any]:
    """
    主入口函数 - 处理所有输入格式并返回标准化JSON结果
    
    参数:
        input_text: 输入文本（支持4种格式）
    
    返回:
        标准化JSON结果
    """
    try:
        # 创建格式解析器
        parser = FormatParser(bridge)
        
        # 自动检测并解析输入格式
        instruction = parser.parse(input_text)
        
        # 执行指令
        result = parser.execute_instruction(instruction)
        
        # 返回标准化JSON结果（原样返回，不做任何修改）
        return result
        
    except Exception as e:
        # 捕获所有异常，原样返回错误信息
        return {
            "success": False,
            "error": str(e)
        }


def handler(args: Dict[str, Any]) -> Dict[str, Any]:
    """
    OpenClaw Skill标准handler函数
    
    参数:
        args: 输入参数（包含input字段）
    
    返回:
        标准化JSON结果
    """
    # 获取输入文本
    input_text = args.get("input", "")
    
    if not input_text:
        return {
            "success": False,
            "error": "输入不能为空"
        }
    
    # 调用主处理函数
    result = main(input_text)
    
    return result


# 本地测试代码
if __name__ == "__main__":
    """
    本地测试 - 测试所有4种输入格式
    """
    
    print("=" * 60)
    print("OpenRocket智能多格式桥接Skill - 本地测试")
    print("=" * 60)
    
    # 测试1：JSON格式
    print("\n【测试1：JSON格式 - 加载火箭】")
    test1_input = '''
    {
        "action": "load_rocket",
        "file_path": "SoundingRocket.ork"
    }
    '''
    result1 = main(test1_input)
    print(f"输入格式：JSON")
    print(f"输入内容：{test1_input.strip()}")
    print(f"执行结果：{json.dumps(result1, indent=2, ensure_ascii=False)}")
    
    # 测试2：Python代码格式
    print("\n【测试2：Python代码格式 - 设置参数】")
    test2_input = '''
bridge.set_parameter("Rocket/Sustainer/Nose cone", "length", 0.6)
print("参数设置成功")
    '''
    result2 = main(test2_input)
    print(f"输入格式：Python代码")
    print(f"输入内容：{test2_input.strip()}")
    print(f"执行结果：{json.dumps(result2, indent=2, ensure_ascii=False)}")
    
    # 测试3：PARAMS键值对格式
    print("\n【测试3：PARAMS键值对格式 - 运行仿真】")
    test3_input = '''
ACTION=run_simulation
SIM_INDEX=0
    '''
    result3 = main(test3_input)
    print(f"输入格式：PARAMS键值对")
    print(f"输入内容：{test3_input.strip()}")
    print(f"执行结果：{json.dumps(result3, indent=2, ensure_ascii=False)}")
    
    # 测试4：自然语言格式
    print("\n【测试4：自然语言格式 - 运行仿真】")
    test4_input = "运行第0个仿真"
    result4 = main(test4_input)
    print(f"输入格式：自然语言")
    print(f"输入内容：{test4_input}")
    print(f"执行结果：{json.dumps(result4, indent=2, ensure_ascii=False)}")
    
    # 测试5：自然语言格式（不支持的复杂指令）
    print("\n【测试5：自然语言格式 - 不支持的复杂指令】")
    test5_input = "把鼻锥的长度设置为0.6米"
    result5 = main(test5_input)
    print(f"输入格式：自然语言")
    print(f"输入内容：{test5_input}")
    print(f"执行结果：{json.dumps(result5, indent=2, ensure_ascii=False)}")
    
    # 测试6：关闭JVM
    print("\n【测试6：关闭JVM】")
    test6_input = "关闭JVM"
    result6 = main(test6_input)
    print(f"输入格式：自然语言")
    print(f"输入内容：{test6_input}")
    print(f"执行结果：{json.dumps(result6, indent=2, ensure_ascii=False)}")
    
    print("\n" + "=" * 60)
    print("所有测试完成")
    print("=" * 60)
