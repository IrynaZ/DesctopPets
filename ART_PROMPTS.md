# Desktop Helper - art prompts

Cat: **Tor**. Reference photos in `Tor/` (best: `photo_5_2026-12-09_18-42-13.jpg` front sitting,
`photo_7_2026-12-09_18-42-13.jpg` curled asleep). Attach the reference photo(s) to the ChatGPT chat before the prompt.

Side reference: `Screenshot 2026-12-09 190008.png` (standing on the cat tree, full side view) - attach it FIRST.

Tor in words (keep in every prompt): chunky, round, light peachy-ginger CLASSIC (blotched) tabby cat - NOT tiger
stripes: on each side of the body a large darker-orange round swirl / bullseye blotch in the middle of the flank,
ringed by paler fur; a darker line along the spine; thin "M" lines on the forehead; pale cream lower legs with only
faint bars; white chin and a little white on the chest, pink nose, amber-yellow eyes, slightly droopy sleepy
"unimpressed" expression, medium ears, thick tail with soft darker rings.
Style picked 2026-12-09: pixel art (T1). T2 cartoon kept for reference only.

Output rules for every sprite image: transparent background (PNG with alpha); no shadow on the ground, no text,
no frame numbers, no grid lines; every pose the same size and scale, standing on the same baseline; even spacing.

## Style test (pick one style)

### T1 - pixel art
Output: `assets/source/style/T1_pixel.png`
```
Use the attached photos of my cat Tor as the reference. Create a pixel-art character sheet of him for a desktop pet
app: 4 poses in one horizontal row, all facing right in side view except the first: 1) sitting, facing the viewer,
2) walking (mid-stride, side view), 3) asleep, curled up in a ball, 4) a big stretch with the bottom up (side view).
Style: crisp 64x64-pixel-per-pose pixel art scaled up with hard pixel edges, limited warm palette, 1-pixel dark brown
outline, no anti-aliasing. Keep his look: chunky round ginger tabby, darker orange stripes, white chin and chest,
pink nose, amber eyes, sleepy unimpressed face, thick ringed tail. Transparent background, no shadows, no text, all
poses the same scale on the same baseline, evenly spaced.
```

### T2 - cute cartoon
Output: `assets/source/style/T2_cartoon.png`
```
Use the attached photos of my cat Tor as the reference. Create a cute cartoon character sheet of him for a desktop
pet app: 4 poses in one horizontal row, all facing right in side view except the first: 1) sitting, facing the
viewer, 2) walking (mid-stride, side view), 3) asleep, curled up in a ball, 4) a big stretch with the bottom up
(side view). Style: clean flat vector cartoon, smooth bold dark-brown outlines, flat colours with one soft shade
tone, slightly chibi proportions (bigger head), friendly. Keep his look: chunky round ginger tabby, darker orange
stripes, white chin and chest, pink nose, amber eyes, sleepy unimpressed face, thick ringed tail. Transparent
background, no shadows, no text, all poses the same scale on the same baseline, evenly spaced.
```

### T1b - pixel art, correct coat pattern
Output: `assets/source/style/T1b_pixel.png`. Attach: the side screenshot, photo_5, and `assets/source/style/T1_pixel.png` (style reference).
```
Use the attached photos of my cat Tor as the reference for his look, and the attached pixel-art sheet as the style
reference. Redraw that same sheet: same 4 poses in one horizontal row (1) sitting, facing the viewer, 2) walking
right, side view, 3) asleep, curled up in a ball, 4) a big stretch with the bottom up, side view), same crisp pixel
art with hard pixel edges, 1-pixel dark brown outline, no anti-aliasing. FIX HIS COAT: he is a light peachy-ginger
CLASSIC (blotched) tabby, not a tiger-striped one. On his side there is one large darker-orange round swirl, like a
bullseye, in the middle of the flank, ringed by paler fur (see the side photo); a darker line along the spine;
thin "M" lines on the forehead; pale cream lower legs with only faint bars; white chin and chest; pink nose; amber
eyes; sleepy unimpressed face; thick tail with soft rings. No vertical stripes on the body. Transparent background,
no shadows, no text, all poses the same scale on the same baseline, evenly spaced.
```

## Animation sheets
Master reference: `assets/source/style/T1b_pixel.png` (approved 2026-12-09). Attach it FIRST, then the side screenshot.
Save to `assets/source/anim/<id>.png`. The app mirrors frames for walking left, so everything faces RIGHT.

Shared tail of every animation prompt (paste after the animation-specific part):
```
Keep EXACTLY the same character, pixel size, palette, outline and proportions as the attached pixel-art sheet:
light peachy-ginger classic tabby with the large spiral swirl on the flank, darker spine line, cream legs and
paws, white chin and chest, pink nose, amber eyes, sleepy unimpressed face, thick ringed tail. Crisp pixel art,
hard pixel edges, 1-pixel dark brown outline, no anti-aliasing. All frames in ONE horizontal row, left to right in
animation order, the cat the same size in every frame, standing on the same baseline, evenly spaced with clear empty
space between frames. Transparent background, no shadows, no text, no frame numbers, no grid lines.
```

### A1 - idle (sit, side view)
```
Create a pixel-art animation strip of my cat for a desktop pet: 6 frames of him SITTING in side view facing right,
calm idle loop: 1) sitting still, 2) tail tip curls up, 3) tail tip swishes down, 4) eyes half closed (slow blink),
5) eyes closed, 6) eyes open again, ear twitches. Only small changes between frames.
```
### A2 - walk cycle
```
Create a pixel-art animation strip of my cat for a desktop pet: an 8-frame looping WALK cycle in side view facing
right, relaxed chunky walk, tail up with a soft curve. Classic walk-cycle leg positions (contact, down, passing, up
for each side) so frame 8 flows back into frame 1. The body and head stay at the same height and size.
```
### A3 - sleep
```
Create a pixel-art animation strip of my cat for a desktop pet: 4 frames of him ASLEEP, curled up in a ball, side
view, head on the right: a slow breathing loop: 1) normal, 2) body slightly bigger (breath in), 3) biggest, ear
twitches, 4) slightly smaller (breath out). Only the body outline grows by a pixel or two.
```
### A4 - stretch and yawn
```
Create a pixel-art animation strip of my cat for a desktop pet: 6 frames, side view facing right: 1) standing,
2) front legs reach forward and chest goes down, bottom up (play-bow stretch), 3) deepest stretch, mouth opens in a
big yawn, 4) yawn wide open with pink mouth, eyes squeezed shut, 5) mouth closes, still stretched, 6) standing again.
```
### A5 - lie down
```
Create a pixel-art animation strip of my cat for a desktop pet: 5 frames, side view facing right, going from
standing to lying down: 1) standing, 2) sitting, 3) front legs sliding forward, 4) lying on his belly like a loaf,
head up, 5) lying, head resting on the front paws, eyes half closed.
```
### A6 - picked up and landing
```
Create a pixel-art animation strip of my cat for a desktop pet: 5 frames, side view facing right: 1) dangling as if
picked up by the scruff, legs hanging down, grumpy face, 2) dangling with legs swinging slightly, tail curled,
3) falling, all four legs reaching down, 4) landing, legs bent, body squashed a little, 5) standing again, annoyed.
```
### A7 - grooming
```
Create a pixel-art animation strip of my cat for a desktop pet: 6 frames, SITTING in side view facing right,
grooming: 1) sitting, lifts the front paw, 2) licks the paw (pink tongue visible), 3) licks the paw again, head
lower, 4) rubs the wet paw over the face and behind the ear, 5) same, paw higher behind the ear, eyes closed,
6) paw down, sitting, content.
```
### A8 - run
```
Create a pixel-art animation strip of my cat for a desktop pet: a 6-frame looping RUN cycle (gallop) in side view
facing right: body stretched long and then bunched up, ears back a little, tail streaming behind. Frame 6 flows
back into frame 1. Same body size in every frame.
```
### A9 - pounce
```
Create a pixel-art animation strip of my cat for a desktop pet: 6 frames, side view facing right, hunting pounce:
1) low crouch, eyes wide and focused, 2) crouch with the bottom wiggling up, 3) launches forward and up, front legs
stretched out, 4) in the air, highest point, 5) lands with the front paws together pinning something, 6) proud,
sitting up on the spot.
```
### A10 - scratching
```
Create a pixel-art animation strip of my cat for a desktop pet: 5 frames, side view facing right, standing up on the
hind legs and sharpening the claws on an invisible vertical post right in front of him (do NOT draw the post):
1) stands up, front paws high up reaching forward, 2) claws dig in, paws pulled down a little, 3) paws pulled lower,
back stretched, 4) paws back up high, 5) drops back onto four paws.
```
### A11 - playing (batting)
```
Create a pixel-art animation strip of my cat for a desktop pet: 5 frames, side view facing right, playing with a
toy on the floor in front of him (do NOT draw the toy): 1) low crouch, looking down ahead, 2) right front paw lifted,
3) paw swipes forward and down, 4) paw stretched far forward on the floor, 5) paw pulled back, bottom up, playful.
```
### B1 - yarn ball (shared by both cats)
Output: `assets/source/anim/B1_ball.png`. Attach only T1b (style).
```
Create a pixel-art sprite strip for a desktop pet game in the same pixel style as the attached sheet: 4 frames of a
small round ball of pastel-blue yarn with one loose strand, rolling: the yarn lines rotate a quarter turn per frame.
Crisp pixel art, hard pixel edges, 1-pixel dark outline, no anti-aliasing, all frames the same size on one baseline,
one horizontal row, evenly spaced. Transparent background, no shadows, no text.
```

### A12 - hiss (play-fight face-off)
```
Create a pixel-art animation strip of my cat for a desktop pet: 4 frames, side view facing right, a play-fight
face-off: 1) standing, ears turning back, 2) back arched high like a Halloween cat, fur puffed up, tail puffed and
straight up, 3) same arched pose, mouth open hissing (pink mouth, small fangs), 4) arched, mouth closed, glaring.
Comic, not scary.
```
### A13 - boxing (play-fight)
```
Create a pixel-art animation strip of my cat for a desktop pet: 5 frames, side view facing right, standing up on the
hind legs and play-boxing an invisible opponent in front of him (do NOT draw the opponent): 1) rising up on the hind
legs, front paws raised, 2) right paw swats forward, 3) left paw swats forward, 4) both paws flailing forward, eyes
squeezed shut, 5) dropping back onto four paws. Comic, playful.
```
### F1 - fight cloud (shared)
Output: `assets/source/anim/F1_cloud.png`. Attach T1b (style) and H0 (Hela's colours).
```
Create a pixel-art sprite strip for a desktop pet game in the same pixel style as the attached sheets: 4 frames of
a classic cartoon fight dust cloud - a round, wide, grey-white puffy cloud on the ground with stars and little motion
marks, and cat paws, ears and tails sticking out of it in different places in every frame: one ginger tabby cat
(colours of the first sheet) and one black tortoiseshell cat (colours of the second sheet). The cloud is about twice
as wide as it is tall. Crisp pixel art, hard pixel edges, dark outline, no anti-aliasing, one horizontal row, frames
the same size on one baseline, evenly spaced. Transparent background, no shadows, no text.
```

## Hela
Photos in `Hela/`: front loaf `photo_2026-11-08_19-51-05.jpg`, standing side view on the cat tree
`photo_7_2026-12-09_18-46-43.jpg`, stretched out `photo_3_2026-12-09_18-46-43.jpg`, face close-up `photo_6_...`.
Hela in words: slim, smaller and lighter-built than Tor, TORTOISESHELL cat: mostly black with brindled ginger,
caramel and rust mottling scattered over the body and legs (no stripes, no swirl), a split face - darker left half,
an orange-caramel blaze on the right half and forehead - pale yellow-green eyes, dark grey nose, black whiskers
area, fluffy dark tail with a few caramel hairs, calm slightly aloof expression.

### H0 - master sheet
Output: `assets/source/hela/H0_master.png`. Attach: T1b (style), then the 3 Hela photos.
```
The first attached image is a pixel-art sheet of my cat Tor; use it ONLY as the style reference. The other photos are
my second cat, Hela. Create the same kind of sheet for Hela: 4 poses in one horizontal row (1) sitting, facing the
viewer, 2) walking right, side view, 3) asleep, curled up in a ball, 4) a big stretch with the bottom up, side view),
same pixel size, same 1-pixel dark outline, same crisp pixel art, no anti-aliasing. Her look: slim and a bit smaller
than Tor, tortoiseshell - mostly black with brindled ginger, caramel and rust mottling over the body and legs, no
stripes and no swirl; split face with a darker left half and an orange-caramel blaze on the right half; pale
yellow-green eyes; dark grey nose; fluffy dark tail; calm, slightly aloof face. Transparent background, no shadows,
no text, all poses the same scale on the same baseline, evenly spaced.
```
### Hela animations
Same prompts as A1-A13 (replace "my cat" with "my cat Hela"), but attach `hela/H0_master.png` first and
`Hela/photo_7_2026-12-09_18-46-43.jpg` second, and use this shared tail instead:
```
Keep EXACTLY the same character, pixel size, palette, outline and proportions as the attached pixel-art sheet of
Hela: slim tortoiseshell cat, mostly black with brindled ginger, caramel and rust mottling, split face (darker left
half, orange-caramel blaze on the right), pale yellow-green eyes, dark grey nose, fluffy dark tail. Crisp pixel art,
hard pixel edges, 1-pixel dark outline, no anti-aliasing. All frames in ONE horizontal row, left to right in
animation order, the cat the same size in every frame, standing on the same baseline, evenly spaced with clear empty
space between frames. Transparent background, no shadows, no text, no frame numbers, no grid lines.
```
Save as `assets/source/hela/A1_idle.png` ... `A13_box.png` (same file names as Tor's: ... A11_play, A12_hiss, A13_box).

