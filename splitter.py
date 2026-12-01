import os
import re
import wave
import sys


# ==========================================
# Configuration
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

INPUT_FILE = os.path.join(BASE_DIR, "split.wav")
TRACK_FILE = os.path.join(BASE_DIR, "split.txt")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")


# ==========================================
# Time Conversion
# ==========================================

def time_to_seconds(time_str):

    parts = list(map(int, time_str.split(":")))

    if len(parts) == 2:
        minutes, seconds = parts
        return minutes * 60 + seconds

    if len(parts) == 3:
        hours, minutes, seconds = parts
        return hours * 3600 + minutes * 60 + seconds

    raise ValueError(f"Invalid time format: {time_str}")


# ==========================================
# Load Track Information
# ==========================================

def load_tracks(filename):

    tracks = []

    with open(filename, "r", encoding="utf-8-sig") as f:

        for line_number, line in enumerate(f, 1):

            line = line.strip()

            if not line:
                continue

            if line.lower().startswith("tracks:"):
                continue

            match = re.match(
                r"^(\d{1,2}:\d{2}(?::\d{2})?)\s+(\S+)\s+(.+)$",
                line
            )

            if not match:
                raise ValueError(
                    f"Invalid format at line {line_number} "
                    f"in split.txt:\n{line}"
                )

            timestamp, track_number, title = match.groups()

            tracks.append({
                "time": time_to_seconds(timestamp),
                "number": track_number,
                "title": title.strip()
            })

    if not tracks:
        raise ValueError("No track information found.")

    if tracks[0]["time"] != 0:
        raise ValueError("The first track must start at 00:00.")

    for i in range(1, len(tracks)):

        if tracks[i]["time"] <= tracks[i - 1]["time"]:
            raise ValueError(
                "Track start times must be in ascending order."
            )

    return tracks


# ==========================================
# Sanitize Filename
# ==========================================

def safe_filename(name):

    return re.sub(
        r'[\\/:*?"<>|]',
        "_",
        name
    ).strip()


# ==========================================
# WAV Track Splitter
# ==========================================

def split_wav():

    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(
            f"Source file not found: {INPUT_FILE}"
        )

    if not os.path.exists(TRACK_FILE):
        raise FileNotFoundError(
            f"Track information file not found: {TRACK_FILE}"
        )

    tracks = load_tracks(TRACK_FILE)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print()
    print("=" * 60)
    print("WAV TRACK SPLITTER")
    print("=" * 60)

    with wave.open(INPUT_FILE, "rb") as source:

        if source.getcomptype() != "NONE":
            raise ValueError("Only uncompressed PCM WAV files are supported.")

        params = source.getparams()

        sample_rate = params.framerate
        total_frames = params.nframes
        total_seconds = total_frames / sample_rate

        print(f"Source file: {INPUT_FILE}")
        print(f"Duration: {total_seconds / 60:.2f} minutes")
        print(f"Sample rate: {sample_rate} Hz")
        print(f"Channels: {params.nchannels}")
        print(f"Total tracks: {len(tracks)}")
        print("-" * 60)

        # Validate track timestamps
        for track in tracks:

            if track["time"] >= total_seconds:
                raise ValueError(
                    f"Track start time exceeds source duration: "
                    f"{track['number']} {track['title']}"
                )

        # Split each track
        for i, track in enumerate(tracks):

            start_frame = int(
                track["time"] * sample_rate
            )

            if i + 1 < len(tracks):

                end_frame = int(
                    tracks[i + 1]["time"] * sample_rate
                )

            else:
                end_frame = total_frames

            frame_count = end_frame - start_frame

            # Output filename: 01 Title.wav
            filename = safe_filename(
                f"{track['number']} {track['title']}.wav"
            )

            output_file = os.path.join(
                OUTPUT_DIR,
                filename
            )

            source.setpos(start_frame)

            bytes_per_frame = (
                params.nchannels * params.sampwidth
            )

            with wave.open(output_file, "wb") as output:

                output.setparams(params)

                remaining = frame_count

                while remaining > 0:

                    chunk_size = min(65536, remaining)

                    audio_data = source.readframes(chunk_size)

                    if not audio_data:
                        break

                    output.writeframesraw(audio_data)

                    written_frames = (
                        len(audio_data) // bytes_per_frame
                    )

                    remaining -= written_frames

            duration = frame_count / sample_rate

            print(
                f"[{i + 1:02d}/{len(tracks):02d}] "
                f"{filename} "
                f"({duration / 60:.2f} min)"
            )

    print("-" * 60)
    print("All tracks have been successfully split!")
    print(f"Output directory: {OUTPUT_DIR}")
    print("=" * 60)


# ==========================================
# Main
# ==========================================

if __name__ == "__main__":

    try:
        split_wav()

    except Exception as e:

        print()
        print("[ERROR]", e)
        sys.exit(1)
