"""Test script for parsers and reorganizers."""

import json
from parsers.glm_parser import GLMParser
from parsers.xml_parser import XMLParser
from parsers.other_parser import OtherParser
from reorganizers.glm_reorganizer import GLMReorganizer
from reorganizers.xml_reorganizer import XMLReorganizer
from reorganizers.other_reorganizer import OtherReorganizer


def test_glm_format():
    """Test GLM format parser and reorganizer."""
    print("=" * 60)
    print("Testing GLM Format")
    print("=" * 60)

    # Sample GLM format content
    glm_content = """<think>Let me start by exploring the repository structure to understand the codebase and locate the relevant files related to the PTweensCommand issue.

The issue describes:
1. PTweensCommand raises a TypeError when accessing command-line arguments
2. The problem occurs when `config_vars` argument is not provided
3. The command tries to access arguments as if they were a list (using `self.args[0]`) but they are actually a `Namespace` object
4. The error message is: `'Namespace' object is not subscriptable`

I need to:
1. Find the PTweensCommand class
2. Understand how it's implemented
3. Locate where it's trying to access `self.args[0]`
4. Fix the issue by properly accessing the config_uri from the Namespace object
5. Test the fix

Let me start exploring the codebase.</think>I'll help you resolve this issue with the PTweensCommand. Let's start by exploring the codebase to understand the problem.<tool_call>execute_bash<arg_key>command</arg_key><arg_value>find /testbed -type f -name "*.py" | head -20</arg_value></tool_call>"""

    parser = GLMParser()
    parsed = parser.parse(glm_content)

    print("\nParsed Result:")
    print(f"Thinking: {parsed['thinking'][:100]}..." if parsed['thinking'] else "Thinking: None")
    print(f"Number of tool calls: {len(parsed['tool_calls'])}")
    breakpoint()
    if parsed['tool_calls']:
        print("\nTool Calls:")
        for i, call in enumerate(parsed['tool_calls'], 1):
            print(f"  {i}. {call['name']}")
            print(f"     Parameters: {call['parameters']}")

    # Test reorganizer
    reorganizer = GLMReorganizer()
    messages = reorganizer.reorganize(parsed)

    print(f"\nReorganized Messages: {len(messages)}")
    for i, msg in enumerate(messages, 1):
        print(f"\nMessage {i}:")
        print(f"  Role: {msg['role']}")
        print(f"  Content preview: {msg['content'][:150]}...")


def test_xml_format():
    """Test XML format parser and reorganizer."""
    print("\n" + "=" * 60)
    print("Testing XML Format")
    print("=" * 60)

    # Sample XML format content
    xml_content = """<think>
I'll help you implement the necessary changes to fix the DatetimeIndex construction issue with NaN coercion. Let's start by following the structured approach you've outlined.

## Step 1: Explore the codebase to understand the relevant code
</think>

<function=execute_bash>
<parameter=command>find /testbed -type f -name "*.py" | grep -E "(datetime|index)" | head -20</parameter>
</function>"""

    parser = XMLParser()
    parsed = parser.parse(xml_content)

    print("\nParsed Result:")
    print(f"Thinking: {parsed['thinking'][:100]}..." if parsed['thinking'] else "Thinking: None")
    print(f"Number of tool calls: {len(parsed['tool_calls'])}")

    if parsed['tool_calls']:
        print("\nTool Calls:")
        for i, call in enumerate(parsed['tool_calls'], 1):
            print(f"  {i}. {call['name']}")
            print(f"     Parameters: {call['parameters']}")

    # Test reorganizer
    reorganizer = XMLReorganizer()
    messages = reorganizer.reorganize(parsed)

    print(f"\nReorganized Messages: {len(messages)}")
    for i, msg in enumerate(messages, 1):
        print(f"\nMessage {i}:")
        print(f"  Role: {msg['role']}")
        print(f"  Content preview: {msg['content'][:150]}...")


def test_with_real_data():
    """Test with actual data from files."""
    print("\n" + "=" * 60)
    print("Testing with Real Data Files")
    print("=" * 60)

    # Test GLM format
    try:
        with open('data/glm47/0a00e158-bfff-47ab-9dfb-32e3c0cb4d50_0.json', 'r') as f:
            glm_data = json.load(f)

        print("\nGLM Format File:")
        print(f"  ID: {glm_data['id']}")
        print(f"  Correct: {glm_data['is_correct']}")

        # Parse first assistant message
        messages = glm_data['trajectories'][0]['messages']
        for msg in messages:
            if msg['role'] == 'assistant':
                parser = GLMParser()
                parsed = parser.parse(msg['content'])
                print(f"\n  First assistant message:")
                print(f"    Has thinking: {parsed['thinking'] is not None}")
                print(f"    Tool calls: {len(parsed['tool_calls'])}")
                break
    except Exception as e:
        print(f"  Error loading GLM data: {e}")

    # Test XML format
    try:
        with open('data/xml/0a1bb3af-a976-4b94-a332-445f058ea08d_0.json', 'r') as f:
            xml_data = json.load(f)

        print("\nXML Format File:")
        print(f"  ID: {xml_data['id']}")
        print(f"  Correct: {xml_data['is_correct']}")

        # Parse first assistant message
        messages = xml_data['trajectories'][0]['messages']
        for msg in messages:
            if msg['role'] == 'assistant':
                parser = XMLParser()
                parsed = parser.parse(msg['content'])
                print(f"\n  First assistant message:")
                print(f"    Has thinking: {parsed['thinking'] is not None}")
                print(f"    Tool calls: {len(parsed['tool_calls'])}")
                break
    except Exception as e:
        print(f"  Error loading XML data: {e}")


if __name__ == "__main__":
    test_glm_format()
    test_xml_format()
    test_with_real_data()

    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)
