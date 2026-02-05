"""Base parser for trajectory assistant responses."""

import re
from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Optional


class BaseParser(ABC):
    """Base class for parsing assistant responses from trajectories."""

    @abstractmethod
    def parse(self, content: str) -> Dict[str, any]:
        """
        Parse assistant content into thinking and tool calling parts.

        Args:
            content: The assistant's response content

        Returns:
            Dictionary with 'thinking' and 'tool_calls' keys
            - thinking: str or list of str, the thinking/reasoning part
            - tool_calls: list of dict, each containing tool call information
        """
        pass

    @abstractmethod
    def extract_thinking(self, content: str) -> Optional[str]:
        """
        Extract the thinking part from content.

        Args:
            content: The assistant's response content

        Returns:
            The thinking/reasoning text, or None if not found
        """
        pass

    @abstractmethod
    def extract_tool_calls(self, content: str) -> List[Dict[str, any]]:
        """
        Extract tool calls from content.

        Args:
            content: The assistant's response content

        Returns:
            List of tool call dictionaries
        """
        pass

    def coarse_split(self, content: str, split_marker: str) -> Tuple[str, str]:
        """
        Coarse split: split content at the first occurrence of split_marker.
        Everything before is thinking, everything after is tool calls.

        Args:
            content: The assistant's response content
            split_marker: The marker to split on

        Returns:
            Tuple of (thinking_part, tool_calls_part)
        """
        if split_marker not in content:
            return content, ""

        idx = content.find(split_marker)
        return content[:idx], content[idx:]
