# Trajectory Parser and Reorganizer

解析轨迹数据中assistant的回复，区分思考部分和工具调用部分，并可以重组成期望的消息格式。

## 版本信息

**当前版本：v2.1**

最新更新：
- ✅ 支持目录批量处理
- ✅ 修复GLM解析器tool_name提取问题
- ✅ 独立的解析器和重组器，支持格式转换
- ✅ 消息命名优化（parsed_messages + messages）

## 目录结构

```
split_trajectory/
├── data/                 # 数据目录
│   ├── glm47/           # GLM格式数据
│   └── xml/             # XML格式数据
├── parsers/             # 解析器模块
│   ├── __init__.py
│   ├── base_parser.py   # 基础解析器
│   ├── glm_parser.py    # GLM格式解析器
│   ├── xml_parser.py    # XML格式解析器
│   └── other_parser.py  # 自定义格式解析器（占位符）
├── reorganizers/        # 重组器模块
│   ├── __init__.py
│   ├── base_reorganizer.py   # 基础重组器
│   ├── glm_reorganizer.py    # GLM格式重组器
│   ├── xml_reorganizer.py    # XML格式重组器
│   └── other_reorganizer.py  # 自定义格式重组器（占位符）
├── main.py              # 主程序入口
├── test_parsers.py      # 测试脚本
└── README.md            # 本文件
```

## 快速开始

### 命令行使用

```bash
# 单文件处理
python3 main.py data/glm47/file.json -o output.json -pf glm -rf glm

# 目录批量处理
python3 main.py data/glm47 -o output_dir -pf glm -rf xml

# 格式转换
python3 main.py data/xml -o glm_output -pf xml -rf glm

# 查看帮助
python3 main.py --help
```

### Python代码使用

```python
from main import TrajectoryProcessor

# 或者直接导入解析器和重组器
from parsers.glm_parser import GLMParser
from reorganizers.xml_reorganizer import XMLReorganizer

# 创建处理器
processor = TrajectoryProcessor(parser_format='glm', reorganizer_format='xml')

# 处理单个文件
result = processor.process_file('input.json', 'output.json')

# 批量处理目录
results = processor.process_files('data/glm47', 'output_dir')
```

> **注意**: `parsers/` 和 `reorganizers/` 的 `__init__.py` 为空，使用完整路径导入。

---

## 功能说明

### 1. 解析器（Parsers）

解析器负责从assistant的回复中提取思考部分和工具调用部分。

#### GLM格式
- 思考部分：`<think></think>` 标签
- 工具调用：`<tool_call>` 标签，参数使用 `<arg_key>` 和 `<arg_value>`

示例：
```
<think>
我要执行一个命令来查找文件
</think>

<tool_call>execute_bash
<arg_key>command</arg_key><arg_value>find /path -name "*.py"</arg_value>
</tool_call>
```

#### XML格式
- 思考部分：`<think></think>` 标签
- 工具调用：`<function=name>` 标签，参数使用 `<parameter=key>`

示例：
```
<think>
我要执行一个命令来查找文件
</think>

<function=execute_bash>
<parameter=command>find /path -name "*.py"</parameter>
</function>
```

### 2. 重组器（Reorganizers）

重组器负责将解析后的数据重新组织成期望的消息格式。

### 3. 扩展性

如果有新的数据格式需要解析，可以：
1. 在 `parsers/` 目录创建新的解析器，继承 `BaseParser`
2. 在 `reorganizers/` 目录创建新的重组器，继承 `BaseReorganizer`
3. 可以使用 `other_parser.py` 和 `other_reorganizer.py` 作为起点

## 使用方法

详细的命令行参数和Python API已在"快速开始"部分说明。

### 参数说明：
- `input`: 输入文件或目录路径
- `-pf, --parser-format`: 解析器格式 (glm/xml/other)
- `-rf, --reorganizer-format`: 重组器格式 (glm/xml/other)
- `-o, --output`: 输出文件（单文件时）或输出目录（目录批处理时）

## 测试

运行测试脚本：

```bash
# 单元测试
python3 test_parsers.py

# 使用示例
bash example.sh
```

## 核心特性

### 1. 独立的解析和重组
- 解析器和重组器完全解耦
- 支持任意格式组合
- 实现灵活的格式转换

### 2. 消息命名规范
- `messages`: 重组后的消息（最终输出格式）
- `parsed_messages`: 原始消息 + 解析结果（中间数据）
- 保持数据结构清晰，易于理解

### 3. 格式转换
已实现：
- GLM ↔ XML 双向转换
- 同格式重新格式化
- 支持扩展更多格式

### 4. 批量处理
- 支持单文件和目录批量处理
- 自动识别输入类型
- 详细的处理进度和统计信息

## 注意事项

1. 所有文件路径使用UTF-8编码
2. JSON文件使用缩进为2的格式
3. 解析器会尽力处理不完整的标签
4. 处理后的数据包含 `parsed_messages` 和 `messages` 两个列表
5. 解析器和重组器是独立的，可以任意组合

## 扩展开发

如果需要添加新的数据格式：

1. 在 `parsers/` 目录创建新的解析器，继承 `BaseParser`
2. 在 `reorganizers/` 目录创建新的重组器，继承 `BaseReorganizer`
3. 参考 `other_parser.py` 和 `other_reorganizer.py` 作为模板

