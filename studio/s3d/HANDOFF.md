# Pip Shorts — Project Handoff

Paste this into a new chat (or a Claude Project's instructions) and attach **Pip_Studio_Code.zip** so Claude can pick up exactly where we left off.

## The project
- I make **Claude-coded 3D cartoon shorts** (YouTube Shorts, TikTok, Reels) to grow a channel and make money.
- Style is inspired by "Rick Clips" (ricksclip), but **everything is original**: never copy Rick's characters, assets, narration audio or exact scenes.
- Format: **vertical 1080×1920, 30 fps, ~60 s**, detailed round 3D cartoon look (NOT retro/low-poly — I rejected that style).
- Workflow: Claude writes the script → I record it in **ElevenLabs** and send the mp3 → Claude times every word to my voice, builds the shots in code, renders, adds SFX + music, and delivers the mp4.

## Main character: Pip
- Round white head, brown hair tuft, blue hoodie, stick arms and legs.
- Curious, a little clueless, learns each video's answer by living it. Wears costumes per story (e.g. orange hard hat + lime safety vest as a rookie track worker).
- Side characters are new and original per video, e.g. **Boss Bolt**: stubby grumpy railroad foreman, orange shirt, white "BOSS" hard hat, huge grey mustache, red coffee mug.

## What the videos are about
One simple "huh, I never knew that" science question per video, told as a goofy mini-story:
1. **What If You Left an Apple Forever?**
2. **How Big Is the Biggest Star?**
3. **What Aliens See When They Look at Earth**
4. **Other Universes**
5. **Why Do Train Tracks Have Gaps?** (latest)

Pattern: curious hook in the first 2 s → visual "aha" with numbers shown *in the scene* → 1–2 goofy moments → satisfying end + "FOLLOW PIP FOR MORE".

## Quality brief (apply to every video)
- **Camera:** purposeful cinematic moves — dolly, crane, orbit, tracking, low/high angles, over-the-shoulder, rack focus, push-ins, establishing shots.
- **Environments:** detailed and layered (foreground / midground / background) with animated elements.
- **Pip's animation:** planted feet, overlapping turns, anticipation and follow-through, IK hand contact, expressive faces.
- **Lighting:** depth, rim light, contact shadows. Keep bloom low in daylight (white hats blow out).
- **Transitions:** motivated cuts, not generic fades.
- **Visuals:** show exactly what the narration says; numbers live in the environment.
- **Captions:** 1–2 words at a time, white with dark outline, numbers in yellow, inside safe areas, never over Pip's face.
- **Sound:** SFX synced to on-screen events, music bed ducked under the voice, loudness −14 LUFS.
- **No glitches:** no ghosting on fast moves (render those chunks with 1 sample), no clipping through objects, no blown-out whites.
- Test representative stills before the full render, and be honest about limitations.

## The code (in Pip_Studio_Code.zip)
Unzip into `/home/claude` so paths match (`/home/claude/s3d/...`, voices in `/home/claude/<video>/voice.mp3`). Then `cd /home/claude/s3d && npm install` (three.js 0.187). Needs Python with Playwright, headless Chrome (SwiftShader, no GPU) and ffmpeg.

- **engine.js** — renderer + post chain (AO, depth of field, bloom, grade), motion-blur sub-samples.
- **char.js** — `makeChar()` cartoon characters; `pose()`/`poseAt()` keyframed poses (idle, wave, point, cheer, shock, worried, hips, shrug…). Always merge `BASE` into poses.
- **rig.js** — `reach()` arm IK, `walkPlan()` planted-foot walking, `turn()` overlapping turns, `blobShadow()`.
- **kit.js** — cameras (`newCam`, `aim`, `toScreen`), overlays (`callout`, `pill`, `bigNumber`), `captionClean` captions.
- **world.js** — terrain, sky, clouds, trees, rocks, planets, stars, glow sprites, sun light.
- **rail.js / railshots.js / rail.html / timing_rail.js** — the train video (desert canyon set, track with joints/welds/bending, train, Pip + Boss Bolt, props) and its 22 shots.
- **star4.***, **apple_vo.***, **alien.*** — the earlier videos.
- **timing_*.js** — every word of the voiceover with its time; `S` = line start times.
- **audio_*.py** — numpy-synthesized SFX + music, voice ducking.
- **render_*.py** — chunked render (90 frames per chunk): `python3 render_rail.py <samples> <scale> <part> <parts>`, e.g. `python3 render_rail.py 2 0.75 0 2` and `... 1 2` in parallel.
- **stills_any.py** — test frames: `PAGE=rail.html SCALE=0.5 python3 stills_any.py 1.0,5.0,9.0 out.jpg 1`.

Final assembly: concat the chunks (`ffmpeg -f concat ... -c copy`), then mux with the audio using `loudnorm=I=-14:TP=-1.5`. A 60 s video takes about 50 min to render on 2 CPU cores.
