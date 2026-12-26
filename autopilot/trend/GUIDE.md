# Pip trend videos: make-only autopilot

Asked for by the owner in chat on Dec 24 2026: "create an autopilot that you just make videos, and I'll take those videos and post them on my YouTube", in the
style of what is trending (Zack D Films type shorts, the viral Claude animations on Instagram), recreating what works but with our own unique ideas.

**This task NEVER posts, schedules or uploads anything to YouTube, Instagram, TikTok, Buffer or Windsor. It makes one finished video, sends the file, and stops.**
The older task "Pip Shorts autopilot" (`autopilot/AUTOPILOT.md`) makes and posts its own videos. Leave its files and rules alone; the only thing shared is `topics_done`.

**NAME CHANGE (owner, Dec 25 2026): from the next trend video on, the main character is no longer called "Pip"** because too many channels use that name. Same look, new name. The owner has not picked it yet (suggested: Wimble, Dinkle, Pip Quibble).
NEW NAME: not chosen yet. Until it is filled in here, never say or write "Pip" in the script, captions or title: call him "this guy" or by his job in the story ("the waiter"). Do not pick a name for the owner.

## 1. Pick the idea (30-45 min of real research, every run, never from memory)
Look up, using pages dated in the last 14 days:
1. What is exploding in short explainer animation now: the newest uploads and view counts of Zack D. Films (vidiq.com/youtube-stats/channel/@zackdfilms/videos/, pulsalto.com, outlierkit.com),
   and the current Claude-animation pages on Instagram (search "Claude animation reel million views" + the month).
2. What people are talking about this week: Google Trends / news / TikTok and YouTube trend round-ups, holidays and events in the next 3 days, big launches, weather, sport, space.
3. Our own numbers: Windsor for Social Media `get_data`, connector youtube, fields video_title, published_at, video_view_count, video_like_count, date_preset last_28dT. Compare videos of similar age.

Write 8 candidate ideas. Score each 1-5 on: **everyone has touched/seen it**, **the obvious answer is wrong**, **the title alone makes you stop**, **something physical and wild to SHOW**, **timely**. Make the top one.

What the research on Dec 24 2026 showed (re-check, trends move):
- Zack D. Films' strongest recent shorts run 22-45 s: animals with a problem solved, "How X works" for ordinary things (handshake germs, a cat's tongue, stomach growls), brand/economy oddities, one person's strange true story.
- The biggest code-made reels explain a thing the viewer is HOLDING: how a touchscreen feels your finger (13.5M), why you hit keys smaller than your thumb (10M). The maker's lesson: the topic decides, polish is only the floor; best hook = a question whose obvious answer is wrong. His abstract tech topic got 244 views with the same tools.
- Our own winners: Golden Gate almost a bumblebee 27.8k, folding paper 22.9k, man who beat roulette 22k, Pisa 14k, pitch drop 11k. Losers: obscure places and "a big machine did a big thing".

Rotate, never the same type twice in a row (see `log.json`): **A** everyday thing you're holding/using, secretly weird inside · **B** "what if / how fast / how many" with a crazy number · **C** strange true story of one person or animal · **D** famous object or landmark with a secret · **E** timely (holiday, event, season).

**Recreate the format, not the video.** Borrow what works: length, pacing, hook shape, macro close-ups, topic TYPE. Never reuse another creator's title, script, joke, shot list, character, voice or footage. If the same topic
already went viral, use it only with a clearly different question or angle, and say in log.json what makes ours different. Search "zack d films <topic>" and "ricksclip <topic>" before deciding.
Not allowed: gore, corpses, violence, weapons, tragedies as the hook, medical/diet advice, politics, private living people, real people drawn as characters, other people's characters or logos, sexual or drug topics.
Not already in `topics_done` (autopilot/queue.json) or `log.json`. Every fact needs two good sources (WebSearch/WebFetch); estimates are called estimates in the script ("about", "say there are").

## 2. Script
- **28-40 s, about 95-135 words**, 9-12 lines. Say the wild thing in line 1 (under 2 s). No "have you ever wondered", no intro, no "subscribe", never mention AI.
- Shape: hook -> the obvious answer is wrong -> what is really happening, one step per line, each line something you can SHOW -> one everyday comparison -> a twist or joke that makes people replay or comment.
- Pip lives the story (a little clueless, a costume that fits) with ONE new original side character who wants something. One running gag. Dry, short jokes; Gary the unimpressed reindeer and Santa admitting he is 26 are the level.

## 3. Build (kit = the finished Santa short, `studio/`)
`pip install --break-system-packages -q bpy==5.3.1 faster-whisper soundfile opencv-python-headless pillow scipy librosa`, then `bash autopilot/trend/studio/new.sh SLUG` -> `/home/claude/SLUG`. Read `Master_Animation_Prompt.md` for the quality bar.
1. **Voice:** ElevenLabs `creative_generate_speech`, model eleven_v4, voice_id `UgBBYS2sOqTuMpoF3BR0` (Mark - Natural Conversations; the owner dislikes the "Eager and Bright Kid" one), 2 takes, script lines separated by newlines. `creative_get_generations` -> curl preview_url -> voice_raw.mp3 ->
   `python3 tighten.py 0.13` -> `ffmpeg -i voice_tight.wav -af "rubberband=tempo=1.12:pitch=1:formant=preserved:transients=smooth" -ar 44100 voice.wav` -> put the names in align.py's initial_prompt -> `python3 align.py` (timing.json). Take the livelier take (wider pitch spread). Add a short silence before the punchline, then align again. Add ~0.9 s to timing.json "end" so the last face can land.
2. **shots.py:** one function per shot, 16-24 shots, time starts at 0 in each, returns camera start, target start, camera end, target end, lens, focus point, options. CUTS/NAMES at the bottom, INK_ROOTS = names of root empties that hold 2D ink characters. Options: `step` (env key frame spacing: 9 still sets, 2-4 when 3D things move, 1 for flight/very fast), `mb` motion blur, `f` aperture, `occ_far` when a big prop with a character inside travels far, `ovl` world points for 2D effects.
   Santa's shots, sets (xset.py) and cast (cast_x.py) are the worked example: replace them. Reuse the helpers (siding, brick, snow, planks, stone, metal, cloth, carpaint, window, house, pine, lamp, gift, board, globe, watch, hat, scarf, pose, talk, gallop, iprop...). New story = new sets, new costume, new side character. Mix in **macro cutaways**: the camera goes inside the thing being explained, 3D and glossy, with Pip tiny inside it.
3. **Stills first:** `./sheet.sh /tmp/a.jpg s01 s02 ...` (and `U=.25 ./sheet.sh ...` for an earlier moment). LOOK at every shot and fix until each reads at a glance: faces fully in frame, nothing covering mouths, props actually in hands, no empty lower half, no black voids, character sits IN vehicles, not in front. Mugs/props must clear beards and bellies.
4. **final.py:** update SET/TINT (night cool, indoor warm), WHIP list, VERT, SHAKE times and the per-shot effects in `shot_frame` (shock = hot or blue plasma, star, zips, snowfall, streaks). Remove snowfall when it doesn't fit. Captions stay at y 1455, 1-3 words, sentence case. No white sticker border, glow only on real light sources.
5. **Render:** `python3 jobs.py`, `nohup ./go.sh &`, about 40 s per street frame and 5 s per ink frame per core: 1.5-2.5 h for 35 s. Stay alive with `sleep` calls under 9.5 min and preview finished shots with `python3 final.py prev t1,t2,... /tmp/p.jpg` as they land. Run go.sh again if anything stops: it skips finished frames. Never edit shots.py, cast_x.py, xset.py, ink.py or rshot.py while it runs. For ghosting on fast moments: `FS=start:end:1 python3 rshot.py env sNN 648 1152 8`.
6. **Sound:** ElevenLabs music, model `eleven_music_v2_5`, node_type music, model_parameters {"duration_seconds": N, "instrumental": true}, prompt with timed sections. It usually comes back longer than asked: cut it to the story beats and save as music.wav (silence at the punchline). Rewrite the SFX block in audio.py: something on every cut, impact and pop.
7. `bash finish.sh Title_With_Underscores`, then `python3 qc.py Title.mp4` and look at /tmp/qc.jpg. Targets: movement 8+, brightness 95-135 (night 65-120), black pixels under 8% (night under 25%), caption offset under 0.1 s, -14 LUFS, every jump deliberate. Fix and re-render what fails. If a run can't reach the bar, say so and send nothing half-broken.

## 4. Hand over
1. Send the mp4 to the owner as a file (SendUserFile, status proactive, display render). Don't commit the mp4 to this repo.
2. Message, short and plain: the idea and why now, with one number from today's research · title (ends with " #shorts") · one-line caption with 3-4 hashtags · best time to post in Edmonton time · anything that needs fixing. No mention of AI in the title or caption. If a fact is an estimate, say so.
3. Pull, add the video to `log.json` (date, title, type A-E, topic, sources, what makes it different, idea runner-ups) and one line to `topics_done` in `autopilot/queue.json`, commit, push to main. On conflict pull and redo; never overwrite the other task's changes.

If ElevenLabs credits are under 3,000 or a connector is missing, tell the owner exactly what to fix and stop.
