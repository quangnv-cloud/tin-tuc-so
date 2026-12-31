#!/bin/bash
# Dựng lại index.html rồi carve lại BGM.
python3 build.py && node ~/.claude/skills/media-use/audio/scripts/carve.mjs --comp index.html --strength 0.4 | tail -1
