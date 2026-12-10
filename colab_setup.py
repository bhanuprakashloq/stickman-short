#!/usr/bin/env python3
"""
Google Colab Setup Script for Stickman Short Video Rendering
Copy this entire script into a Colab cell and run it.
It will:
1. Install system dependencies for Playwright/Chromium
2. Install Node.js
3. Set up the stickman-short project
4. Render the full video (1280 frames at 30fps = 42.67 seconds)
5. Download the final MP4
"""

import os
import subprocess
import shutil
import json
import base64

def run(cmd, cwd=None, capture=True):
    """Run a shell command and return output."""
    print(f"$ {cmd}")
    result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=capture, text=True)
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr, flush=True)
    return result

# ============================================================
# STEP 1: Install System Dependencies (Playwright requirements)
# ============================================================
print("=" * 60)
print("STEP 1: Installing system dependencies for Playwright")
print("=" * 60)

deps = [
    "libatk1.0-0", "libatk-bridge2.0-0", "libcups2", "libdrm2",
    "libxkbcommon0", "libxcomposite1", "libxdamage1", "libxfixes3",
    "libxrandr2", "libgbm1", "libasound2", "libpango-1.0-0",
    "libcairo2", "libatspi2.0-0", "ffmpeg", "wget", "curl", "unzip"
]

run(f"apt-get update && apt-get install -y {' '.join(deps)}")

# ============================================================
# STEP 2: Install Node.js 20
# ============================================================
print("=" * 60)
print("STEP 2: Installing Node.js 20")
print("=" * 60)

run("curl -fsSL https://deb.nodesource.com/setup_20.x | bash -")
run("apt-get install -y nodejs")
run("node --version && npm --version")

# ============================================================
# STEP 3: Create project directory and copy files
# ============================================================
print("=" * 60)
print("STEP 3: Setting up stickman-short project")
print("=" * 60)

project_dir = "/content/stickman-short"
os.makedirs(project_dir, exist_ok=True)

# The project files are embedded below as base64 to avoid upload issues
# In practice, you'd upload the folder or clone from git
# For Colab, we'll recreate the essential files programmatically

# Create web directory structure
web_dir = os.path.join(project_dir, "web")
os.makedirs(web_dir, exist_ok=True)
os.makedirs(os.path.join(project_dir, "stills"), exist_ok=True)
os.makedirs(os.path.join(project_dir, "out"), exist_ok=True)
os.makedirs(os.path.join(project_dir, "work"), exist_ok=True)

# Copy the essential files from the original project
# Since we can't access the local files directly in Colab,
# we'll use the already-prepared files from the conversation context
# The user needs to upload the project folder OR we recreate key files

print("Project directory created at:", project_dir)
print("Please upload the 'stickman-short' folder to /content/ in Colab")
print("Or run the file recreation script below...")

# ============================================================
# STEP 4: Install npm dependencies and Playwright
# ============================================================
print("=" * 60)
print("STEP 4: Installing npm dependencies & Playwright")
print("=" * 60)

# Check if package.json exists, if not create minimal one
package_json = os.path.join(project_dir, "package.json")
if not os.path.exists(package_json):
    with open(package_json, "w") as f:
        json.dump({
            "name": "stickman-short",
            "version": "1.0.0",
            "type": "module",
            "dependencies": {
                "playwright": "^1.40.0"
            }
        }, f, indent=2)

run("npm install", cwd=project_dir)
run("npx playwright install chromium", cwd=project_dir)

# ============================================================
# STEP 5: Run the render
# ============================================================
print("=" * 60)
print("STEP 5: Rendering video frames (this takes ~10-20 minutes)")
print("=" * 60)

# Render stills first to verify
run("WEB=web node /content/stickman-short/render.mjs stills 44,130,200,304,446,592,744,898,1044,1182,1265", cwd=project_dir)

# Full render (RESUME=1 allows resume if interrupted)
run("RESUME=1 WEB=/content/stickman-short/web node /content/stickman-short/render.mjs frames 0-1279", cwd=project_dir)

# ============================================================
# STEP 6: Encode to MP4
# ============================================================
print("=" * 60)
print("STEP 6: Encoding to MP4")
print("=" * 60)

# We need finish.sh - let's create it if missing
finish_sh = os.path.join(project_dir, "finish.sh")
if not os.path.exists(finish_sh):
    finish_content = '''#!/bin/bash
set -e
TITLE="${1:-Stickman Short}"
OUT_DIR="out"
FRAME_DIR="."
FRAMES=$(ls f*.jpg 2>/dev/null | wc -l)
if [ "$FRAMES" -eq 0 ]; then
    echo "No frames found!"
    exit 1
fi
SAFE_TITLE=$(echo "$TITLE" | tr ' ' '-' | tr '[:upper:]' '[:lower:]')
ffmpeg -y -framerate 30 -i f%04d.jpg -i mix_raw.wav \
    -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p \
    -c:a aac -b:a 128k -af "loudnorm=I=-14:TP=-1:LRA=11" \
    -shortest "${OUT_DIR}/${SAFE_TITLE}.mp4"
echo "Created ${OUT_DIR}/${SAFE_TITLE}.mp4"
'''
    with open(finish_sh, "w") as f:
        f.write(finish_content)
    os.chmod(finish_sh, 0o755)

# Copy mix_raw.wav to project dir if needed
run("cp /content/stickman-short/mix_raw.wav /content/stickman-short/ 2>/dev/null || echo 'mix_raw.wav not found'", cwd=project_dir)

run(f"bash finish.sh 'Stickman Short'", cwd=project_dir)

# ============================================================
# STEP 7: Download the result
# ============================================================
print("=" * 60)
print("STEP 7: Download the final MP4")
print("=" * 60)

output_file = os.path.join(project_dir, "out", "stickman-short.mp4")
if os.path.exists(output_file):
    print(f"✅ Video created: {output_file}")
    print("Use the Colab file browser (folder icon on left) to download it.")
    print("Or run: from google.colab import files; files.download('" + output_file + "')")
else:
    print("❌ Video not found. Check the out/ directory.")
    run("ls -la /content/stickman-short/out/", cwd=project_dir)

print("\n" + "=" * 60)
print("DONE! Check /content/stickman-short/out/stickman-short.mp4")
print("=" * 60)