# Pip Shorts autopilot

The owner of this repo asked Claude (in chat, Dec 14 2026) to make and post Pip Shorts on its own:
"make videos automated, post them automated, I don't want to have to ask for much; if credits or
anything run out, let me know." Each scheduled run follows this file. `queue.json` is the shared
state: what exists, what is posted where, which topics are used. Read both first, update `queue.json`
and push it at the end of every run.

## THE LOOK (since Dec 23 2026, owner's request: "way better quality", 2D characters popping inside a realistic 3D world)
Every new video uses `autopilot/lux/` (complete example: the Sydney Opera House story, 31 shots). The older kit is only the base layer (core.py, pip.py, cast.py).
Set up a project with `bash autopilot/lux/new_lux.sh SLUG` -> /home/claude/SLUG, then rewrite script.txt, luxset.py (sets) and shots.py (cast + shots).
- **World = realistic (lux.py):** procedural noise, normal/bump, roughness maps (wet patches), soft shadows, subsurface, reflections, Fresnel/rim light, distance haze
  (`haze_all`), emissive bloom (post), filmic tone mapping. Dusk / night / golden hour with warm practical lights beats flat daylight. No plain untextured boxes. Build real-world
  landmarks from their true geometry and compare with reference photos.
- **Characters = 2D (ink.py):** flat two-tone ink materials, black line, cream sticker edge, posed on twos, rendered as their own sharp layer. Pip: beret (or hard hat), blue hoodie with drawstrings/zip/pocket, red shoes.
- **Story, not a fact list:** Pip plus 1-2 original side characters who want something, a running joke, quoted dialogue, one everyday analogy, a last line that pays off the hook. ~165-180 words, 48-55 s, ~30 shots.
  Every claim needs a source; never write "critics said" or similar without one. No number tags on screen; captions are 1-3 words in sentence case.
- **Shots:** one function per shot in shots.py (local time from 0), returns camera start/end, lens, focus. Keep faces inside the frame and props off mouths. `./sheet.sh out.jpg s01 s02 ...` = stills of every shot; fix until each reads at a glance.
- **Render:** jobs.txt + go.sh (`env` every 6th frame at 648x1152, every 3rd for shots marked dense; `ink` every frame at 1080x1920). ~2-2.5 h on 2 cores. Never edit rshot.py while it is running.
- In final.py update SET (which set each shot uses, drives tint + whip pans) and the shot count (31 in the example) to match shots.py. `bash finish.sh` = mix + composite + encode once render is done.
- **Finish:** final.py (in-betweens, bloom, whip pans between sets, captions), audio.py (SFX timed to CUTS), score from ElevenLabs `eleven_music_v2_5` (~500 credits, prompt with timed sections, no vocals) saved as music.mp3, norm.sh, then QC on the finished mp4.

## The older format notes (story rules still apply; the look above replaces the visuals)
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
- FIRST, read the stats (Windsor for Social Media get_data, date_preset last_28dT; the free plan only reads 30 days):
  YouTube fields video_title, published_at, video_view_count, video_like_count; Instagram timestamp, media_caption,
  media_views, media_reach. Rank videos by views and write the top 5 and bottom 3 into queue.json -> "stats"
  (date + numbers). Pick today's topic to resemble the top performers, not the bottom ones.
- What has won so far (Dec 21, YouTube views): Golden Gate almost painted like a bumblebee 27.7k, folding paper 42 times
  22.9k, man who beat roulette 22k, Leaning Tower of Pisa saved 14k, pitch drop 11k (+7k on Instagram, best Reel).
  Losers: bath toys 2k, Kiruna church 1.8k, pigeon poop / Big Bang 2.5k. Pattern: a famous landmark or object everyone
  knows, OR one person with a surprising outcome, OR a "what if" with a huge number; the hook works in the title alone.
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
- YouTube has TWO free uploaders, 1 video a day each (owner connected Buffer on Dec 23), so 2 a day in total. A video whose
  `posted.youtube` in queue.json is a date or starts with SCHEDULED is already handled: never upload it again. For the oldest video still null:
  1. Windsor: youtube_upload_video, privacy_status public, made_for_kids false, category_id 27, title ends with " #shorts",
     description = caption. 1 upload per day, resets midnight Pacific.
  2. If Windsor returns the daily-limit error, use Buffer: organization `6b2c140f599d567cf9059b0b`, channel `6b2c153701be4a856ccd08e2`
     (YouTube "Pip"). upload_asset with the raw.githubusercontent.com url, then create_post schedulingType automatic, text = caption,
     metadata.youtube {type short, title, categoryId "27", privacy public, madeForKids false}. Free plan: 1 Short per ROLLING 24 h, counted
     to the second from the last one sent, so list_posts (status scheduled + sent) and use mode customScheduled at 24 h 5 min after
     the latest one (shareNow if that has already passed). Write "SCHEDULED in Buffer <time> (post <id>)" in queue.json and replace it
     with the YouTube id (get_post -> externalLink) on a later run.
  If the Buffer tools are not in the session, use Windsor only and tell the owner to add the Buffer connector to this scheduled task.
- Instagram: instagram_create_video_post, share_to_feed true, caption.
- TikTok: do NOT post. TikTok only downloads from domains verified for Windsor's TikTok app and refuses
  raw.githubusercontent.com links (checked Dec 17), so the owner posts TikTok by hand. Mark tiktok as
  "manual" in queue.json and mention the new video's GitHub link in the end-of-run message.
- Cadence (changed Dec 21 at the owner's request, to grow faster): the task runs TWICE a day (00:37 and 12:37
  Edmonton time). Each run makes one new video and posts at most ONE video per platform, oldest unposted first, so
  about 2 posts a day per platform, roughly 12 hours apart. Never burst-post several at once on one platform.
  YouTube: 2 a day through Windsor + Buffer as described above. If 6+ videos are waiting for YouTube, tell the owner once.
  Never post videos marked `handled_by: chat`.
- Captions: one short punchy line + 3-4 hashtags ending in #didyouknow. Never mention AI.

## Every run
1. Read this file and queue.json. Check ElevenLabs credits (account_get_usage); if under 3,000 left,
   message the owner and do not make a video. If any connector is disconnected, message the owner.
2. Make ONE new video (steps above). Add it to queue.json (`posted` all null) and its topic to topics_done.
3. Post the oldest unposted autopilot video (may be today's) per the cadence rules; record ids/dates.
4. Commit + push queue.json and the mp4. Message the owner in 2-3 lines: what was made, what was
   posted where (with the YouTube link), anything they need to fix. Keep messages short; no file cards.
