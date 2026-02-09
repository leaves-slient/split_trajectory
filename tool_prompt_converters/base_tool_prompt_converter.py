"""Base tool prompt converter for converting tool descriptions between formats."""

from abc import ABC, abstractmethod
from typing import Dict, List


class BaseToolPromptConverter(ABC):
    """Base class for converting tool prompt descriptions between formats."""

    @abstractmethod
    def convert_to_format(self, tools: List[Dict], target_format: str) -> str:
        """
        Convert parsed tools to target format string.

        Args:
            tools: List of tool dictionaries with 'name', 'description', 'parameters'
            target_format: Target format identifier (e.g., 'xml', 'glm', 'mcp_jsonl')

        Returns:
            Formatted tool description string
        """
        pass

    @abstractmethod
    def parse_tools(self, tool_description: str) -> List[Dict]:
        """
        Parse tool description string into structured format.

        Args:
            tool_description: Original tool description string

        Returns:
            List of tool dictionaries with 'name', 'description', 'parameters'
        """
        pass

    def convert(self, tool_description: str, target_format: str) -> str:
        """
        Convert tool description to target format.

        Args:
            tool_description: Original tool description string
            target_format: Target format identifier

        Returns:
            Converted tool description string
        """
        # Parse tools from current format
        tools = self.parse_tools(tool_description)

        # Convert to target format
        return self.convert_to_format(tools, target_format)
