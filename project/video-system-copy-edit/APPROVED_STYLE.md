# MARKED / APPROVED — River v4 style and project
Date marked: 2026-12-08, by user request: "mark this video and the project files that can make these videos"
User verdict on v4: "that was not that bad"

## Marked video
- river-v4/river-water-final-v4.mp4 — 105.5s, 720x720, 24fps, H.264+AAC, 20MB
- river-v4/river-water-v4-small.mp4 — 105.5s, 540x540, 5MB, chat version

## Marked project files that make these videos
- Full project: ~/workspace/video-system/ and ~/workspace/video-system.zip (59MB at marking)
- Continuous scene code: blender/river_v4_continuous.py (copied here)
- Camera/caption study: CAMERA_CAPTION_STUDY.md (copied here)
- Diorama environment: blender/river_diorama.py, blender/materials.py
- Pipeline: pipeline.py (research -> script -> plan -> voice -> blender -> render -> combine; script mode plan first)
- Plan step: src/plan.py, prompts/plan_prompt.md
- Captions: src/combine.py, bottom small captions by default

## Fixed rules from this approved version (use for every future video)
1. One continuous clip — same world, camera travels continuously, no pieces / jump cuts.
2. Camera: high oblique, little empty sky, gentle zoom in a little to the thing narration talks about, still in context (not only that thing filling frame), then travel on.
3. Captions: small, bottom, completely visible, never blocking the subject. (Overrides old large centre keywords.)
4. Plan step first in script mode / after script in title mode: understand script, complete plan, real-world reference check, convert to Blender with 8 look steps.
5. Blender only for visuals, no video-generation tool. Texture, design, surroundings in every scene.
6. Problem -> Fix -> New Problem -> Fix chain, suspense: problem in one beat, solution in next, title only at end.
7. Voice requested: en-GB-RyanNeural (British male). On chotu's machine edge-tts fails via proxy, Piper en_GB-alan-medium used as fallback — do not claim RyanNeural when it is Piper.

## Known limits at marking (honest)
Toy diorama, not realistic original; foam pills, lollipop trees, orange balloon figure, pale water, 105s not 85s due to Piper voice speed.
