"""Random format reorganizer for trajectory assistant responses with diversity transformation."""

import json
import random
from typing import Dict, List, Optional
from .base_reorganizer import BaseReorganizer


class RandomReorganizer(BaseReorganizer):
    """
    Reorganizer that randomly varies format for data diversity.

    Randomly selects from:
    - Tool formats: xml, mcp_jsonl, glm
    - Function name tags: function, tool, action, tool_call
    - Parameter name tags: parameter, argument, attribute, variable
    - Thought formats: tag (<think></think>), prefix (THOUGHT:)
    """

    def __init__(self):
        """Initialize the random reorganizer with configuration options."""
        # Thought format options
        self.thought_formats = ['tag', 'prefix']

        # Tool format options
        self.tool_formats = ['xml', 'mcp_jsonl', 'glm']

        # Function name tag options
        self.function_name_tags = ['function', 'tool', 'action', 'tool_call']

        # Parameter name tag options
        self.parameter_name_tags = ['parameter', 'argument', 'attribute', 'variable']

        # Current configuration (will be randomized per reorganize call)
        self.current_config = {}

    def _generate_random_config(self) -> Dict[str, str]:
        """
        Generate a random configuration for this reorganization.

        Returns:
            Dictionary with random choices for format elements
        """
        return {
            'thought_format': random.choice(self.thought_formats),
            'tool_format': random.choice(self.tool_formats),
            'function_name_tag': random.choice(self.function_name_tags),
            'parameter_name_tag': random.choice(self.parameter_name_tags)
        }

    def reorganize(self, parsed_data: Dict[str, any]) -> List[Dict[str, str]]:
        """
        Reorganize parsed data into messages with current configuration.

        Note: For RandomReorganizer, prefer using reorganize_trajectory() to ensure
        consistent format across all messages in a trajectory.

        Args:
            parsed_data: Dictionary with 'thinking' and 'tool_calls' keys

        Returns:
            List of message dictionaries
        """
        # If no config is set, generate one (for backward compatibility)
        if not self.current_config:
            self.current_config = self._generate_random_config()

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

    def reorganize_trajectory(self, parsed_messages: List[Dict[str, any]],
                             tool_prompt: str = None, tool_converter = None,
                             tool_prompt_mode: str = 'none',
                             tool_target_format: str = None) -> List[Dict[str, str]]:
        """
        Reorganize all messages in a trajectory with a SINGLE consistent random format.

        This ensures all assistant messages in the same trajectory use the same format configuration.

        Args:
            parsed_messages: List of parsed messages from a trajectory
            tool_prompt: Original tool prompt string (optional)
            tool_converter: Tool prompt converter instance (optional)
            tool_prompt_mode: Where to insert tool prompt ('none', 'prepend', 'append')
            tool_target_format: Target format for tool conversion (optional, ignored for RandomReorganizer)

        Returns:
            List of reorganized message dictionaries
        """
        # Generate ONE random configuration for the entire trajectory
        self.current_config = self._generate_random_config()

        reorganized_messages = []
        for message in parsed_messages:
            if 'parsed' in message:
                # Reorganize assistant messages using the SAME config
                reorg_result = self.reorganize(message['parsed'])
                reorganized_messages.extend(reorg_result)
            else:
                # Keep other messages as-is
                reorganized_messages.append(message)

        # Handle tool prompt insertion for system messages
        # Use the randomly selected tool_format (ignore tool_target_format parameter)
        if tool_prompt and tool_converter and tool_prompt_mode != 'none':
            reorganized_messages = self._insert_tool_prompt(
                reorganized_messages, tool_prompt, tool_converter, tool_prompt_mode
            )

        return reorganized_messages

    def _get_tool_format(self) -> str:
        """Return the currently selected random tool format."""
        return self.current_config.get('tool_format', 'xml')

    def format_thinking(self, thinking: Optional[str]) -> Optional[str]:
        """
        Format thinking using the current random configuration.

        Args:
            thinking: The thinking text

        Returns:
            Formatted thinking text
        """
        if not thinking:
            return None

        config = self.current_config
        thought_format = config.get('thought_format')
        if thought_format == 'tag':
            return f"<think>\n{thinking}\n</think>"
        elif thought_format == 'prefix':
            return f"THOUGHT: {thinking}"
        else:
            return None

    def format_tool_call(self, tool_call: Dict[str, any]) -> str:
        """
        Format a tool call using the current random configuration.

        Args:
            tool_call: Dictionary with 'name' and 'parameters' keys

        Returns:
            Formatted tool call string
        """
        config = self.current_config
        tool_format = config.get('tool_format', 'xml')

        if tool_format == 'xml':
            return self._format_xml_tool_call(tool_call)
        elif tool_format == 'mcp_jsonl':
            return self._format_mcp_jsonl_tool_call(tool_call)
        elif tool_format == 'glm':
            return self._format_glm_tool_call(tool_call)
        else:
            # Fallback to xml
            return self._format_xml_tool_call(tool_call)

    def _format_xml_tool_call(self, tool_call: Dict[str, any]) -> str:
        """
        Format tool call in XML-like format with random tag names.

        Example outputs:
        - <function=tool_name><parameter=key>value</parameter></function>
        - <tool=tool_name><argument=key>value</argument></tool>
        - <action=tool_name><attribute=key>value</attribute></action>

        Args:
            tool_call: Dictionary with 'name' and 'parameters' keys

        Returns:
            Formatted XML-style tool call
        """
        config = self.current_config
        function_tag = config.get('function_name_tag', 'function')
        parameter_tag = config.get('parameter_name_tag', 'parameter')

        name = tool_call.get('name', '')
        parameters = tool_call.get('parameters', {})

        lines = [f"<{function_tag}={name}>"]

        for key, value in parameters.items():
            lines.append(f"<{parameter_tag}={key}>{value}</{parameter_tag}>")

        lines.append(f"</{function_tag}>")

        return '\n'.join(lines)

    def _format_mcp_jsonl_tool_call(self, tool_call: Dict[str, any]) -> str:
        """
        Format tool call in MCP JSONL format with random tag/key names.

        Example outputs:
        - <function>{"name": "...", "parameter": {...}}</function>
        - <tool>{"name": "...", "argument": {...}}</tool>
        - <action>{"name": "...", "attribute": {...}}</action>

        Args:
            tool_call: Dictionary with 'name' and 'parameters' keys

        Returns:
            Formatted MCP JSONL-style tool call
        """
        config = self.current_config
        function_tag = config.get('function_name_tag', 'function')
        parameter_tag = config.get('parameter_name_tag', 'parameter')

        name = tool_call.get('name', '')
        parameters = tool_call.get('parameters', {})

        # Create JSON structure with random parameter key name
        tool_call_json = {
            "name": name,
            parameter_tag: parameters
        }

        json_text = json.dumps(tool_call_json, ensure_ascii=False)

        return f"<{function_tag}>\n{json_text}\n</{function_tag}>"

    def _format_glm_tool_call(self, tool_call: Dict[str, any]) -> str:
        """
        Format tool call in GLM format with random tag names.

        Example outputs:
        - <tool_call>execute_bash<arg_key>command</arg_key><arg_value>ls</arg_value></tool_call>
        - <function>search<arg_key>term</arg_key><arg_value>pattern</arg_value></function>
        - <action>finish<argument>result</argument><attribute>done</attribute></action>

        Args:
            tool_call: Dictionary with 'name' and 'parameters' keys

        Returns:
            Formatted GLM-style tool call
        """
        config = self.current_config
        function_tag = config.get('function_name_tag', 'tool_call')
        # For GLM format, we use fixed arg_key/arg_value pattern but can vary the function tag

        name = tool_call.get('name', '')
        parameters = tool_call.get('parameters', {})

        lines = [f"<{function_tag}>{name}"]

        for key, value in parameters.items():
            lines.append(f"<arg_key>{key}</arg_key><arg_value>{value}</arg_value>")

        lines.append(f"</{function_tag}>")

        return '\n'.join(lines)

    def get_current_config(self) -> Dict[str, str]:
        """
        Get the current random configuration.

        Returns:
            Current configuration dictionary
        """
        return self.current_config.copy()
