"""
输入格式解析器 - 支持4种输入格式的自动识别与转换
核心原则：只做格式识别与转换，不做任何业务逻辑
"""

import json
import re
import sys
import io
from typing import Dict, Any, Tuple, Optional
from contextlib import redirect_stdout, redirect_stderr


class FormatParser:
    """输入格式解析器"""
    
    # 格式优先级：JSON > Python > PARAMS > 自然语言
    FORMAT_JSON = "json"
    FORMAT_PYTHON = "python"
    FORMAT_PARAMS = "params"
    FORMAT_NATURAL = "natural"
    
    def __init__(self, bridge_instance):
        """
        初始化解析器
        
        参数:
            bridge_instance: OpenRocketBridge实例（供Python代码执行使用）
        """
        self.bridge = bridge_instance
    
    def detect_format(self, input_text: str) -> str:
        """
        自动检测输入格式（按优先级排序）
        
        参数:
            input_text: 输入文本
        
        返回:
            格式类型（FORMAT_JSON/FORMAT_PYTHON/FORMAT_PARAMS/FORMAT_NATURAL）
        """
        input_text = input_text.strip()
        
        # 优先级1：检查是否为JSON格式
        if self._is_json_format(input_text):
            return self.FORMAT_JSON
        
        # 优先级2：检查是否为Python代码格式
        if self._is_python_format(input_text):
            return self.FORMAT_PYTHON
        
        # 优先级3：检查是否为PARAMS键值对格式
        if self._is_params_format(input_text):
            return self.FORMAT_PARAMS
        
        # 优先级4：默认为自然语言格式
        return self.FORMAT_NATURAL
    
    def _is_json_format(self, text: str) -> bool:
        """检查是否为JSON格式"""
        try:
            json.loads(text)
            return True
        except:
            return False
    
    def _is_python_format(self, text: str) -> bool:
        """检查是否为Python代码格式"""
        # Python代码特征：包含bridge.调用、def、import、print等
        python_keywords = [
            r'bridge\.',           # bridge.method()调用
            r'def\s+\w+\s*\(',     # 函数定义
            r'import\s+\w+',       # import语句
            r'from\s+\w+\s+import', # from...import语句
            r'print\s*\(',         # print语句
            r'result\s*=',          # 变量赋值
        ]
        
        for pattern in python_keywords:
            if re.search(pattern, text):
                return True
        
        return False
    
    def _is_params_format(self, text: str) -> bool:
        """检查是否为PARAMS键值对格式"""
        # PARAMS格式特征：包含KEY=VALUE格式的行
        lines = text.strip().split('\n')
        
        # 至少有一行包含KEY=VALUE格式
        for line in lines:
            line = line.strip()
            if re.match(r'^[A-Z_]+=.+$', line):
                return True
        
        return False
    
    def parse(self, input_text: str) -> Dict[str, Any]:
        """
        解析输入并转换为标准内部指令格式
        
        参数:
            input_text: 输入文本
        
        返回:
            标准内部指令格式：{"action": "...", "params": {...}}
        """
        format_type = self.detect_format(input_text)
        
        if format_type == self.FORMAT_JSON:
            return self._parse_json(input_text)
        elif format_type == self.FORMAT_PYTHON:
            return self._parse_python(input_text)
        elif format_type == self.FORMAT_PARAMS:
            return self._parse_params(input_text)
        else:  # FORMAT_NATURAL
            return self._parse_natural(input_text)
    
    def _parse_json(self, text: str) -> Dict[str, Any]:
        """解析JSON格式"""
        data = json.loads(text)
        
        # 原样返回，不做任何修改
        return {
            "action": data.get("action"),
            "params": data
        }
    
    def _parse_python(self, text: str) -> Dict[str, Any]:
        """解析Python代码格式（受限执行环境）"""
        # 创建受限的执行环境
        restricted_globals = {
            'bridge': self.bridge,
            '__builtins__': {
                # 只允许使用的基础内置函数
                'print': print,
                'len': len,
                'str': str,
                'int': int,
                'float': float,
                'list': list,
                'dict': dict,
                'True': True,
                'False': False,
                'None': None
            }
        }
        
        # 捕获stdout
        stdout_capture = io.StringIO()
        
        try:
            # 在受限环境中执行Python代码
            with redirect_stdout(stdout_capture):
                exec(text, restricted_globals)
            
            # 获取打印的输出
            output = stdout_capture.getvalue().strip()
            
            # 返回执行结果
            return {
                "action": "_python_executed",
                "params": {
                    "code": text,
                    "output": output if output else None
                }
            }
            
        except Exception as e:
            # 原样返回错误，不做任何过滤或修改
            return {
                "action": "_python_error",
                "params": {
                    "error": str(e)
                }
            }
    
    def _parse_params(self, text: str) -> Dict[str, Any]:
        """解析PARAMS键值对格式"""
        params = {}
        lines = text.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if '=' in line:
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip()
                params[key] = value
        
        # 转换为标准内部格式
        action = params.get('ACTION', '').lower()
        
        # 映射参数
        standard_params = {"action": action}
        
        if action == 'load_rocket':
            standard_params['file_path'] = params.get('FILE_PATH', '')
        
        elif action == 'set_parameter':
            standard_params['component_path'] = params.get('COMPONENT_PATH', '')
            standard_params['parameter'] = params.get('PARAMETER', '')
            # 尝试转换为数字
            try:
                standard_params['value'] = float(params.get('VALUE', 0))
            except:
                standard_params['value'] = params.get('VALUE', 0)
        
        elif action == 'run_simulation':
            try:
                standard_params['sim_index'] = int(params.get('SIM_INDEX', 0))
            except:
                standard_params['sim_index'] = 0
        
        return standard_params
    
    def _parse_natural(self, text: str) -> Dict[str, Any]:
        """解析自然语言格式（仅支持简单指令）"""
        text_lower = text.lower()
        
        # 简单关键词匹配（仅支持基本指令）
        
        # 加载火箭
        if '加载' in text_lower or 'load' in text_lower:
            # 提取文件路径
            file_match = re.search(r'[\w\-]+\.ork', text)
            if file_match:
                return {
                    "action": "load_rocket",
                    "params": {
                        "action": "load_rocket",
                        "file_path": file_match.group(0)
                    }
                }
            else:
                return {
                    "action": "_natural_language_error",
                    "params": {
                        "error": "无法从自然语言中提取文件路径，请使用JSON格式"
                    }
                }
        
        # 设置参数
        elif '设置' in text_lower or 'set' in text_lower:
            return {
                "action": "_natural_language_error",
                "params": {
                    "error": "自然语言设置参数功能暂不支持，请使用JSON或Python格式"
                }
            }
        
        # 运行仿真
        elif '运行' in text_lower or '仿真' in text_lower or 'run' in text_lower or 'simulation' in text_lower:
            # 提取仿真索引
            index_match = re.search(r'第?\s*(\d+)\s*个?', text)
            sim_index = 0
            if index_match:
                sim_index = int(index_match.group(1))
            
            return {
                "action": "run_simulation",
                "params": {
                    "action": "run_simulation",
                    "sim_index": sim_index
                }
            }
        
        # 关闭JVM
        elif '关闭' in text_lower or 'shutdown' in text_lower or 'jvm' in text_lower:
            return {
                "action": "shutdown",
                "params": {
                    "action": "shutdown"
                }
            }
        
        # 无法识别的指令
        else:
            return {
                "action": "_natural_language_error",
                "params": {
                    "error": "无法识别自然语言指令，请使用JSON、Python或PARAMS格式"
                }
            }
    
    def execute_instruction(self, instruction: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行解析后的指令
        
        参数:
            instruction: 标准内部指令格式
        
        返回:
            标准化JSON结果
        """
        action = instruction.get("action")
        params = instruction.get("params", {})
        
        # Python代码执行结果
        if action == "_python_executed":
            return {
                "success": True,
                "message": "Python代码执行成功",
                "output": params.get("output")
            }
        
        # Python代码执行错误
        if action == "_python_error":
            return {
                "success": False,
                "error": params.get("error")
            }
        
        # 自然语言解析错误
        if action == "_natural_language_error":
            return {
                "success": False,
                "error": params.get("error")
            }
        
        # 标准API调用（原样传递参数，不做任何验证或修改）
        try:
            if action == "load_rocket":
                return self.bridge.load_rocket(params.get("file_path"))
            
            elif action == "set_parameter":
                return self.bridge.set_parameter(
                    params.get("component_path"),
                    params.get("parameter"),
                    params.get("value")
                )
            
            elif action == "run_simulation":
                return self.bridge.run_simulation(params.get("sim_index", 0))
            
            elif action == "shutdown":
                return self.bridge.shutdown()
            
            else:
                return {
                    "success": False,
                    "error": f"未知动作: {action}"
                }
        
        except Exception as e:
            # 原样返回错误，不做任何过滤或修改
            return {
                "success": False,
                "error": str(e)
            }
