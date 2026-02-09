"""GLM format tool prompt converter."""

import json
import re
from typing import Dict, List
from .base_tool_prompt_converter import BaseToolPromptConverter


class GLMToolPromptConverter(BaseToolPromptConverter):
    """Converter for GLM (JSON) format tool descriptions."""

    def parse_tools(self, tool_description: str) -> List[Dict]:
        """
        Parse tools from GLM JSON format.

        Args:
            tool_description: GLM format tool description

        Returns:
            List of tool dictionaries
        """
        tools = []

        # Extract lines between <tools></tools>
        # Use findall to get all matches, then take the last one (the actual tools block)
        # This handles cases where the description text contains "<tools></tools>" as an example
        tools_matches = re.findall(r'<tools>(.*?)</tools>', tool_description, re.DOTALL)
        if not tools_matches:
            return tools

        # Take the longest match (which should be the actual tools block, not example text)
        tools_content = max(tools_matches, key=len).strip()

        if not tools_content:
            return tools

        # Parse each JSON line
        for line in tools_content.split('\n'):
            line = line.strip()
            if not line:
                continue
            try:
                tool_data = json.loads(line)
                if 'function' in tool_data:
                    func = tool_data['function']
                    tools.append({
                        'name': func.get('name', ''),
                        'description': func.get('description', ''),
                        'parameters': func.get('parameters', {})
                    })
            except Exception as e:
                # Debug: print what failed to parse
                print(f"Warning: Failed to parse line as JSON: {line[:100]}... Error: {e}")
                continue

        return tools

    def convert_to_format(self, tools: List[Dict], target_format: str) -> str:
        """
        Convert tools to target format.

        Args:
            tools: List of tool dictionaries
            target_format: Target format ('xml', 'glm', 'mcp_jsonl')

        Returns:
            Formatted tool description string
        """
        if target_format == 'xml':
            return self._generate_xml_format(tools)
        elif target_format == 'glm':
            return self._generate_glm_format(tools)
        elif target_format == 'mcp_jsonl':
            return self._generate_mcp_jsonl_format(tools)
        else:
            return self._generate_glm_format(tools)

    def _generate_xml_format(self, tools: List[Dict]) -> str:
        """Generate native XML format tool description."""
        lines = ['# Tools', '', 'You have access to the following functions:', '', '<tools>']

        for tool in tools:
            lines.append('<function>')
            lines.append(f"<name>{tool['name']}</name>")
            lines.append(f"<description>{tool['description']}</description>")

            if 'parameters' in tool and tool['parameters']:
                lines.append('<parameters>')
                params = tool['parameters']

                for param_name, param_info in params.get('properties', {}).items():
                    lines.append('<parameter>')
                    lines.append(f"<name>{param_name}</name>")
                    lines.append(f"<type>{param_info.get('type', 'string')}</type>")
                    lines.append(f"<description>{param_info.get('description', '')}</description>")
                    if 'enum' in param_info:
                        lines.append(f"<enum>{json.dumps(param_info['enum'])}</enum>")
                    lines.append('</parameter>')

                if params.get('required'):
                    lines.append(f"<required>{json.dumps(params['required'])}</required>")

                lines.append('</parameters>')

            lines.append('</function>')

        lines.append('</tools>')
        lines.append('')
        lines.append('If you choose to call a function ONLY reply in the following format with NO suffix:')
        lines.append('')
        lines.append('<tool_call>')
        lines.append('<function=example_function_name>')
        lines.append('<parameter=example_parameter_1>')
        lines.append('value_1')
        lines.append('</parameter>')
        lines.append('<parameter=example_parameter_2>')
        lines.append('This is the value for the second parameter')
        lines.append('that can span')
        lines.append('multiple lines')
        lines.append('</parameter>')
        lines.append('</function>')
        lines.append('</tool_call>')
        lines.append('')
        lines.append('<IMPORTANT>')
        lines.append('Reminder:')
        lines.append('- Function calls MUST follow the specified format: an inner <function=...></function> block must be nested within <tool_call></tool_call> XML tags')
        lines.append('- Required parameters MUST be specified')
        lines.append('- You may provide optional reasoning for your function call in natural language BEFORE the function call, but NOT after')
        lines.append('- If there is no function call available, answer the question like normal with your current knowledge and do not tell the user about function calls')
        lines.append('</IMPORTANT>')

        return '\n'.join(lines)

    def _generate_glm_format(self, tools: List[Dict]) -> str:
        """Generate GLM JSON format tool description."""
        lines = ['# Tools', '', 'You may call one or more functions to assist with the user query.', '']
        lines.append('You are provided with function signatures within <tools></tools> XML tags:')
        lines.append('<tools>')

        for tool in tools:
            tool_data = {
                'type': 'function',
                'function': {
                    'name': tool['name'],
                    'description': tool['description'],
                    'parameters': tool.get('parameters', {})
                }
            }
            lines.append(json.dumps(tool_data, ensure_ascii=False))

        lines.append('</tools>')
        lines.append('')
        lines.append('For each function call, output the function name and arguments within the following XML format:')
        lines.append('<tool_call>{function-name}<arg_key>{arg-key-1}</arg_key><arg_value>{arg-value-1}</arg_value><arg_key>{arg-key-2}</arg_key><arg_value>{arg-value-2}</arg_value>...</tool_call>')

        return '\n'.join(lines)

    def _generate_mcp_jsonl_format(self, tools: List[Dict]) -> str:
        """Generate MCP JSONL format tool description."""
        lines = ['# Tools', '', 'You have access to the following functions:', '', '<tools>']

        for tool in tools:
            tool_data = {
                'name': tool['name'],
                'description': tool['description'],
                'parameters': tool.get('parameters', {})
            }
            lines.append(json.dumps(tool_data, ensure_ascii=False))

        lines.append('</tools>')
        lines.append('')
        lines.append('For each function call, return a JSON object with the following format:')
        lines.append('<tool_call>')
        lines.append('{"name": "function_name", "arguments": {"param1": "value1", "param2": "value2"}}')
        lines.append('</tool_call>')
        lines.append('')
        lines.append('<IMPORTANT>')
        lines.append('Reminder:')
        lines.append('- Function calls MUST be valid JSON nested within <tool_call></tool_call> XML tags')
        lines.append('- Required parameters MUST be specified')
        lines.append('- You may provide optional reasoning BEFORE the function call')
        lines.append('</IMPORTANT>')

        return '\n'.join(lines)
