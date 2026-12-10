#!/usr/bin/env python3
"""
Export the stickman short in multiple formats for different platforms.
"""

import subprocess
import os

def run_cmd(cmd, cwd=None):
    print(f"$ {cmd}")
    result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr)
    return result

def export_formats(project_dir="."):
    os.chdir(project_dir)

    input_frames = "f%04d.jpg"
    audio_file = "mix_raw_enhanced.wav" if os.path.exists("mix_raw_enhanced.wav") else "mix_raw.wav"
    output_dir = "out"
    os.makedirs(output_dir, exist_ok=True)

    base_name = "stickman-short"

    print("=" * 60)
    print("EXPORTING MULTIPLE FORMATS")
    print("=" * 60)

    # 1. High Quality MP4 (Instagram Reels, YouTube Shorts, TikTok)
    print("\n📱 1. High Quality MP4 (1080x1920) - Primary")
    run_cmd(f"""ffmpeg -y -framerate 30 -i {input_frames} -i {audio_file} \
        -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p \
        -c:a aac -b:a 128k -af "loudnorm=I=-14:TP=-1:LRA=11" \
        -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2" \
        -shortest {output_dir}/{base_name}_hq.mp4""")

    # 2. Mobile Optimized MP4 (Smaller file, faster upload)
    print("\n📲 2. Mobile Optimized MP4 (720x1280) - Fast Upload")
    run_cmd(f"""ffmpeg -y -framerate 30 -i {input_frames} -i {audio_file} \
        -c:v libx264 -preset fast -crf 22 -pix_fmt yuv420p \
        -c:a aac -b:a 96k -af "loudnorm=I=-14:TP=-1:LRA=11" \
        -vf "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2" \
        -shortest {output_dir}/{base_name}_mobile.mp4""")

    # 3. WebM for Web (Transparency support, better compression)
    print("\n🌐 3. WebM VP9 (1080x1920) - Web Embed")
    run_cmd(f"""ffmpeg -y -framerate 30 -i {input_frames} -i {audio_file} \
        -c:v libvpx-vp9 -crf 25 -b:v 1.5M -pix_fmt yuva420p \
        -c:a libopus -b:a 96k -af "loudnorm=I=-14:TP=-1:LRA=11" \
        -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2" \
        -shortest {output_dir}/{base_name}.webm""")

    # 4. GIF Preview (First 5 seconds, no audio)
    print("\n🎞️ 4. GIF Preview (480x854, 5s) - Social Preview")
    run_cmd(f"""ffmpeg -y -framerate 30 -t 5 -i {input_frames} \
        -vf "scale=480:854:force_original_aspect_ratio=decrease,pad=480:854:(ow-iw)/2:(oh-ih)/2,fps=15,palettegen" \
        palette.png""")
    run_cmd(f"""ffmpeg -y -framerate 30 -t 5 -i {input_frames} -i palette.png \
        -lavfi "scale=480:854:force_original_aspect_ratio=decrease,pad=480:854:(ow-iw)/2:(oh-ih)/2,fps=15 [x]; [x][1:v] paletteuse" \
        {output_dir}/{base_name}_preview.gif""")

    # 5. Square Format (1:1 for Instagram Feed)
    print("\n📷 5. Square Format (1080x1080) - Instagram Feed")
    run_cmd(f"""ffmpeg -y -framerate 30 -i {input_frames} -i {audio_file} \
        -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p \
        -c:a aac -b:a 128k -af "loudnorm=I=-14:TP=-1:LRA=11" \
        -vf "scale=1080:1080:force_original_aspect_ratio=decrease,pad=1080:1080:(ow-iw)/2:(oh-ih)/2:color=black" \
        -shortest {output_dir}/{base_name}_square.mp4""")

    # 6. 4K Upscaled (for future-proofing)
    print("\n🖥️ 6. 4K Upscaled (2160x3840) - Archive Quality")
    run_cmd(f"""ffmpeg -y -framerate 30 -i {input_frames} -i {audio_file} \
        -c:v libx264 -preset veryslow -crf 15 -pix_fmt yuv420p \
        -c:a aac -b:a 192k -af "loudnorm=I=-14:TP=-1:LRA=11" \
        -vf "scale=2160:3840:flags=lanczos" \
        -shortest {output_dir}/{base_name}_4k.mp4""")

    # 7. Vertical Video with Captions Burned In
    if os.path.exists("captions.srt"):
        print("\n📝 7. Captioned Version (1080x1920) - Accessibility")
        run_cmd(f"""ffmpeg -y -framerate 30 -i {input_frames} -i {audio_file} \
            -vf "subtitles=captions.srt:force_style='FontName=Impact,FontSize=48,PrimaryColour=&HFFFFFF00,OutlineColour=&H00000000,Outline=2,Shadow=1,MarginV=576,Alignment=2'" \
            -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p \
            -c:a aac -b:a 128k -af "loudnorm=I=-14:TP=-1:LRA=11" \
            -shortest {output_dir}/{base_name}_captioned.mp4""")

    # 8. Audio Only (Podcast/Background)
    print("\n🎵 8. Audio Only (M4A) - Podcast/Background")
    run_cmd(f"""ffmpeg -y -i {audio_file} \
        -af "loudnorm=I=-16:TP=-1:LRA=11" \
        -c:a aac -b:a 128k \
        {output_dir}/{base_name}_audio.m4a""")

    # Summary
    print("\n" + "=" * 60)
    print("EXPORT COMPLETE - Files in out/:")
    print("=" * 60)
    for f in sorted(os.listdir(output_dir)):
        if f.startswith(base_name):
            size = os.path.getsize(os.path.join(output_dir, f)) / (1024*1024)
            print(f"  {f:35s} {size:6.1f} MB")

if __name__ == "__main__":
    export_formats()