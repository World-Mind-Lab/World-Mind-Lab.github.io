# 2026 publication previews

The 25 previews correspond to the existing 2026 list in `publications.html`: 17 silent, looping H.264 videos (4–8 seconds each) and 8 original paper/project figures. All use the existing 180 px layout with square corners. Most video heights follow the article text block. Stream3D, Feed-Forward-3D and Neuro4D use their natural aspect ratios to show the complete finished preview without additional CSS cropping. Images keep their original aspect ratios.

`manifest.json` records the original sources, selected time ranges, edits, and figure descriptions. `build_previews.py` rebuilds these assets using Pillow and ffmpeg (or `imageio-ffmpeg`). Run it from any directory; personal-homepage assets are read from the adjacent `fnzhan.github.io` repository. Downloaded sources remain in the operating system's temporary directory.

## Personal-homepage media

- **T-WLA, Act2See, GEM-4D:** existing MP4 files already meet the duration and format requirements, so they are copied unchanged.
- **Stream3D:** four seconds at source speed, with 54 pixels removed from the top white margin and 46 from the bottom. All four reconstructed objects remain complete.
- **TouchMeter:** the cleaned five-second tile is extracted from the existing personal-repository showreel, retaining the synchronized curves and complete “Gripper Closure” / “Tactile Response” labels.
- **EasyVFX, FloWM, SandboxVLM:** existing videos are shorter than four seconds. They are slowed to four seconds, preserving their content.
- **PAGE-4D:** source seconds 1.5–7.5 at native speed, excluding the early blank transition. The poster is taken from an active reconstruction frame.
- **Feed-Forward-3D:** `FF3D.webp` is animated, not a static figure. All 48 original frames are decoded with Pillow and encoded into a four-second MP4. The static 50-pixel white margin at the top is cropped directly from the video; the rotating reconstructions are preserved.

## Additional video selections

- **RoboTeam:** six seconds of the large-L3 multi-arm transport demonstration. The source's lower border is removed.
- **LiveAct:** source seconds 0–8 of the three-arm `p3_three_gen.mp4` demonstration at 3× speed, played twice for a 5.33-second preview. Blurred side padding is removed.
- **Neuro4D / Events & RGB:** the authorized OpenReview attachment (`iSO0piZCv7`) supplies parkour and drifting-car reconstructions. Each contributes source seconds 2–5 at native speed, cropped to the Neuro4D output panel, for a roughly six-second preview. The existing Events & RGB title, venue and paper link are deliberately preserved at the user's request. To rebuild, download the supplementary ZIP in the signed-in browser and extract `davis_parkour_s0.mp4` and `davis_drift-turn_s0.mp4` into the temporary `publications-2026` cache. Submission code and PDFs are not copied into this repository.
- **RobotWorld:** eight seconds of the courtyard driving course, at source speed.
- **EgoACT:** six seconds of the original project's generated microwave interaction, cropped to the generated-output panel to remove presentation borders and subtitles.
- **GeCo:** six seconds of the original deforming-house video alongside its fused inconsistency map. Both are synchronized at source speed; the labels distinguish the video from the diagnostic map.
- **LiveEdit:** three seconds each from the project's white-cat and lavender-forest edited outputs, at source speed.

## Original figures

When no corresponding video was found in the personal homepage or the paper/project materials, the preview uses an original figure. These are not animated to imply experimental video results.

- **Agentic Robotics:** survey Figure 1, linking perception, action, planning, and feedback through a cup-placement task.
- **BudSplat, AVSplat:** qualitative rendering-comparison figures, retaining the original method labels.
- **MuSASplat:** two original outputs from Figure 4 (red dining room and outdoor terrace), selected from the MuSASplat column and composed side by side into an 804 × 400 landscape image. At the shared 180 CSS pixel width it is approximately 90 pixels high.
- **RoboTAG:** estimated robot configurations overlaid on original views.
- **AREA3D:** original paper Figure 6 showing object-level and scene-level reconstruction settings.
- **RAD:** original project teaser showing robot-captured object inspection and anomalies.
- **Visual Generation in the New Era:** the original five-level survey overview.

The supplied CVPR 2027 Author Console was checked for matching works. The user selected the Neuro4D attachment for the existing Events & RGB entry while explicitly retaining its publication text. Existing 2027 previews and all other publication text are preserved.

JPEGs are poster frames taken at one second. They appear only while their corresponding MP4 loads. No robot actions, geometry, or model outputs were synthesized for these previews.

MuSASplat is a newly composed landscape asset, displayed at the full shared preview width without a separate CSS size restriction.
