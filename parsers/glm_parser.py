"""GLM format parser for trajectory assistant responses.

GLM format uses:
- <tool_call> tags for function calls
- <arg_key> and <arg_value> tags for parameters
"""

import re
from typing import Dict, List, Optional
from .base_parser import BaseParser


class GLMParser(BaseParser):
    """Parser for GLM format trajectory responses."""

    def parse(self, content: str) -> Dict[str, any]:
        """
        Parse GLM format assistant content.

        Args:
            content: The assistant's response content in GLM format

        Returns:
            Dictionary with 'thinking' and 'tool_calls' keys
        """
        # Coarse split first
        thinking_part, tool_calls_part = self.coarse_split(content, "<tool_call>")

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
        Extract thinking from <think> tags in GLM format.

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
        if content and not content.strip().startswith('<tool_call>'):
            return content.strip()

        return None

    def extract_tool_calls(self, content: str) -> List[Dict[str, any]]:
        """
        Extract tool calls from GLM format.

        Args:
            content: The content to extract tool calls from

        Returns:
            List of tool call dictionaries with 'name' and 'parameters' keys
        """
        tool_calls = []

        # Pattern to match tool_call blocks
        tool_call_pattern = r'<tool_call>(.*?)</tool_call>'
        tool_call_matches = re.findall(tool_call_pattern, content, re.DOTALL)

        for tool_call_content in tool_call_matches:
            # Extract tool name - it's the text before the first <arg_key> or newline
            # Remove any leading/trailing whitespace
            tool_call_content = tool_call_content.strip()

            # Find the tool name (text before first <arg_key> or newline)
            if '<arg_key>' in tool_call_content:
                # Tool name is everything before the first <arg_key>
                tool_name = tool_call_content.split('<arg_key>')[0].strip()
            else:
                # If no args, the whole content is the tool name
                tool_name = tool_call_content.split('\n')[0].strip()

            # Extract parameters
            parameters = {}
            arg_pattern = r'<arg_key>(.*?)</arg_key>\s*<arg_value>(.*?)</arg_value>'
            param_matches = re.findall(arg_pattern, tool_call_content, re.DOTALL)

            for key, value in param_matches:
                parameters[key.strip()] = value.strip()

            tool_calls.append({
                "name": tool_name,
                "parameters": parameters
            })

        return tool_calls
