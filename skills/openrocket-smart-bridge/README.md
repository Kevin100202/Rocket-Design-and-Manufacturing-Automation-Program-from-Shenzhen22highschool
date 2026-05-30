# OpenRocket智能多格式桥接Skill - 使用说明

## 版本
v2.0.0

## 功能概述
本Skill作为外部大模型与OpenRocket 23.09软件之间的通用数据通道，**自动识别并转换**大模型输出的任意常见格式（JSON指令、Python代码、PARAMS键值对、自然语言描述），将其统一转换为标准OpenRocket API调用，然后返回标准化的JSON结果。

**绝对原则**：Skill仅做**格式识别与转换**，不添加任何参数验证、数据加工、错误修正、优化算法等业务逻辑，所有决策100%由外部大模型做出。

## 支持的4种输入格式（按优先级自动识别）

### 格式1：标准JSON指令（最高优先级）
```json
{
  "action": "load_rocket",
  "file_path": "SoundingRocket.ork"
}
```

```json
{
  "action": "set_parameter",
  "component_path": "Rocket/Sustainer/Nose cone",
  "parameter": "length",
  "value": 0.6
}
```

```json
{
  "action": "run_simulation",
  "sim_index": 0
}
```

### 格式2：Python代码片段（第二优先级）
```python
# 加载火箭设计
bridge.load_rocket("SoundingRocket.ork")

# 修改鼻锥长度
bridge.set_parameter("Rocket/Sustainer/Nose cone", "length", 0.6)

# 运行仿真
result = bridge.run_simulation()
print(result)
```

### 格式3：PARAMS键值对格式（第三优先级）
```
ACTION=load_rocket
FILE_PATH=SoundingRocket.ork
```

```
ACTION=set_parameter
COMPONENT_PATH=Rocket/Sustainer/Body tube
PARAMETER=diameter
VALUE=0.1
```

```
ACTION=run_simulation
SIM_INDEX=0
```

### 格式4：自然语言描述（最低优先级，仅支持简单指令）
- "加载SoundingRocket.ork这个火箭设计文件"
- "把鼻锥的长度设置为0.6米" ❌（复杂指令，会返回错误，提示使用JSON格式）
- "运行第0个仿真并返回结果" ✅（简单指令，支持）
- "关闭JVM" ✅（简单指令，支持）

## 统一输出格式

无论输入是什么格式，Skill始终返回**完全相同的标准化JSON结果**。

**成功示例：**
```json
{
  "success": true,
  "max_altitude_m": 1523.45,
  "max_velocity_mps": 210.78,
  "max_acceleration_g": 17.32,
  "apogee_time_s": 21.45,
  "flight_time_s": 52.67,
  "landing_velocity_mps": 8.23,
  "stability_caliber": 2.08
}
```

**失败示例：**
```json
{
  "success": false,
  "error": "组件不存在: Nose cone"
}
```

## 安装要求

### 依赖环境
- Python >= 3.8
- JPype1 >= 1.4.0（用于JVM调用）
- NumPy >= 1.20.0
- OpenRocket 23.09 JAR文件

### 安装步骤
1. 将本Skill目录放入OpenClaw的skills目录
2. 安装Python依赖：`pip install JPype1 numpy`
3. 下载OpenRocket 23.09 JAR文件，放置于以下任一位置：
   - `./openrocket.jar`
   - `../openrocket.jar`
   - `~/.openclaw/openrocket.jar`
   - `C:/Program Files/OpenRocket/openrocket.jar`

## 使用方法

### 通过OpenClaw调用
```python
# 示例：通过OpenClaw API调用Skill
result = openclaw.call_skill(
    "openrocket-smart-bridge",
    input=json.dumps({
        "action": "load_rocket",
        "file_path": "SoundingRocket.ork"
    })
)
```

### 本地测试
```bash
# 进入Skill目录
cd openrocket-smart-bridge

# 运行本地测试（会自动测试所有4种输入格式）
python main.py
```

## 核心处理流程

Skill内部自动执行以下流程：

1. **输入格式自动识别**（按优先级）：
   - 首先检查输入是否为JSON格式
   - 如果不是，检查是否包含Python代码特征
   - 如果不是，检查是否包含KEY=VALUE格式
   - 如果都不是，按自然语言描述处理

2. **格式转换**：
   - 将识别出的输入格式转换为标准的内部指令格式
   - 对于Python代码，使用受限的执行环境
   - 对于PARAMS格式，将键值对转换为对应的参数
   - 对于自然语言描述，使用简单的关键词匹配提取指令和参数

3. **OpenRocket API调用**：
   - 调用对应的OpenRocket API方法
   - 不做任何参数验证或数据修改，原样传递

4. **结果返回**：
   - 将API返回结果转换为标准化的JSON格式
   - 原样返回所有错误信息，不做任何过滤或修改

## 必须严格遵守的铁律

1. ❌ **绝对禁止添加任何业务逻辑**，包括但不限于：
   - 参数验证
   - 单位转换
   - 数据过滤
   - 错误修正
   - 优化建议
   - 可视化等

2. ❌ **绝对禁止修改大模型输入的任何数据**，必须原样传递给OpenRocket API

3. ❌ **绝对禁止过滤OpenRocket返回的任何错误信息**，必须原样返回给大模型

4. ✅ **全局单例模式管理JVM**，整个Skill生命周期只启动一次JVM

5. ✅ **所有异常必须捕获**并返回`{"success": false, "error": "异常信息"}`格式

6. ✅ **Python代码执行必须使用受限环境**，只允许调用`bridge`对象的4个方法，禁止执行其他任何代码

7. ✅ **自然语言解析仅支持简单的指令**，复杂指令直接返回错误，提示大模型使用JSON格式

## 原有功能保留

原有Skill的所有功能100%保留，包括：
- 4个核心API方法（`load_rocket`、`set_parameter`、`run_simulation`、`shutdown`）
- 全局单例JVM管理
- 统一的错误处理
- 本地测试代码

## 文件结构

```
openrocket-smart-bridge/
├── skill.yaml          # Skill配置（更新输入输出Schema）
├── main.py             # Skill入口函数（包含格式识别与转换逻辑）
├── openrocket_sdk.py   # OpenRocket API封装（与原有完全一致）
├── format_parser.py    # 输入格式解析器（新添加）
├── __init__.py         # Python包初始化文件
└── README.md           # 使用说明（本文件）
```

## 技术支持

如有问题，请检查：
1. OpenRocket JAR文件是否存在
2. JVM是否成功启动（查看日志）
3. 输入格式是否符合要求
4. 错误信息是否完整返回

**注意**：本Skill严格遵循"只做格式转换，不做业务逻辑"的原则，所有决策应由外部大模型做出。
