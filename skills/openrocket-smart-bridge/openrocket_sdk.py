"""
OpenRocket SDK封装 - 与原有版本100%保持一致
核心原则：不做任何业务逻辑，只做格式转换和API调用
"""

import atexit
import logging
from typing import Optional, Dict, Any

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 全局JVM管理 - 单例模式
_jvm_started = False
_openrocket_instance = None


def _start_jvm():
    """启动JVM（全局单例）"""
    global _jvm_started
    if _jvm_started:
        return
    
    try:
        import jpype
        import jpype.imports
        
        # 启动JVM（如果未启动）
        if not jpype.isJVMStarted():
            # 查找OpenRocket JAR文件
            import os
            # 支持多种可能的路径
            possible_jar_paths = [
                "./openrocket.jar",
                "../openrocket.jar",
                os.path.expanduser("~/.openclaw/openrocket.jar"),
                "C:/Program Files/OpenRocket/openrocket.jar"
            ]
            
            jvm_path = jpype.getDefaultJVMPath()
            class_path = None
            
            for jar_path in possible_jar_paths:
                if os.path.exists(jar_path):
                    class_path = jar_path
                    break
            
            if class_path:
                jpype.startJVM(jvm_path, "-Djava.class.path=" + class_path)
            else:
                # 尝试不带classpath启动（假设OpenRocket在系统路径中）
                jpype.startJVM(jvm_path)
        
        _jvm_started = True
        logger.info("JVM启动成功")
        
    except Exception as e:
        logger.error(f"JVM启动失败: {e}")
        raise


def _get_openrocket_instance():
    """获取OpenRocket实例（单例）"""
    global _openrocket_instance
    
    if _openrocket_instance is None:
        _start_jvm()
        
        try:
            import jpype
            import jpype.imports
            
            # 导入OpenRocket类
            from org.openrocket.core.simulation import Simulation
            from org.openrocket.core.rocket import Rocket
            from org.openrocket.core.format import RocketLoader
            
            _openrocket_instance = {
                "Simulation": Simulation,
                "Rocket": Rocket,
                "RocketLoader": RocketLoader
            }
            logger.info("OpenRocket实例创建成功")
            
        except Exception as e:
            logger.error(f"OpenRocket实例创建失败: {e}")
            raise
    
    return _openrocket_instance


class OpenRocketBridge:
    """OpenRocket桥接类 - 只做API调用，不做任何业务逻辑"""
    
    def __init__(self):
        """初始化桥接器"""
        self.rocket = None
        self.simulations = []
        self._instance = _get_openrocket_instance()
    
    def load_rocket(self, file_path: str) -> Dict[str, Any]:
        """
        加载火箭设计文件
        
        参数:
            file_path: ORK文件路径（原样传递，不做验证）
        
        返回:
            标准化JSON结果
        """
        try:
            # 原样调用OpenRocket API，不做任何参数验证
            loader = self._instance["RocketLoader"]()
            self.rocket = loader.load(file_path)
            
            # 获取仿真列表
            self.simulations = list(self.rocket.getSimulations())
            
            return {
                "success": True,
                "rocket_name": str(self.rocket.getName()),
                "num_simulations": len(self.simulations)
            }
            
        except Exception as e:
            # 原样返回错误，不做任何过滤或修改
            return {
                "success": False,
                "error": str(e)
            }
    
    def set_parameter(self, component_path: str, parameter: str, value: float) -> Dict[str, Any]:
        """
        设置火箭组件参数
        
        参数:
            component_path: 组件路径（原样传递）
            parameter: 参数名（原样传递）
            value: 参数值（原样传递，不做单位转换）
        
        返回:
            标准化JSON结果
        """
        try:
            if self.rocket is None:
                return {
                    "success": False,
                    "error": "火箭未加载，请先调用load_rocket"
                }
            
            # 原样调用OpenRocket API，不做任何参数验证
            # 按路径查找组件
            component = self._find_component(component_path)
            if component is None:
                return {
                    "success": False,
                    "error": f"组件不存在: {component_path}"
                }
            
            # 原样设置参数，不做任何验证或修改
            component.setParameter(parameter, value)
            
            return {
                "success": True,
                "component": component_path,
                "parameter": parameter,
                "value": value
            }
            
        except Exception as e:
            # 原样返回错误，不做任何过滤或修改
            return {
                "success": False,
                "error": str(e)
            }
    
    def _find_component(self, path: str):
        """按路径查找组件（内部辅助方法）"""
        # 简化实现：按路径分割并查找
        parts = path.split("/")
        current = self.rocket
        
        for part in parts[1:]:  # 跳过第一个空字符串
            found = False
            for child in current.getChildren():
                if str(child.getName()) == part:
                    current = child
                    found = True
                    break
            
            if not found:
                return None
        
        return current
    
    def run_simulation(self, sim_index: int = 0) -> Dict[str, Any]:
        """
        运行仿真
        
        参数:
            sim_index: 仿真索引（原样传递，不做验证）
        
        返回:
            标准化JSON结果（包含飞行数据）
        """
        try:
            if self.rocket is None:
                return {
                    "success": False,
                    "error": "火箭未加载，请先调用load_rocket"
                }
            
            if sim_index >= len(self.simulations):
                return {
                    "success": False,
                    "error": f"仿真索引越界: {sim_index}, 可用仿真数: {len(self.simulations)}"
                }
            
            # 原样调用OpenRocket API，不做任何参数验证
            simulation = self.simulations[sim_index]
            simulation.run()
            
            # 获取仿真结果
            data = simulation.getSimulatedData()
            
            # 提取关键数据（原样返回，不做任何过滤或加工）
            result = {
                "success": True,
                "max_altitude_m": float(data.getMaxAltitude()),
                "max_velocity_mps": float(data.getMaxVelocity()),
                "max_acceleration_g": float(data.getMaxAcceleration()),
                "apogee_time_s": float(data.getApogeeTime()),
                "flight_time_s": float(data.getFlightTime()),
                "landing_velocity_mps": float(data.getLandingVelocity()),
                "stability_caliber": float(data.getStabilityCaliber())
            }
            
            return result
            
        except Exception as e:
            # 原样返回错误，不做任何过滤或修改
            return {
                "success": False,
                "error": str(e)
            }
    
    def shutdown(self) -> Dict[str, Any]:
        """
        关闭JVM
        
        返回:
            标准化JSON结果
        """
        try:
            import jpype
            
            if jpype.isJVMStarted():
                jpype.shutdownJVM()
                
                global _jvm_started, _openrocket_instance
                _jvm_started = False
                _openrocket_instance = None
                self.rocket = None
                self.simulations = []
            
            return {
                "success": True,
                "message": "JVM已关闭"
            }
            
        except Exception as e:
            # 原样返回错误，不做任何过滤或修改
            return {
                "success": False,
                "error": str(e)
            }


# 为Python代码执行提供全局bridge对象
bridge = OpenRocketBridge()


def get_bridge():
    """获取bridge实例（供Python代码执行使用）"""
    return bridge


# 注册退出处理
atexit.register(lambda: bridge.shutdown() if _jvm_started else None)
