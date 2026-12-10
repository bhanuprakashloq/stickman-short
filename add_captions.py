#!/usr/bin/env python3
"""
Burn captions into the rendered video using FFmpeg.
Generates an SRT file and overlays it with styling.
"""

import json
import subprocess
import os

def generate_srt(captions, output_path="captions.srt"):
    """Generate SRT subtitle file from caption data."""
    srt_content = []
    for i, cap in enumerate(captions, 1):
        start = format_srt_time(cap['start'])
        end = format_srt_time(cap['end'])
        text = cap['text'].replace('\n', ' ')
        srt_content.append(f"{i}\n{start} --> {end}\n{text}\n")

    with open(output_path, 'w') as f:
        f.write('\n'.join(srt_content))
    print(f"Generated {output_path}")

def format_srt_time(seconds):
    """Convert seconds to SRT time format HH:MM:SS,mmm"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

def burn_captions(input_video, srt_file, output_video, font_size=48, font_color="white", outline_color="black", outline_width=2):
    """Burn SRT captions into video using FFmpeg."""
    # Position at 70% height (vertical video)
    # Font styling for Shorts: heavy geometric sans, outlined
    vf = (
        f"subtitles={srt_file}:force_style="
        f"'FontName=Impact,"
        f"FontSize={font_size},"
        f"PrimaryColour=&H{hex(int(font_color[1:], 16))[2:].upper()}00,"
        f"OutlineColour=&H{hex(int(outline_color[1:], 16))[2:].upper()}00,"
        f"Outline={outline_width},"
        f"Shadow=1,"
        f"MarginV=576,"
        f"Alignment=2'"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", input_video,
        "-vf", vf,
        "-c:a", "copy",
        output_video
    ]

    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error: {result.stderr}")
        return False
    print(f"Created {output_video}")
    return True

def main():
    # Load caption data from story_enhanced.js CAPTIONS array
    # For now, use the hardcoded data
    captions = [
        {"text": "A tiny door hid", "start": 0.20, "end": 1.50},
        {"text": "at the roots", "start": 1.50, "end": 2.50},
        {"text": "of the world's oldest tree", "start": 2.50, "end": 2.95},
        {"text": "One small stick figure found it", "start": 3.98, "end": 5.75},
        {"text": "backpack bouncing with each step", "start": 6.07, "end": 7.68},
        {"text": "The door was locked tight", "start": 8.79, "end": 10.07},
        {"text": "no keyhole", "start": 10.31, "end": 11.03},
        {"text": "no handle", "start": 11.28, "end": 11.91},
        {"text": "nothing", "start": 12.16, "end": 12.58},
        {"text": "They pushed and pulled", "start": 13.60, "end": 15.00},
        {"text": "and whispered please", "start": 15.00, "end": 15.68},
        {"text": "but the wood held fast", "start": 15.97, "end": 17.18},
        {"text": "A squirrel tried its claws", "start": 18.16, "end": 19.70},
        {"text": "a bird pecked", "start": 19.89, "end": 20.68},
        {"text": "wind sang through leaves", "start": 20.95, "end": 22.33},
        {"text": "Then the figure saw it", "start": 23.30, "end": 24.45},
        {"text": "no keyhole outside", "start": 24.73, "end": 26.03},
        {"text": "only a knob within", "start": 26.27, "end": 27.32},
        {"text": "They knocked once", "start": 28.32, "end": 29.21},
        {"text": "softly", "start": 29.36, "end": 29.96},
        {"text": "and the door swung inward", "start": 30.25, "end": 31.50},
        {"text": "on silent hinges", "start": 31.50, "end": 32.57},
        {"text": "Inside waited not a room", "start": 33.55, "end": 35.04},
        {"text": "but a mirror showing", "start": 35.34, "end": 36.20},
        {"text": "every tomorrow", "start": 36.20, "end": 37.05},
        {"text": "The figure smiled", "start": 38.06, "end": 39.07},
        {"text": "walked on", "start": 39.29, "end": 39.88},
        {"text": "leaving the door", "start": 40.10, "end": 41.00},
        {"text": "for the next seeker", "start": 41.00, "end": 41.73},
    ]

    generate_srt(captions, "captions.srt")

    # Burn into video
    input_vid = "out/stickman-short.mp4"
    output_vid = "out/stickman-short-captioned.mp4"

    if os.path.exists(input_vid):
        burn_captions(input_vid, "captions.srt", output_vid)
    else:
        print(f"Input video not found: {input_vid}")
        print("Render the video first, then run this script.")

if __name__ == "__main__":
    main()