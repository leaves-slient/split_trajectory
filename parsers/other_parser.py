"""Other format parser - placeholder for custom formats.

You can extend this to support additional trajectory formats.
"""

from typing import Dict, List, Optional
from .base_parser import BaseParser


class OtherParser(BaseParser):
    """Placeholder parser for other/custom formats.

    Extend this class to add support for additional trajectory formats.
    """

    def parse(self, content: str) -> Dict[str, any]:
        """
        Parse content - placeholder implementation.

        Args:
            content: The assistant's response content

        Returns:
            Dictionary with 'thinking' and 'tool_calls' keys
        """
        return {
            "thinking": content,
            "tool_calls": [],
            "raw_thinking_part": content,
            "raw_tool_calls_part": ""
        }

    def extract_thinking(self, content: str) -> Optional[str]:
        """
        Extract thinking - placeholder implementation.

        Args:
            content: The content to extract thinking from

        Returns:
            The entire content as thinking
        """
        return content if content else None

    def extract_tool_calls(self, content: str) -> List[Dict[str, any]]:
        """
        Extract tool calls - placeholder implementation.

        Args:
            content: The content to extract tool calls from

        Returns:
            Empty list (no tool calls extracted)
        """
        return []
