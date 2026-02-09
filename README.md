# Trajectory Parser and Reorganizer

解析轨迹数据中assistant的回复，区分思考部分和工具调用部分，并可以重组成期望的消息格式。

## 版本信息

**当前版本：v2.4**

最新更新：
- ✅ 添加 `empty` 选项到 `--tool-prompt-target-format`
- ✅ 优化工具提示词格式自动匹配逻辑（random 格式支持）
- ✅ 所有命令行参数使用全称（`--output` 等）
- ✅ 参数必需性优化（`--parser-format` 和 `--reorganizer-format` 必需）
- ✅ 修复 GLM 工具提示词解析问题（处理描述文本中的示例标签）
- ✅ 重构工具提示词参数命名（更清晰的全称参数）
- ✅ 支持工具提示词格式转换（xml/glm/mcp_jsonl）
- ✅ 工具提示词自动格式匹配（默认跟随 reorganizer）
- ✅ Random重组器，支持数据多样性变换
- ✅ 支持目录批量处理
- ✅ 修复GLM解析器tool_name提取问题
- ✅ 独立的解析器和重组器，支持格式转换
- ✅ 消息命名优化（parsed_messages + messages）

## 目录结构

```
split_trajectory/
├── data/                          # 数据目录
│   ├── glm47/                     # GLM格式数据
│   └── xml/                       # XML格式数据
├── parsers/                       # 解析器模块
│   ├── __init__.py
│   ├── base_parser.py             # 基础解析器
│   ├── glm_parser.py              # GLM格式解析器
│   ├── xml_parser.py              # XML格式解析器
│   └── other_parser.py            # 自定义格式解析器（占位符）
├── reorganizers/                  # 重组器模块
│   ├── __init__.py
│   ├── base_reorganizer.py        # 基础重组器
│   ├── glm_reorganizer.py         # GLM格式重组器
│   ├── xml_reorganizer.py         # XML格式重组器
│   ├── random_reorganizer.py      # 随机格式重组器（数据多样性）
│   └── other_reorganizer.py       # 自定义格式重组器（占位符）
├── tool_prompt_converters/        # 工具提示词转换器模块
│   ├── __init__.py
│   ├── base_tool_prompt_converter.py  # 基础转换器
│   ├── xml_tool_prompt_converter.py   # XML格式转换器
│   └── glm_tool_prompt_converter.py   # GLM格式转换器
├── tool_prompt/                   # 工具提示词样例文件
│   └── glm_sample.txt             # GLM格式工具示例
├── main.py                        # 主程序入口
├── test_parsers.py                # 测试脚本
└── README.md                      # 本文件
```

## 快速开始

### 命令行使用

```bash
# 单文件处理
python3 main.py data/glm47/file.json --output output.json --parser-format glm --reorganizer-format glm

# 目录批量处理
python3 main.py data/glm47 --output output_dir --parser-format glm --reorganizer-format xml

# 格式转换
python3 main.py data/xml --output glm_output --parser-format xml --reorganizer-format glm

# 使用随机格式（数据多样性）
python3 main.py data/glm47 --output random_output --parser-format glm --reorganizer-format random

# 使用工具提示词转换
# 从 GLM 格式的工具文件转换为 XML 格式，并插入到 system 消息开头
python3 main.py data/glm47 --output output_with_tools --parser-format glm --reorganizer-format xml \
  --tool-prompt tool_prompt/glm_sample.txt --tool-prompt-source-format glm --tool-prompt-target-format xml --tool-prompt-mode prepend

# 工具提示词自动格式匹配（不指定 --tool-prompt-target-format 时自动使用 reorganizer format）
python3 main.py data/glm47 --output output_auto --parser-format glm --reorganizer-format xml \
  --tool-prompt tool_prompt/glm_sample.txt --tool-prompt-mode prepend

# 使用 random 格式时，工具提示词自动匹配随机选择的格式
python3 main.py data/glm47 --output output_random --parser-format glm --reorganizer-format random \
  --tool-prompt tool_prompt/glm_sample.txt --tool-prompt-mode prepend

# 明确指定不添加工具提示词（使用 empty）
python3 main.py data/glm47 --output output_no_tools --parser-format glm --reorganizer-format xml \
  --tool-prompt tool_prompt/glm_sample.txt --tool-prompt-target-format empty --tool-prompt-mode prepend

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

#### Random格式（数据多样性）
- **目的**: 通过随机化格式增加训练数据多样性
- **随机元素**:
  - 工具格式: `xml`, `mcp_jsonl`, `glm`
  - 函数标签名: `function`, `tool`, `action`, `tool_call`
  - 参数标签名: `parameter`, `argument`, `attribute`, `variable`
  - 思考格式: `tag` (`<think></think>`), `prefix` (`THOUGHT:`)

示例输出（XML格式变体 + tag思考）:
```
<think>
我需要执行一个命令
</think>

<action=execute_bash>
<argument=command>ls -la</argument>
</action>
```

示例输出（MCP JSONL格式变体 + prefix思考）:
```
THOUGHT: 我需要执行一个命令

<tool_call>
{"name": "execute_bash", "argument": {"command": "ls -la"}}
</tool_call>
```

示例输出（GLM格式变体 + tag思考）:
```
<think>
我需要执行一个命令
</think>

<function>execute_bash
<arg_key>command</arg_key><arg_value>ls -la</arg_value>
</function>
```

每次调用 `reorganize()` 会随机选择格式组合，实现数据多样性。理论上有 3×4×4×2 = 96 种不同的格式组合。

### 3. 工具提示词转换（Tool Prompt Conversion）

**功能概述：**
- 支持将工具描述从一种格式转换为另一种格式
- 自动插入转换后的工具描述到 system 消息中
- 支持 3 种格式：`xml`、`glm`、`mcp_jsonl`

**转换器（Tool Prompt Converters）：**
- **XMLToolPromptConverter**: 解析和转换 XML 格式的工具描述
- **GLMToolPromptConverter**: 解析和转换 GLM JSON 格式的工具描述

**使用场景：**
```bash
# 场景 1: GLM 格式工具 → XML 格式输出
python3 main.py data/glm47 --output output --parser-format glm --reorganizer-format xml \
  --tool-prompt tools.txt --tool-prompt-source-format glm --tool-prompt-target-format xml --tool-prompt-mode prepend

# 场景 2: 自动格式匹配（target format 默认跟随 reorganizer）
python3 main.py data/glm47 --output output --parser-format glm --reorganizer-format xml \
  --tool-prompt tools.txt --tool-prompt-mode prepend

# 场景 3: 转换为 MCP JSONL 格式
python3 main.py data/xml --output output --parser-format xml --reorganizer-format glm \
  --tool-prompt tools.txt --tool-prompt-source-format xml --tool-prompt-target-format mcp_jsonl --tool-prompt-mode prepend

# 场景 4: random 格式自动匹配随机选择的格式
python3 main.py data/glm47 --output output --parser-format glm --reorganizer-format random \
  --tool-prompt tools.txt --tool-prompt-mode prepend

# 场景 5: 使用 empty 不添加工具提示词
python3 main.py data/glm47 --output output --parser-format glm --reorganizer-format xml \
  --tool-prompt tools.txt --tool-prompt-target-format empty --tool-prompt-mode prepend
```

**支持的格式示例：**

GLM 格式：
```
<tools>
{"type": "function", "function": {"name": "get_weather", "description": "...", "parameters": {...}}}
</tools>
```

XML 格式：
```
<tools>
<function>
<name>get_weather</name>
<description>...</description>
<parameters>...</parameters>
</function>
</tools>
```

MCP JSONL 格式：
```
<tools>
{"name": "get_weather", "description": "...", "parameters": {...}}
</tools>
```

### 4. 扩展性

如果有新的数据格式需要解析，可以：
1. 在 `parsers/` 目录创建新的解析器，继承 `BaseParser`
2. 在 `reorganizers/` 目录创建新的重组器，继承 `BaseReorganizer`
3. 可以使用 `other_parser.py` 和 `other_reorganizer.py` 作为起点

## 使用方法

详细的命令行参数和Python API已在"快速开始"部分说明。

### 参数说明：

**基本参数：**
- `input`: 输入文件或目录路径（必需）
- `--output`: 输出文件（单文件时）或输出目录（目录批处理时）

**格式转换参数：**
- `--parser-format`: 解析器格式 (glm/xml/other)，必需
- `--reorganizer-format`: 重组器格式 (glm/xml/random/other)，必需
  - `random`: 随机格式，用于增加数据多样性

**工具提示词参数：**
- `--tool-prompt`: 工具提示词文件路径（可选）
- `--tool-prompt-source-format`: 工具文件的源格式 (xml/glm)
  - 如不指定，默认与 `--parser-format` 相同
- `--tool-prompt-target-format`: 工具要转换成的目标格式 (empty/xml/glm/mcp_jsonl)
  - `empty`: 不添加工具提示词
  - 如不指定且 `--reorganizer-format` 为 `random`：自动使用随机选择的格式（会显示警告）
  - 如不指定且 `--reorganizer-format` 为其他值：默认与 `--reorganizer-format` 相同（会显示警告）
- `--tool-prompt-mode`: 工具提示词插入位置 (none/prepend/append)
  - `none`: 不插入（默认）
  - `prepend`: 插入到 system 消息开头
  - `append`: 插入到 system 消息结尾

## 测试

运行测试脚本：

```bash
# 解析器单元测试
python3 test_parsers.py

# Random重组器测试
python3 test_random_reorganizer.py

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
- Random格式用于数据增强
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

