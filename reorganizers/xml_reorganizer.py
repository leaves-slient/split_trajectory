"""XML format reorganizer for trajectory assistant responses."""

from typing import Dict, List, Optional
from .base_reorganizer import BaseReorganizer


class XMLReorganizer(BaseReorganizer):
    """Reorganizer for XML format trajectory responses."""

    def reorganize(self, parsed_data: Dict[str, any]) -> List[Dict[str, str]]:
        """
        Reorganize parsed XML data into messages format.

        Args:
            parsed_data: Dictionary with 'thinking' and 'tool_calls' keys

        Returns:
            List of message dictionaries
        """
        messages = []

        thinking = parsed_data.get('thinking')
        tool_calls = parsed_data.get('tool_calls', [])

        # Create content combining thinking and tool calls
        content_parts = []

        # Add thinking if present
        if thinking:
            formatted_thinking = self.format_thinking(thinking)
            if formatted_thinking:
                content_parts.append(formatted_thinking)

        # Add tool calls
        for tool_call in tool_calls:
            formatted_call = self.format_tool_call(tool_call)
            content_parts.append(formatted_call)

        # Create a single assistant message
        if content_parts:
            content = '\n\n'.join(content_parts)
            messages.append(self.create_message('assistant', content))

        return messages

    def format_thinking(self, thinking: Optional[str]) -> Optional[str]:
        """
        Format thinking in XML format with <think> tags.

        Args:
            thinking: The thinking text

        Returns:
            Formatted thinking text
        """
        if not thinking:
            return None
        return f"<think>\n{thinking}\n</think>"

    def format_tool_call(self, tool_call: Dict[str, any]) -> str:
        """
        Format a tool call in XML format.

        Args:
            tool_call: Dictionary with 'name' and 'parameters' keys

        Returns:
            Formatted tool call string with <function=> and <parameter=> tags
        """
        name = tool_call.get('name', '')
        parameters = tool_call.get('parameters', {})

        lines = [f"<function={name}>"]

        for key, value in parameters.items():
            lines.append(f"<parameter={key}>{value}</parameter>")

        lines.append("</function>")

        return '\n'.join(lines)

    def _get_tool_format(self) -> str:
        """Return the tool format for XML reorganizer."""
        return 'xml'
