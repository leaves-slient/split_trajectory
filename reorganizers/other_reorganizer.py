"""Other format reorganizer - placeholder for custom formats.

You can extend this to support additional trajectory formats.
"""

from typing import Dict, List, Optional
from .base_reorganizer import BaseReorganizer


class OtherReorganizer(BaseReorganizer):
    """Placeholder reorganizer for other/custom formats.

    Extend this class to add support for additional trajectory formats.
    """

    def reorganize(self, parsed_data: Dict[str, any]) -> List[Dict[str, str]]:
        """
        Reorganize parsed data - placeholder implementation.

        Args:
            parsed_data: Dictionary with 'thinking' and 'tool_calls' keys

        Returns:
            List of message dictionaries
        """
        messages = []

        thinking = parsed_data.get('thinking')
        if thinking:
            messages.append(self.create_message('assistant', thinking))

        return messages

    def format_thinking(self, thinking: Optional[str]) -> Optional[str]:
        """
        Format thinking - placeholder implementation.

        Args:
            thinking: The thinking text

        Returns:
            The thinking text as-is
        """
        return thinking

    def format_tool_call(self, tool_call: Dict[str, any]) -> str:
        """
        Format tool call - placeholder implementation.

        Args:
            tool_call: Dictionary with 'name' and 'parameters' keys

        Returns:
            String representation of the tool call
        """
        return str(tool_call)
