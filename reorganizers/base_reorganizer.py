"""Base reorganizer for trajectory assistant responses."""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional


class BaseReorganizer(ABC):
    """Base class for reorganizing parsed trajectory data into desired message format."""

    @abstractmethod
    def reorganize(self, parsed_data: Dict[str, any]) -> List[Dict[str, str]]:
        """
        Reorganize parsed data into messages format.

        Args:
            parsed_data: Dictionary with 'thinking' and 'tool_calls' keys

        Returns:
            List of message dictionaries with 'role' and 'content' keys
        """
        pass

    @abstractmethod
    def format_thinking(self, thinking: Optional[str]) -> Optional[str]:
        """
        Format the thinking part.

        Args:
            thinking: The thinking text

        Returns:
            Formatted thinking text
        """
        pass

    @abstractmethod
    def format_tool_call(self, tool_call: Dict[str, any]) -> str:
        """
        Format a single tool call.

        Args:
            tool_call: Dictionary with 'name' and 'parameters' keys

        Returns:
            Formatted tool call string
        """
        pass

    def create_message(self, role: str, content: str) -> Dict[str, str]:
        """
        Create a message dictionary.

        Args:
            role: The role (e.g., 'user', 'assistant')
            content: The message content

        Returns:
            Message dictionary
        """
        return {
            "role": role,
            "content": content
        }
