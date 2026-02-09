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

    def reorganize_trajectory(self, parsed_messages: List[Dict[str, any]],
                             tool_prompt: str = None, tool_converter = None,
                             tool_prompt_mode: str = 'none',
                             tool_target_format: str = None) -> List[Dict[str, str]]:
        """
        Reorganize all messages in a trajectory with consistent format.

        Default implementation: process each message independently.
        Subclasses (like RandomReorganizer) can override to ensure format consistency.

        Args:
            parsed_messages: List of parsed messages from a trajectory
            tool_prompt: Original tool prompt string (optional)
            tool_converter: Tool prompt converter instance (optional)
            tool_prompt_mode: Where to insert tool prompt ('none', 'prepend', 'append')
            tool_target_format: Target format for tool conversion (optional, defaults to _get_tool_format())

        Returns:
            List of reorganized message dictionaries
        """
        reorganized_messages = []
        for message in parsed_messages:
            if 'parsed' in message:
                # Reorganize assistant messages
                reorg_result = self.reorganize(message['parsed'])
                reorganized_messages.extend(reorg_result)
            else:
                # Keep other messages as-is
                reorganized_messages.append(message)

        # Handle tool prompt insertion for system messages
        if tool_prompt and tool_converter and tool_prompt_mode != 'none':
            reorganized_messages = self._insert_tool_prompt(
                reorganized_messages, tool_prompt, tool_converter,
                tool_prompt_mode, tool_target_format
            )

        return reorganized_messages

    def _insert_tool_prompt(self, messages: List[Dict[str, str]],
                           tool_prompt: str, tool_converter,
                           tool_prompt_mode: str,
                           tool_target_format: str = None) -> List[Dict[str, str]]:
        """
        Insert tool prompt into system messages.

        Args:
            messages: List of messages
            tool_prompt: Original tool prompt string
            tool_converter: Tool converter instance
            tool_prompt_mode: 'prepend' or 'append'
            tool_target_format: Target format for conversion (optional)

        Returns:
            Messages with tool prompt inserted
        """
        # Get target format: use provided format or fallback to reorganizer default
        target_format = tool_target_format if tool_target_format else self._get_tool_format()

        # Convert tool prompt to target format
        converted_prompt = tool_converter.convert(tool_prompt, target_format)

        # Insert into system messages
        for message in messages:
            if message['role'] == 'system':
                if tool_prompt_mode == 'prepend':
                    message['content'] = converted_prompt + '\n\n' + message['content']
                elif tool_prompt_mode == 'append':
                    message['content'] = message['content'] + '\n\n' + converted_prompt

        return messages

    def _get_tool_format(self) -> str:
        """
        Get the tool format for this reorganizer.

        Subclasses should override this if they use different formats.

        Returns:
            Format string ('xml', 'glm', 'mcp_jsonl')
        """
        # Default: assume reorganizer format matches tool format
        # GLM -> 'glm', XML -> 'xml', etc.
        return 'xml'  # Safe default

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
