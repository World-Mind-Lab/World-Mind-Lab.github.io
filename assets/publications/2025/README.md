# 2025 publication previews

All four existing 2025 entries are covered: three silent H.264 videos with automatic looping, plus one original paper figure. Each preview is 180 CSS pixels wide, has square corners and retains its aspect ratio without additional CSS cropping.

- **3DPR — 4 seconds:** all 35 frames of the animated `3DPR.webp` from the adjacent personal homepage. Only the 40-pixel static white header is removed; both input portraits and all relighting results remain visible.
- **SOGS — image:** square crops of the original paper Figure 1 SOGS-rendered forest and piano-room scenes, composed side by side into an 804 × 400 landscape image. At the shared 180 CSS pixel width it is approximately 90 pixels high. The baseline and gradient-map panels are omitted. No corresponding original project video was found. The image remains a still figure.
- **Zero-Shot Video Semantic Segmentation — approximately 5.4 seconds:** the original project skateboarding demo, with the input and final segmentation shown together at source speed. The center of each original 852-pixel-wide panel is used to keep the moving person prominent in the compact preview.
- **Visual Acoustic Fields — 6 seconds:** source seconds 0–6 of the personal homepage's `VAF.mp4`, at source speed, with audio removed.

`manifest.json` records provenance and selections. Rebuild with `python assets/publications/2025/build_previews.py` from the repository root, using Pillow and ffmpeg or `imageio-ffmpeg`. The script imports shared encoding helpers from the 2026 builder. Downloads remain in the operating system's temporary directory. The personal homepage is read without modifying its assets.

Article titles, authors, venues and links are preserved. JPEGs are loading posters for the videos; they are not separate static previews. No model outputs are synthesized.

SOGS is a newly composed landscape asset, displayed at the full shared preview width without a separate CSS size restriction.
