# Pip Shorts autopilot

The owner of this repo asked Claude (in chat, Dec 14 2026) to make and post Pip Shorts on its own:
"make videos automated, post them automated, I don't want to have to ask for much; if credits or
anything run out, let me know." Each scheduled run follows this file. `queue.json` is the shared
state: what exists, what is posted where, which topics are used. Read both first, update `queue.json`
and push it at the end of every run.

## The format (what has worked)
- Vertical 1080x1920, 30 fps, 45-55 s. One "huh, I never knew that" true story or science oddity,
  told as a goofy mini-story starring **Pip**: round white head, brown hair tuft, blue hoodie, stick
  limbs, curious and a little clueless, wears a costume that fits the story. Side characters are new
  and original every video.
- Script ~165-190 words, 12-14 lines. Formula: shocking hook in line 1 (the whole story in one
  sentence) -> a quick joke line -> "You see, ..." setup -> someone mocks/doubts it -> "Wait... ?"
  line -> the payoff, explained with an everyday analogy -> a last line that loops back to the hook.
  No call to action, no "subscribe", never mention AI anywhere (video, title, caption).
- Cut every ~2 s (24-28 shots), 1-2 word captions (post script does it), numbers in yellow,
  pop-up tags for numbers/names, SFX on every cut, light music ~20 dB under the voice, -14 LUFS.
- Real detailed 3D (Blender/Cycles), not low-poly. Fewer, well-composed shots beat many empty ones.
- Inspired by Rick's Clips (@ricksclip) but never copy his characters, narration, assets or topics:
  web-search "ricksclip <topic>" before picking a topic and skip it if he did it.

## Picking a topic
- True engineering/history oddities and surprising science, with a twist ending. Past winners: folding
  paper 42 times reaches the Moon (22k views), a fine-tuned universe, a man who beat roulette.
- Not allowed: weapons or military hardware, violence/gore/disasters with deaths as the hook,
  medical or diet advice, living private individuals, politics, brands as the subject.
- Not already in `queue.json -> topics_done`.
- Verify every fact against at least two good sources (WebSearch/WebFetch) before writing. Spell
  numbers out in the script when the voice could misread them.

## Pipeline (Blender 5.3 via pip, CPU, 2 cores)
1. `pip install --break-system-packages bpy==5.3.1 faster-whisper soundfile opencv-python-headless pillow scipy librosa`
   (skip what is already installed). ffmpeg must have rubberband (`ffmpeg -filters | grep rubber`).
2. `bash autopilot/kit/new_project.sh SLUG` -> /home/claude/SLUG with core.py, pip.py (Pip + poses),
   cast.py (extras, costumes), pisa_set.py (materials: C, noise_mat, stripes, wood, blueprint, ...),
   render_set.py, stills.py, run_all.sh, align.py, tighten.py, qcscan.py, norm.sh, audio.py, post.py.
   `autopilot/example/` is a complete finished video (Kiruna church): kiruna_shots.py (set + cast),
   kiruna_cuts.py (every shot: cam.shot, stage, act, walk, tagp, show), audio8.py, post8.py. Copy
   its structure: SLUG_shots.py must define build_all() that imports SLUG_cuts.
3. Voice (ElevenLabs connector, paid Creator plan, ~120k credits/month, ~1.1k per video for 2 takes):
   `creative_generate_speech` with voice_id **UgBBYS2sOqTuMpoF3BR0** ("Mark - Natural Conversations"),
   model eleven_v4, prompt = script lines separated by newlines. Wait ~30 s, then
   `creative_get_generations` -> curl the `preview_url` mp3 into the project as voice_raw.mp3.
   Then: `python3 tighten.py 0.13` (pauses -> 0.13 s, writes voice_tight.wav), speed up with
   `ffmpeg -i voice_tight.wav -af "rubberband=tempo=T:pitch=1:formant=preserved:transients=smooth" -ar 44100 voice.wav`
   choosing T (1.1-1.2) so words/second ~3.5, then set the initial_prompt in align.py to the names in
   the script and run `python3 align.py` -> timing.json (words, line starts S, end).
4. Plan ~26 shots against the word times; write SLUG_shots.py and SLUG_cuts.py.
5. Check EVERY shot with low-res stills before rendering:
   `python3 stills.py SLUG t1,t2,... /tmp/x.jpg 216 384 4` and look at them (Read). Fix cameras inside
   walls, characters blocking, cut-off tags, objects leaking into other shots (hide with show()),
   things parked in view. Stills again until every shot reads clearly.
6. jobs.txt: lines `SLUG a b` in chunks of 60 frames up to round(END*30); `nohup ./run_all.sh &`
   (~1.5-2 h). Keep the session alive with `sleep` of at most ~9.5 min per command; background jobs die
   when a turn ends. render_set skips frames that exist, so a restart just resumes.
7. Audio: edit audio.py (music + SFX list timed to the cuts), `python3 audio.py`, `bash norm.sh /home/claude/SLUG`.
8. Post: in post.py set OUT, NUMW (number words), CUTS, HARD, PUNCH; `python3 post.py preview t1,t2 /tmp/p.jpg`.
   `python3 qcscan.py frames <cuts comma list>`: every flagged jump must be a cut or deliberate fast motion;
   fix flashing (anything alternating bright/dark faster than ~3 Hz).
   `python3 post.py encode` -> mp4 (~50 MB, -14 LUFS). Sample frames of the mp4 and look at them.
9. Copy to `videos/YYYY-MM-DD-slug.mp4` in this repo, commit, push (push.negotiate=true). Public URL:
   `https://raw.githubusercontent.com/pip-wonders/Pip-shorts-/main/videos/<file>` (Instagram and YouTube accept it).

## Posting (Windsor.ai for Social Media connector)
- Accounts: YouTube `172853` (channel Pip Wonders), Instagram `17841423727597331` (pip.wonders),
  TikTok `_000TYD8LOEPtoF0aS4gNPZNB8cFYbg5qQOg`.
- YouTube: youtube_upload_video, privacy_status public, made_for_kids false, category_id 27, title
  ends with " #shorts", description = caption. Windsor free plan: 1 YouTube upload per day (resets
  midnight Pacific). If the limit error comes back, leave it for the next run.
- Instagram: instagram_create_video_post, share_to_feed true, caption.
- TikTok: do NOT post. TikTok only downloads from domains verified for Windsor's TikTok app and refuses
  raw.githubusercontent.com links (checked Dec 17), so the owner posts TikTok by hand. Mark tiktok as
  "manual" in queue.json and mention the new video's GitHub link in the end-of-run message.
- Cadence: at most ONE new post per platform per run (owner wants at most 2 posts a day), oldest
  unposted video first. The four Dec 14 videos are posted by reminders in the original chat until
  Dec 17; autopilot never posts those (`handled_by: chat`), and posts its own videos from Dec 18 on.
- Captions: one short punchy line + 3-4 hashtags ending in #didyouknow. Never mention AI.

## Every run
1. Read this file and queue.json. Check ElevenLabs credits (account_get_usage); if under 3,000 left,
   message the owner and do not make a video. If any connector is disconnected, message the owner.
2. Make ONE new video (steps above). Add it to queue.json (`posted` all null) and its topic to topics_done.
3. Post the oldest unposted autopilot video (may be today's) per the cadence rules; record ids/dates.
4. Commit + push queue.json and the mp4. Message the owner in 2-3 lines: what was made, what was
   posted where (with the YouTube link), anything they need to fix. Keep messages short; no file cards.
