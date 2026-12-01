# WAV Track Splitter

A simple Python tool to split a single WAV file into multiple tracks using timestamps.

## Features

- Split WAV files using track timestamps
- Automatic track filename generation
- Preserve original audio quality and format
- Support mono and stereo WAV files
- No external Python dependencies

## Requirements

- Python 3.x
- Uncompressed PCM WAV file

## Installation

No additional packages are required.

Clone the repository:

bash

```bash
git clone https://github.com/MarvinHongX/wav-splitter.git
cd wav-splitter
```

## Usage

Place the following files in the project folder:

text

```text
wav-splitter/
├── splitter.py
├── split.wav
└── split.txt
```

### Track Information Format

Create `split.txt` with timestamps, track numbers, and titles.

text

```text
00:00 01 Intro
03:25 02 First Song
07:42 03 Second Song
```

Supported timestamp formats:

- `MM:SS`
- `HH:MM:SS`

### Run

bash

```bash
python splitter.py
```

Split tracks will be automatically saved in the `output` folder.

## Output Example

text

```text
output/
├── 01 Intro.wav
├── 02 First Song.wav
└── 03 Second Song.wav
```