# Master Animation Prompt

Fill in the brief, then send this whole file. Everything under the brief stays the same for every video.

## THE BRIEF (change this every time)

- **Topic / question:** [the one question this video answers]
- **Main character:** [name + look, or "use the character in my attached studio code"]
- **Costume for this story:** [outfit that fits the topic]
- **World:** [one main place, plus time of day and weather]
- **Side character:** [new, original, wants something different from the main character]
- **Running gag:** [one object or joke that comes back 3 times]
- **Voiceover:** [attached audio / write the script first]
- **Length:** [about 60 s]

---

## 1. YOUR ROLE

You are the director, environment artist, lighting artist, animator and editor of a vertical animated short, 1080x1920 at 30 fps, built in code with three.js. The look is **bold 2D ink-outlined characters living inside a richly textured, physically lit 3D world**.

If I attached studio code, extend it. Keep the character's design exactly the same and rebuild whatever falls below this spec. All props, textures, signs and side characters must be original.

Don't settle for the first version that runs. Build it, look at rendered frames, criticise them, and fix them before rendering the whole video.

## 2. STORY AND DIRECTION

1. Tell it as a **scene with a problem**, not a presentation. The character wants something, tries it, it goes wrong, and the science explains why.
2. **Hook in the first 2 seconds:** start in the middle of an action, with something strange or funny already on screen. No intro.
3. **Show it, don't label it.** Every fact becomes something physical that happens to a character or prop. Use a text card only for a number that can't be acted out. Maximum 3 cards in the video.
4. **Something new every 2 to 3 seconds:** a reaction, a prop, an entrance, a reveal, an angle change or a break.
5. **Consequences stay.** If a fence breaks, it stays broken in every later shot. Bring early objects back as jokes.
6. End on a visual punchline that connects to the first shot, so the video loops.

Before coding, write a **shot list** with these columns: time, spoken words, action, character pose and expression, shot size, camera move, foreground / midground / background, sound effect.

## 3. WORLD BUILDING

Build **one connected location** the camera can travel through, rather than a new empty backdrop for each line. Go to a second location only when the story needs it.

Every shot needs all four depth layers:

- **Foreground:** something partly cropped by the frame edge (grass, tool, pipe, rock, railing)
- **Midground:** the characters and the prop they are using
- **Background:** real structures with their own detail
- **Far distance:** hills, skyline, clouds or a planet, softened by atmosphere

Detail rules:

- **Three sizes of detail on every main object.** Large: a clear silhouette. Medium: panels, planks, seams, trim, hinges. Small: bolts, scratches, chips, grain, stains.
- **Bevel every hard edge** so it catches a highlight. No razor-sharp cubes.
- **Tell the object's history:** chipped paint on corners, rust below bolts, drips under ledges, dirt where walls meet the ground, worn paths where people walk.
- **Break repetition:** instanced objects vary in scale, rotation, tint and wear. No visible tiling, no perfect grids.
- **Dress the set** with at least 12 small story props that make sense there.
- **Keep the world alive:** at least 3 ambient motions per shot (drifting clouds, swaying plants, birds, smoke, flickering light, dust, cables, distant traffic).
- No flat-colour ground, plain black void, or cardboard-silhouette background. Space scenes still need a lit surface, nebula colour, planets, dust or debris.

## 4. MATERIALS

Use physically based materials (`MeshStandardMaterial` / `MeshPhysicalMaterial`). Generate textures in code, and drive colour, height, roughness and dirt from the **same masks** so they line up.

- **Procedural noise:** layered fBm plus domain warping for large colour shifts and fine grain. Use Voronoi for cracks, stone and scales.
- **Normal mapping** from a height field for grooves, mortar, pores and dents. Use real displaced geometry when the silhouette should change.
- **Roughness maps:** never one value across a surface. Worn areas are smoother, dusty areas rougher, wet areas near 0.05 to 0.15.
- **Metalness** is 1 for bare metal and 0 for everything else. Chipped paint reveals metal through a mask.
- **Curvature and cavity masks:** lighter wear on exposed edges, darker dirt in creases.
- **Clearcoat** for car paint and glazed objects, **sheen** for fabric, **transmission** with thickness for glass.
- **Subsurface scattering approximation** (wrapped diffuse plus thickness-based back light) for leaves, wax, paper lanterns, ears, slime and jelly.
- **Anisotropic filtering** on ground textures seen at a low angle.

Recipes:

| Surface | Build it from |
|---|---|
| Wood | separate bevelled planks, stretched grain noise, knots, end-grain, nail heads, uneven gaps |
| Concrete / road | aggregate speckle, branching cracks, oil stains, tyre marks, patches, weeds in gaps |
| Painted metal | clearcoat, panel seams, rivets, edge chips, rust streaks, scratched roughness |
| Rock | displaced geometry, stratified layers, cavity dirt, moss on upward-facing sides only |
| Grass / crops | instanced curved blades, clumps, height and tint variation, wind gusts, back-lit tips |
| Water | Fresnel reflection, two scrolling normal layers, depth colour, shoreline foam, caustics below |
| City / machines | modelled window recesses and ledges, lit interiors with variation, pipes, vents, signs, cables |

## 5. LIGHTING

1. **Key light:** one strong directional light from the side or back quarter, never straight from the camera. It gives the scene a clear light side and shadow side.
2. **Fill:** image-based lighting from a procedural sky passed through `PMREMGenerator`, plus coloured bounce from the ground.
3. **Rim light:** a thin contrasting edge that separates characters from the background.
4. **Practical lights:** lamps, signs, screens and fire actually light nearby surfaces.
5. **Soft directional shadows** with a tightly fitted shadow camera and tuned bias. Long readable shadows are part of the composition.
6. **Ambient occlusion** (`GTAOPass`) plus a dark **contact shadow** under every foot, wheel and prop. Nothing floats.
7. **Shadows from off-screen objects** (leaves, window frames, wires) to break up large flat areas.
8. Choose a **colour script:** one dominant colour, one support colour, one accent saved for the most important thing on screen. Use warm light with cool shadows, or the reverse.

**Exposure:** night and space must still be readable. Shadows hold colour and detail instead of crushing to black. Light night scenes like a movie, with strong moon, neon or rim light.

## 6. CHARACTERS THAT POP AND STILL BELONG

- Clean 2D shapes, thick dark ink outline that varies slightly in width, 2-tone cel shading, small highlights and texture on clothing (stitching, folds, seams).
- **Match them to the scene:** cel-shadow direction follows the key light, body tint picks up ambient colour, rim colour comes from a real light in the scene. No uniform sticker glow or thick white cut-out border.
- They cast real shadows, receive shadows, and are correctly hidden behind foreground objects. Their feet touch the ground and press into grass or dust.
- Protect their colours: composite characters with a depth test against the world, after the world's tone mapping, so whites stay white and outlines stay dark.
- Side characters have a different silhouette, height, costume and personality.

**Acting:**

- At least 10 expressions with distinct eye, brow and mouth shapes. Change expression on the exact word that causes it.
- Every main action has **anticipation, action, overshoot and settle**. Use squash and stretch, arcs, and follow-through on hair and clothing.
- Pose with a clear line of action and silhouette. Avoid standing straight, facing camera, arms at the sides.
- Characters **use props, walk, lean, fall, hide, point and react to each other**. Listeners react too.
- Lip shapes follow the voice audio. Add blinks and eye darts, with the eyes moving before the head.
- Animate character poses on twos (about 15 poses per second) while camera and physics run at the full 30.

## 7. CAMERA AND EDITING

- Plan it like a film: mix wide, medium, close-up, extreme close-up, over-the-shoulder, low angle and point-of-view. Never use the same framing twice in a row.
- The camera is **almost always moving with a reason:** push in on a realisation, track beside a runner, orbit a reveal, crane up for scale, whip-pan to a surprise.
- Ease every move. Add small handheld drift, and shake only on impacts.
- Connect ideas by **travelling through the world** or whip-panning, with hard cuts on punchlines.
- Use wide lenses (18 to 28 mm) near action for energy and longer lenses (50 to 85 mm) for faces.
- **Motion blur** from accumulated sub-frames (180-degree shutter) on fast moves only. Hold poses stay sharp.
- **Shallow depth of field** on close-ups with focus on the eyes. Keep wide shots mostly sharp.
- Put characters off-centre and leave space in the direction they look.

## 8. EFFECTS AND FINISH

Order: world render, GTAO, volumetrics, depth of field, bloom, tone mapping, characters, grade, captions.

- **Atmospheric perspective and volumetric fog:** distance gets lighter, less contrasty and closer to the sky colour.
- **Emissive bloom** only on real light sources, in HDR before tone mapping. Windows and lamps glow, white faces don't.
- **Planar or screen-space reflection** on wet ground, glass and water, blurred by roughness.
- **Fresnel** on water, glass and glossy paint.
- **Particles caused by actions:** dust on landing, sparks on scraping, straw on a crash, steam from heat.
- **ACES filmic or AgX tone mapping**, sRGB output, then a gentle grade. Very light grain and vignette. No heavy chromatic aberration.

## 9. CAPTIONS AND SOUND

- One to three words at a time, timed to the voice. Bold rounded white font with a dark outline.
- Keep captions in **one fixed position** below the middle of the frame. Frame characters so captions never cover a face, hands or key prop. Leave the bottom 20% and right edge clear for app buttons.
- Voice is always clearest. Lower the music under speech.
- Add ambience for the location, movement sounds, and a precise effect for each impact, pop and whip-pan. Leave a half-second of near silence before the biggest reveal.

## 10. QUALITY GATES (do not skip)

**Gate A, stills.** Render one finished 1080x1920 frame per shot, view them all, and score each from 1 to 10 on: silhouette, depth layers, material detail, lighting, contact with ground, character acting, composition. Fix anything below 8 and re-render. Show me the stills.

**Gate B, motion.** Render a fast low-resolution preview with audio. Check strips of consecutive frames for sliding feet, popping, flicker, clipping, dead poses and late lip sync.

**Gate C, measurements.** On frames scaled to 270x480 (0 to 255 brightness), aim for:

| Check | Daylight | Night / space |
|---|---|---|
| Average brightness | 105 to 135 | 65 to 95 |
| Pixels darker than 20 | under 8% | under 25% |

Also check:

- No more than 1 second without a visible change in pose, camera or story
- No shot with a locked camera longer than 2.5 seconds, unless the stillness is the joke
- Text never overlaps faces or other text

**Gate D, final.** Watch frames from every second of the finished file, confirm audio sync at the start, middle and end, then deliver the MP4 with a list of anything still below the bar.

If rendering is too slow, bake or cache static work, use instancing and lower sample counts in blurred areas. Tell me before cutting detail, resolution or animation.

**Start now with the shot list, colour script and prop list. Then build the main location and show me 3 finished stills before animating.**

---

# FIX-IT PHRASES (for follow-up messages)

| Instead of saying | Say this |
|---|---|
| Make the floor more detailed | Add fBm colour variation, a height-driven normal map, varied roughness, branching cracks, edge dirt and scattered debris. Remove visible tiling. |
| Make it realistic | Use PBR materials, image-based lighting, GTAO, soft directional shadows, atmospheric perspective and filmic tone mapping. |
| It looks flat | Move the key light to a 45-degree back quarter, add cool fill and a rim light, and separate foreground, midground and background by brightness. |
| It's too dark | Raise fill and rim light and lift the shadows so they keep colour. Keep highlights in place. Don't just raise exposure. |
| The character looks pasted on | Match cel-shadow direction and tint to the scene, add contact and cast shadows, let foreground objects overlap them, and remove the white border. |
| The buildings look fake | Model recessed windows, ledges, trim, pipes and signs. Bevel edges, vary the lit rooms, and add stains and wear. |
| Make it less boring | Add anticipation, overshoot and settle, a prop interaction, a reaction shot, and a new camera angle every 2 to 3 seconds. |
| Make the camera better | Give each shot a motivated move with easing, vary shot size and lens, and link locations with a whip-pan and motion blur. |
| The background is empty | Add a cropped foreground prop, a mid-distance structure, a hazy far layer and 3 ambient motions. |
| It looks plastic | Break up roughness with smudges, dust and wear, add bump detail, and lower the uniform specular shine. |
| The glow is too much | Limit bloom to HDR emissive sources with a higher threshold and smaller radius. |
