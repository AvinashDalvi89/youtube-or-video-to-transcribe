#!/usr/bin/env python3
"""Command-line interface for video transcription."""

import argparse
import sys
import io

# Ensure UTF-8 output for non-ASCII languages (Marathi, Hindi, etc.)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from transcriber import transcribe
from transcriber.whisper_transcribe import list_supported_languages, WHISPER_MODELS


def print_progress(message: str) -> None:
    """Print progress message to stderr."""
    print(f"[*] {message}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(
        description='Transcribe videos from YouTube URLs or local files.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py "https://youtube.com/watch?v=VIDEO_ID"
  python cli.py /path/to/video.mp4
  python cli.py "https://youtube.com/watch?v=VIDEO_ID" --language mr
  python cli.py video.mp4 --output transcript.txt --timestamps
  python cli.py "https://youtube.com/watch?v=VIDEO_ID" --force-whisper --model medium
        """
    )

    parser.add_argument(
        'input',
        help='YouTube URL or path to local video/audio file'
    )

    parser.add_argument(
        '-l', '--language',
        help='Language code (e.g., "mr" for Marathi, "en" for English). Auto-detect if not specified.'
    )

    parser.add_argument(
        '-o', '--output',
        help='Output file path. Prints to stdout if not specified.'
    )

    parser.add_argument(
        '-m', '--model',
        choices=WHISPER_MODELS,
        default='base',
        help='Whisper model to use (default: base). Larger models are more accurate but slower.'
    )

    parser.add_argument(
        '--force-whisper',
        action='store_true',
        help='Skip YouTube captions and always use Whisper for transcription.'
    )

    parser.add_argument(
        '-t', '--timestamps',
        action='store_true',
        help='Include timestamps in the output.'
    )

    parser.add_argument(
        '--list-languages',
        action='store_true',
        help='List supported language codes and exit.'
    )

    parser.add_argument(
        '-q', '--quiet',
        action='store_true',
        help='Suppress progress messages.'
    )

    args = parser.parse_args()

    # Handle --list-languages
    if args.list_languages:
        print("Supported languages:")
        for code, name in sorted(list_supported_languages().items()):
            print(f"  {code}: {name}")
        return 0

    # Set up progress callback
    progress_callback = None if args.quiet else print_progress

    try:
        # Run transcription
        result = transcribe(
            args.input,
            language=args.language,
            force_whisper=args.force_whisper,
            whisper_model=args.model,
            with_timestamps=args.timestamps,
            progress_callback=progress_callback,
        )

        # Format output
        if args.timestamps and result.segments:
            output_text = result.format_with_timestamps()
        else:
            output_text = result.text

        # Add metadata header
        header_lines = [
            f"# Title: {result.title}" if result.title else None,
            f"# Language: {result.language}",
            f"# Source: {result.source}",
            "",
        ]
        header = '\n'.join(line for line in header_lines if line is not None)
        full_output = header + output_text

        # Write output
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(full_output)
            if not args.quiet:
                print(f"\n[*] Transcription saved to: {args.output}", file=sys.stderr)
        else:
            print(full_output)

        return 0

    except KeyboardInterrupt:
        print("\n[!] Cancelled by user.", file=sys.stderr)
        return 130

    except Exception as e:
        print(f"\n[!] Error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
