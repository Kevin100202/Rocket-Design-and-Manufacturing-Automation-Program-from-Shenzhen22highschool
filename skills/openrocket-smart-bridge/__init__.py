"""
OpenRocket智能多格式桥接Skill
支持JSON/Python/PARAMS/自然语言4种输入格式
核心原则：只做格式识别与转换，不做任何业务逻辑
"""

from .main import main, handler
from .openrocket_sdk import OpenRocketBridge, bridge
from .format_parser import FormatParser

__version__ = "2.0.0"
__all__ = ['main', 'handler', 'OpenRocketBridge', 'bridge', 'FormatParser']
