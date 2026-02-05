"""Main entry point for trajectory parsing and reorganization."""

import json
import argparse
import os
from pathlib import Path
from parsers.glm_parser import GLMParser
from parsers.xml_parser import XMLParser
from parsers.other_parser import OtherParser
from reorganizers.glm_reorganizer import GLMReorganizer
from reorganizers.xml_reorganizer import XMLReorganizer
from reorganizers.other_reorganizer import OtherReorganizer


class TrajectoryProcessor:
    """Process trajectory files with parsing and reorganization."""

    def __init__(self, parser_format='glm', reorganizer_format='glm'):
        """
        Initialize the processor.

        Args:
            parser_format: Format for parsing ('glm', 'xml', or 'other')
            reorganizer_format: Format for reorganizing ('glm', 'xml', or 'other')
        """
        self.parser_format = parser_format.lower()
        self.reorganizer_format = reorganizer_format.lower()
        self.parser = self._get_parser()
        self.reorganizer = self._get_reorganizer()

    def _get_parser(self):
        """Get the appropriate parser based on parser format."""
        parsers = {
            'glm': GLMParser(),
            'xml': XMLParser(),
            'other': OtherParser()
        }
        return parsers.get(self.parser_format, GLMParser())

    def _get_reorganizer(self):
        """Get the appropriate reorganizer based on reorganizer format."""
        reorganizers = {
            'glm': GLMReorganizer(),
            'xml': XMLReorganizer(),
            'other': OtherReorganizer()
        }
        return reorganizers.get(self.reorganizer_format, GLMReorganizer())

    def process_message(self, content):
        """
        Process a single assistant message.

        Args:
            content: The assistant message content

        Returns:
            Dictionary with parsed and reorganized data
        """
        parsed = self.parser.parse(content)
        reorganized = self.reorganizer.reorganize(parsed)

        return {
            'parsed': parsed,
            'reorganized': reorganized
        }

    def process_file(self, input_path, output_path=None):
        """
        Process a trajectory file.

        Args:
            input_path: Path to input JSON file
            output_path: Path to output JSON file (optional)

        Returns:
            Processed data
        """
        with open(input_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Process each assistant message in trajectories
        for trajectory in data.get('trajectories', []):
            # Create parsed_messages with parse results
            parsed_messages = []
            for message in trajectory.get('messages', []):
                if message['role'] == 'assistant':
                    result = self.process_message(message['content'])
                    parsed_message = message.copy()
                    parsed_message['parsed'] = result['parsed']
                    parsed_messages.append(parsed_message)
                else:
                    parsed_messages.append(message)

            # Store parsed messages
            trajectory['parsed_messages'] = parsed_messages

            # Create reorganized messages
            reorganized_messages = []
            for message in parsed_messages:
                if 'parsed' in message:
                    # Reorganize assistant messages
                    reorg_result = self.reorganizer.reorganize(message['parsed'])
                    reorganized_messages.extend(reorg_result)
                else:
                    # Keep other messages as-is
                    reorganized_messages.append(message)

            # Replace original messages with reorganized ones
            trajectory['messages'] = reorganized_messages

        # Save to output file if specified
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

        return data

    def process_files(self, input_path, output_dir=None):
        """
        Process a file or directory of trajectory files.

        Args:
            input_path: Path to input JSON file or directory
            output_dir: Directory for output files (optional)

        Returns:
            List of processed file results with statistics
        """
        input_path = Path(input_path)

        # Determine if input is file or directory
        if input_path.is_file():
            # Single file
            files = [input_path]
        elif input_path.is_dir():
            # Directory - find all JSON files
            files = sorted(input_path.glob('*.json'))
            if not files:
                print(f"Warning: No JSON files found in {input_path}")
                return []
        else:
            raise ValueError(f"Invalid path: {input_path}")

        results = []

        for file_path in files:
            # Determine output path
            if output_dir:
                output_dir_path = Path(output_dir)
                output_dir_path.mkdir(parents=True, exist_ok=True)
                output_file = output_dir_path / file_path.name
            else:
                output_file = None

            print(f"Processing: {file_path}")

            try:
                result = self.process_file(str(file_path), str(output_file) if output_file else None)
                results.append({
                    'input': str(file_path),
                    'output': str(output_file) if output_file else None,
                    'success': True,
                    'data': result
                })

                if output_file:
                    print(f"  → Saved to: {output_file}")
                else:
                    print(f"  ✓ Processed (not saved)")

            except Exception as e:
                print(f"  ✗ Error: {e}")
                results.append({
                    'input': str(file_path),
                    'output': str(output_file) if output_file else None,
                    'success': False,
                    'error': str(e)
                })

        return results


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Parse and reorganize trajectory assistant responses. Supports both files and directories.'
    )
    parser.add_argument(
        'input',
        type=str,
        help='Input trajectory JSON file or directory containing JSON files'
    )
    parser.add_argument(
        '-o', '--output',
        type=str,
        help='Output file (for single file) or output directory (for directory input)'
    )
    parser.add_argument(
        '-pf', '--parser-format',
        type=str,
        choices=['glm', 'xml', 'other'],
        default='glm',
        help='Parser format (default: glm)'
    )
    parser.add_argument(
        '-rf', '--reorganizer-format',
        type=str,
        choices=['glm', 'xml', 'other'],
        default='glm',
        help='Reorganizer format (default: glm)'
    )

    args = parser.parse_args()

    processor = TrajectoryProcessor(
        parser_format=args.parser_format,
        reorganizer_format=args.reorganizer_format
    )

    input_path = Path(args.input)

    print(f"Input: {args.input}")
    print(f"  Parser: {args.parser_format.upper()}")
    print(f"  Reorganizer: {args.reorganizer_format.upper()}")
    print()

    # Process files
    if input_path.is_file():
        # Single file mode
        print("Mode: Single file")
        result = processor.process_file(args.input, args.output)
        print(f"Processed {len(result.get('trajectories', []))} trajectories")

        if args.output:
            print(f"Results saved to {args.output}")
        else:
            print("No output file specified, results not saved")

    elif input_path.is_dir():
        # Directory mode
        print(f"Mode: Directory (processing all .json files)")
        results = processor.process_files(args.input, args.output)

        # Print summary
        success_count = sum(1 for r in results if r['success'])
        total_count = len(results)

        print()
        print("=" * 60)
        print(f"Summary: {success_count}/{total_count} files processed successfully")

        if success_count < total_count:
            print("\nFailed files:")
            for r in results:
                if not r['success']:
                    print(f"  - {r['input']}: {r['error']}")

        if args.output:
            print(f"\nResults saved to directory: {args.output}")
        else:
            print("\nNo output directory specified, results not saved")

    else:
        print(f"Error: '{args.input}' is neither a file nor a directory")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
