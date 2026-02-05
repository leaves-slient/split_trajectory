"""XML format parser for trajectory assistant responses.

XML format uses:
- <function= tags for function calls
- <parameter= tags for parameters
"""

import re
from typing import Dict, List, Optional
from .base_parser import BaseParser


class XMLParser(BaseParser):
    """Parser for XML format trajectory responses."""

    def parse(self, content: str) -> Dict[str, any]:
        """
        Parse XML format assistant content.

        Args:
            content: The assistant's response content in XML format

        Returns:
            Dictionary with 'thinking' and 'tool_calls' keys
        """
        # Coarse split first
        thinking_part, tool_calls_part = self.coarse_split(content, "<function=")

        # Fine-grained extraction
        thinking = self.extract_thinking(thinking_part) if thinking_part else None
        tool_calls = self.extract_tool_calls(content)

        return {
            "thinking": thinking,
            "tool_calls": tool_calls,
            "raw_thinking_part": thinking_part,
            "raw_tool_calls_part": tool_calls_part
        }

    def extract_thinking(self, content: str) -> Optional[str]:
        """
        Extract thinking from <think> tags in XML format.

        Args:
            content: The content to extract thinking from

        Returns:
            The thinking text, or the original content if no <think> tags found
        """
        # Try to extract from <think></think> tags
        think_pattern = r'<think>(.*?)</think>'
        matches = re.findall(think_pattern, content, re.DOTALL)

        if matches:
            # If we found complete <think> tags, return the content
            return '\n'.join(match.strip() for match in matches)

        # Check if there's an incomplete <think> tag (missing </think>)
        if '<think>' in content:
            # Extract everything after <think>
            idx = content.find('<think>')
            partial_think = content[idx + len('<think>'):].strip()
            if partial_think:
                return partial_think

        # If no <think> tags, return the whole content if it's before tool calls
        if content and not content.strip().startswith('<function='):
            return content.strip()

        return None

    def extract_tool_calls(self, content: str) -> List[Dict[str, any]]:
        """
        Extract tool calls from XML format.

        Args:
            content: The content to extract tool calls from

        Returns:
            List of tool call dictionaries with 'name' and 'parameters' keys
        """
        tool_calls = []

        # Pattern to match function blocks: <function=name>...</function>
        function_pattern = r'<function=(\w+)>(.*?)</function>'
        function_matches = re.findall(function_pattern, content, re.DOTALL)

        for function_name, function_content in function_matches:
            # Extract parameters
            parameters = {}
            param_pattern = r'<parameter=(\w+)>(.*?)</parameter>'
            param_matches = re.findall(param_pattern, function_content, re.DOTALL)

            for param_name, param_value in param_matches:
                parameters[param_name.strip()] = param_value.strip()

            tool_calls.append({
                "name": function_name,
                "parameters": parameters
            })

        return tool_calls
