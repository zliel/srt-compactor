# SRT Compactor

Python script that merges subtitle lines that are close in time, with sentences split by punctuation, for better flashcard mining.

## Installation

```bash
pip install -e .
```

## Usage

```bash
python srt_compactor.py input.srt
```

Options:

- `-o, --output` - Output file (default: input_compacted.srt)
- `-t, --threshold` - Time threshold in seconds (default: 1.0)
- `-c, --max-chars` - Maximum characters in merged subtitle (default: 80)

## Example

```bash
python srt_compactor.py video.srt -t 1.5 -c 100
```

