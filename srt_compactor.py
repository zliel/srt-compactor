#!/usr/bin/env python3
"""
SRT Compactor - Merge subtitle lines that are close in time for better flashcard mining.

Usage:
    python srt_compactor.py input.srt [--output output.srt] [--threshold 1.0] [--max-chars 80]
"""

__version__ = "0.1.0"

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Subtitle:
    index: int
    start_time: str
    end_time: str
    text: str
    start_ms: int
    end_ms: int


def strip_html_tags(text: str) -> str:
    """Remove HTML-like tags such as <i>, <b>, <font>, etc."""
    return re.sub(r"<[^>]+>", "", text)


def fix_hyphenation(text: str) -> str:
    """Rejoin words broken across lines by hyphen (e.g., 'incom-\nplete' → 'incomplete')."""
    return re.sub(r"-\s*\n", "", text)


def strip_formatting_codes(text: str) -> str:
    """Remove ASS/SSA formatting codes like \\N, \\n, {pos(...)}, {an8}."""
    text = re.sub(r"\\[Nn]", " ", text)
    text = re.sub(r"\{[^}]+\}", "", text)
    return text


def remove_line_breaks(text: str) -> str:
    """Replace all line breaks with spaces."""
    return text.replace("\r\n", " ").replace("\n", " ").replace("\r", " ")


def normalize_whitespace(text: str) -> str:
    """Collapse multiple spaces, trim edges, and fix ellipsis spacing."""
    text = re.sub(r" {2,}", " ", text)
    text = re.sub(r" \.{3}", "...", text)
    return text.strip()


def clean_text(text: str) -> str:
    """Apply all cleaning operations in the correct pipeline order."""
    text = strip_html_tags(text)
    text = fix_hyphenation(text)
    text = strip_formatting_codes(text)
    text = remove_line_breaks(text)
    text = normalize_whitespace(text)
    return text


def parse_time(time_str: str) -> int:
    """Parse SRT time format (HH:MM:SS,mmm) to milliseconds."""
    match = re.match(r"(\d{2}):(\d{2}):(\d{2}),(\d{3})", time_str)
    if not match:
        raise ValueError(f"Invalid time format: {time_str}")
    hours, minutes, seconds, ms = map(int, match.groups())
    return hours * 3600000 + minutes * 60000 + seconds * 1000 + ms


def format_time(ms: int) -> str:
    """Format milliseconds to SRT time format (HH:MM:SS,mmm)."""
    hours = ms // 3600000
    ms %= 3600000
    minutes = ms // 60000
    ms %= 60000
    seconds = ms // 1000
    milliseconds = ms % 1000
    return f"{hours:02}:{minutes:02}:{seconds:02},{milliseconds:03}"


def is_all_caps(text: str) -> bool:
    """Check if text is primarily all-caps (with some exceptions for proper nouns)."""
    alpha_chars = [c for c in text if c.isalpha()]
    if not alpha_chars:
        return False
    caps_ratio = sum(1 for c in alpha_chars if c.isupper()) / len(alpha_chars)
    return caps_ratio > 0.8


def normalize_caps(text: str) -> str:
    """Convert all-caps text to sentence case."""
    if is_all_caps(text):
        return text.capitalize()
    return text


def strip_lead_in(text: str) -> str:
    """Strip leading '>>' characters from text."""
    result = text.lstrip(">")
    result = result.lstrip(" ")
    return result


def parse_srt(content: str) -> list[Subtitle]:
    """Parse SRT content into a list of Subtitle objects."""
    content = content.lstrip("\ufeff")
    subtitles = []
    blocks = re.split(r"\n\s*\n", content.strip())

    for block in blocks:
        block = block.strip()
        if not block:
            continue

        lines = block.split("\n")
        if len(lines) < 3:
            continue

        try:
            index = int(lines[0].strip())
            time_line = lines[1].strip()
            start_str, end_str = time_line.split(" --> ")
            text = "\n".join(lines[2:])
            text = normalize_caps(text)
            text = strip_lead_in(text)
            text = clean_text(text)

            subtitles.append(
                Subtitle(
                    index=index,
                    start_time=start_str,
                    end_time=end_str,
                    text=text,
                    start_ms=parse_time(start_str),
                    end_ms=parse_time(end_str),
                )
            )
        except (ValueError, IndexError):
            print(
                f"Warning: Skipping malformed subtitle block at index near '{lines[0].strip() if lines else '?'}'",
                file=sys.stderr,
            )
            continue

    return subtitles


def should_capitalize_after(punctuation: str) -> bool:
    """Return True if the next letter should be capitalized after this punctuation."""
    return punctuation in (".", "?", "!")


def merge_subtitles(
    subtitles: list[Subtitle], threshold_ms: int = 1000, max_chars: int = 80
) -> list[Subtitle]:
    """Merge subtitles that are close in time and within character limit."""
    if not subtitles:
        return []

    merged = []
    current = subtitles[0]

    for next_sub in subtitles[1:]:
        gap = next_sub.start_ms - current.end_ms

        if gap <= threshold_ms:
            candidate_text = current.text + " " + next_sub.text

            if len(candidate_text) <= max_chars:
                merged_text = merge_text_with_punctuation(current.text, next_sub.text)

                current = Subtitle(
                    index=current.index,
                    start_time=current.start_time,
                    end_time=next_sub.end_time,
                    text=merged_text,
                    start_ms=current.start_ms,
                    end_ms=next_sub.end_ms,
                )
                continue

        merged.append(current)
        current = next_sub

    merged.append(current)

    reindex_subtitles(merged)
    return merged


PUNCTUATION = ".!?,;:"


def get_last_punctuation(text: str) -> str:
    """Get the last punctuation character from text."""
    for char in reversed(text):
        if char in PUNCTUATION:
            return char
    return ""


def merge_text_with_punctuation(text1: str, text2: str) -> str:
    """Merge two subtitle texts with smart punctuation handling."""
    text1 = text1.strip()
    text2 = text2.strip()

    if not text1:
        return clean_text(normalize_caps(text2))
    if not text2:
        return clean_text(normalize_caps(text1))

    text2 = normalize_caps(text2)
    last_punct = get_last_punctuation(text1)

    if should_capitalize_after(last_punct):
        text2 = text2[0].upper() + text2[1:] if len(text2) > 0 else text2
    elif last_punct == ",":
        text2 = text2[0].lower() + text2[1:] if len(text2) > 0 else text2

    return clean_text(f"{text1} {text2}")


def reindex_subtitles(subtitles: list[Subtitle]) -> None:
    """Reindex subtitles starting from 1."""
    for i, sub in enumerate(subtitles):
        sub.index = i + 1


def write_srt(subtitles: list[Subtitle]) -> str:
    """Write subtitles back to SRT format."""
    lines = []

    for sub in subtitles:
        lines.append(str(sub.index))
        lines.append(f"{sub.start_time} --> {sub.end_time}")
        lines.append(sub.text)
        lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Merge close subtitle lines for flashcard mining"
    )
    parser.add_argument(
        "--version", action="version", version=f"SRT Compactor v{__version__}"
    )
    parser.add_argument("input", help="Input SRT file (use '-' for stdin)")
    parser.add_argument(
        "-o", "--output", help="Output SRT file (default: input_compacted.srt)"
    )
    parser.add_argument(
        "-t",
        "--threshold",
        type=float,
        default=1.0,
        help="Time threshold in seconds (default: 1.0)",
    )
    parser.add_argument(
        "-c",
        "--max-chars",
        type=int,
        default=80,
        help="Maximum characters in merged subtitle (default: 80)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show statistics without writing output file",
    )

    args = parser.parse_args()

    if args.input == "-":
        content = sys.stdin.buffer.read().decode("utf-8-sig")
        input_path = None
    else:
        input_path = Path(args.input)
        if not input_path.exists():
            print(f"Error: File not found: {input_path}", file=sys.stderr)
            sys.exit(1)
        content = input_path.read_text(encoding="utf-8-sig")

    if args.output:
        output_path = Path(args.output)
    elif args.input == "-":
        output_path = None  # Will write to stdout
    else:
        output_path = Path(args.input).with_name(
            f"{Path(args.input).stem}_compacted.srt"
        )

    subtitles = parse_srt(content)

    merged = merge_subtitles(
        subtitles, threshold_ms=int(args.threshold * 1000), max_chars=args.max_chars
    )

    if args.dry_run:
        reductions = (
            ((len(subtitles) - len(merged)) / len(subtitles) * 100) if subtitles else 0
        )
        print(f"Input subtitles: {len(subtitles)}")
        print(f"Output subtitles: {len(merged)}")
        print(
            f"Reduction: {len(subtitles) - len(merged)} subtitles ({reductions:.1f}%)"
        )
        print(f"Threshold: {args.threshold}s, Max chars: {args.max_chars}")
        return

    if output_path:
        output_path.write_text(write_srt(merged), encoding="utf-8")
    else:
        sys.stdout.write(write_srt(merged))

    print(f"Processed {len(subtitles)} subtitles -> {len(merged)} merged subtitles")
    print(f"Output written to: {output_path}")


if __name__ == "__main__":
    main()
