GLM_PREFIX = '''############################ prompt_with_tools ############################
[gMASK]<sop><|system|>
# Tools

You may call one or more functions to assist with the user query.

You are provided with function signatures within <tools></tools> XML tags:
<tools>
{"type": "function", "function": {"name": "get_weather", "description": "Get current weather for a city.", "parameters": {"type": "object", "properties": {"city": {"type": "string", "description": "City name, e.g. Hangzhou"}, "unit": {"type": "string", "enum": ["celsius", "fahrenheit"], "description": "Temperature unit"}}, "required": ["city"]}}}
{"type": "function", "function": {"name": "search_news", "description": "Search latest news by keyword.", "parameters": {"type": "object", "properties": {"query": {"type": "string", "description": "Search keyword"}, "top_k": {"type": "integer", "description": "How many results to return"}}, "required": ["query"]}}}
{"type": "function", "function": {"name": "run_python", "description": "Execute a short Python snippet for quick calculations.", "parameters": {"type": "object", "properties": {"code": {"type": "string", "description": "Python code"}}, "required": ["code"]}}}
</tools>

For each function call, output the function name and arguments within the following XML format:
<tool_call>{function-name}<arg_key>{arg-key-1}</arg_key><arg_value>{arg-value-1}</arg_value><arg_key>{arg-key-2}</arg_key><arg_value>{arg-value-2}</arg_value>...</tool_call><|system|>You are a careful assistant that can use tools when needed.<|user|>Hangzhou weather today, and summarize 2 latest AI news briefly.<|assistant|><think>
############################ prompt_without_tools ############################
[gMASK]<sop><|system|>You are a careful assistant that can use tools when needed.<|user|>Hangzhou weather today, and summarize 2 latest AI news briefly.<|assistant|><think>
'''

QWEN_PREFIX = '''############################ prompt_with_tools ############################
<|im_start|>system
You are a careful assistant that can use tools when needed.

# Tools

You have access to the following functions:

<tools>
<function>
<name>get_weather</name>
<description>Get current weather for a city.</description>
<parameters>
<parameter>
<name>city</name>
<type>string</type>
<description>City name, e.g. Hangzhou</description>
</parameter>
<parameter>
<name>unit</name>
<type>string</type>
<description>Temperature unit</description>
<enum>["celsius", "fahrenheit"]</enum>
</parameter>
<required>["city"]</required>
</parameters>
</function>
<function>
<name>search_news</name>
<description>Search latest news by keyword.</description>
<parameters>
<parameter>
<name>query</name>
<type>string</type>
<description>Search keyword</description>
</parameter>
<parameter>
<name>top_k</name>
<type>integer</type>
<description>How many results to return</description>
</parameter>
<required>["query"]</required>
</parameters>
</function>
<function>
<name>run_python</name>
<description>Execute a short Python snippet for quick calculations.</description>
<parameters>
<parameter>
<name>code</name>
<type>string</type>
<description>Python code</description>
</parameter>
<required>["code"]</required>
</parameters>
</function>
</tools>

If you choose to call a function ONLY reply in the following format with NO suffix:

<tool_call>
<function=example_function_name>
<parameter=example_parameter_1>
value_1
</parameter>
<parameter=example_parameter_2>
This is the value for the second parameter
that can span
multiple lines
</parameter>
</function>
</tool_call>

<IMPORTANT>
Reminder:
- Function calls MUST follow the specified format: an inner <function=...></function> block must be nested within <tool_call></tool_call> XML tags
- Required parameters MUST be specified
- You may provide optional reasoning for your function call in natural language BEFORE the function call, but NOT after
- If there is no function call available, answer the question like normal with your current knowledge and do not tell the user about function calls
</IMPORTANT><|im_end|>
<|im_start|>user
Hangzhou weather today, and summarize 2 latest AI news briefly.<|im_end|>
<|im_start|>assistant

############################ prompt_without_tools ############################
<|im_start|>system
You are a careful assistant that can use tools when needed.<|im_end|>
<|im_start|>user
Hangzhou weather today, and summarize 2 latest AI news briefly.<|im_end|>
<|im_start|>assistant
'''