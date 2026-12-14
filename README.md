# Desktop cats: Tor & Hela

*[Українською](README.uk.md)*

Two pixel-art cats that live at the bottom of your screen: my ginger Tor and my tortoiseshell Hela. They walk,
nap, groom, stretch, chase a yarn ball, pounce on your mouse, sharpen their claws on the edge of the screen and,
now and then, have a proper play-fight in a cartoon dust cloud. Tor is bossy and starts the fights. Hela is aloof,
ignores him half the time and wins most of them.

| The real cats | The pixel cats |
|---|---|
| <img src="photos/tor_side.jpg" height="140"> <img src="photos/hela_loaf.jpg" height="140"> | <img src="assets/source/style/T1b_pixel.png" height="70"><br><img src="assets/source/hela/H0_master.png" height="70"> |

## How it was made
I saw a TikTok where someone turned photos of their cat into a desktop pet, and wanted my own. No drawing and
no game engine - two AI tools did the heavy lifting:

1. **Photos -> art (ChatGPT).** I gave ChatGPT a few photos of each cat and asked for a pixel-art "character
   sheet": four poses in one row on a transparent background. Then one strip per animation (walk, sleep, groom,
   pounce, hiss, boxing...), always attaching the approved sheet so the cat looks the same everywhere.
   Every prompt I used is in [ART_PROMPTS.md](ART_PROMPTS.md).
2. **Art -> app (Claude).** Claude wrote the cutter that splits the AI images into clean frames
   (`tools/cut_sprites.py`) and the pet itself (`tor.py`): a small state machine per cat, ball physics, the fights
   and the personalities, plus self-tests that look for a cat that gets stuck.

### Tips if you want to make your own
- **Show the side of your cat.** The first attempt gave Tor tiger stripes; one side photo fixed it (he has a
  swirl on each side). Describe the markings in words too.
- **Approve one master sheet first**, then attach it to every animation prompt and repeat the same "keep exactly
  the same character, pixel size, palette..." block (see "Shared tail" in ART_PROMPTS.md).
- **Ask for one horizontal row with clear gaps** and a transparent background - that makes cutting automatic.
- **Expect different sizes per strip.** ChatGPT draws each strip at its own scale; `anim_size` in `tor.py` evens
  them out (measure the standing cat in each strip).
- Pixel art hides small differences between frames much better than a smooth cartoon style.

## Download
Ready-made apps are under **Releases**: `Tor.exe` for Windows, `Tor-mac.zip` for macOS. They are not signed, so:
- Windows: SmartScreen says "Windows protected your PC" -> More info -> Run anyway.
- Mac: unzip, then follow "Mac" below (or build `Tor.app` with `build_mac.sh`); open it the first time with
  right-click -> Open.
Quit: right-click a cat -> Quit.

## Licence
Code: MIT (see LICENSE). Cat art and photos: CC BY-NC 4.0 - share and remix for non-commercial use, credit Tor & Hela.

---

# Technical notes

Python 3 + tkinter + Pillow. Windows and macOS (on a Mac, pyobjc is used to find the Dock; optional).

## Windows exe
`build_win.bat` -> `dist\Tor.exe` (one file, ~20 MB, Python and sprites inside, no console). Rebuild after cutting
new art. Unsigned, so Windows SmartScreen may say "Windows protected your PC": More info > Run anyway.

## Mac
- Needs Python 3 from python.org (has Tk 8.6). Homebrew Python: also `brew install python-tk`.
- Run from the folder: `bash start.command` (first run makes `.venv-mac` and installs Pillow + pyobjc).
  After `chmod +x start.command` it can be double-clicked in Finder.
- Real app: `bash build_mac.sh` on the Mac -> `dist/Tor.app` (PyInstaller, no Dock icon). It is unsigned:
  first launch with right-click > Open. Rebuild after cutting new art (the sprites are bundled).
- Menu: right-click, Ctrl-click or double-click the cat. Quit is in the menu.
- Copy the folder to the Mac without `assets/source/` if you like; the app only needs `tor.py` and `assets/sprites/`.

## Run
- Double-click `START.bat` (runs `pythonw tor.py`), or `python tor.py`.
- Two cats, Tor and Hela, each in its own window. A cat with no sprites is skipped (Hela appears once
  `assets/sprites/hela/` exists).
- Left-drag a cat to pick it up; it falls when released. Click: it reacts (or wakes up).
- Double-click or right-click a cat: menu (name header, Sleep, Wake up, Come here, Play with the ball,
  Hide / Show the other cat, Quit). Esc quits (window focused). Hiding both cats quits.
- Behaviours: idle, walk, run (fast travel), stretch, groom, lie down / sleep, pounce at the mouse when it is low
  and near, scratch at the screen edge, play with the yarn ball (drag or throw the ball too), meet the other cat
  (hearts), lie down next to a sleeping cat, and play-fight (see below).
- `python tor.py --selftest` steps both cats + ball without a window (forced drag, sleep, play, meet...).
- `python tor.py --selftest --long` randomised stress run (10 seeds x 20000 ticks) with a stuck detector.
- `python tor.py --autoquit 5` runs 5 seconds and exits.

## Sprite folders
`assets/sprites/<cat>/<anim>/NN.png` for `tor` and `hela`, plus shared `assets/sprites/ball/NN.png`.
Animations: idle(6) walk(8) sleep(4) stretch(6) liedown(5) dragged(5) groom(6) run(6) pounce(6) scratch(5) play(5)
hiss(4) box(5); shared: ball(4), cloud(4).
Missing ones fall back: groom->idle, run->walk (faster), pounce/scratch/play->stretch, and everything falls back to
`<cat>/poses/{sit_front,walk,sleep,stretch}.png`. hiss->stretch, box->scratch, cloud: a drawn grey puff. No ball art: a yarn ball is drawn.
Frame order: dragged 0-1 swing, 2 falling, 3 landing, 4 getting up; pounce 0-1 crouch, 2-4 leap, 5 sit;
scratch 0 start, 1-3 loop, 4 end; play: ball is kicked at frame 2;
hiss 0 ears back, 1 arched + puffed tail, 2 arched + mouth open, 3 arched glaring; box 0 rising, 1 right swat,
2 left swat, 3 both paws, 4 back on four paws.

## Personalities and fights
Tor is bossy, Hela is aloof (`CATS[...]` in `tor.py`: `fight_start`, `avoid`, `win`, `meet_start`, `meet_accept`,
`sleep_scale`, `weights`). Tor starts fights and meetings; Hela ignores him `avoid` (0.4) of the time (turns her back
and grooms, or walks off), accepts meetings less often and wins ~65% of fights. A fight: Tor walks up, face-off
(hiss 0-3, "Hsss!" bubbles), 2-3 boxing rounds, both cats vanish into a dust cloud for ~3 s, then the loser runs
away with "!" and the winner sits smug and grooms; then a 3-6 minute cooldown (`FIGHT_*` constants). Menu: "Pick a
fight" (Tor) / "Start a fight" (Hela) starts one at once (Hela may still ignore Tor; Tor always accepts Hela).
Dragging or hiding a cat during the approach/face-off/boxing cancels the fight; every fight state has a timeout.
A sleeping cat is never attacked (Tor waking Hela is not implemented).

Hela is also a huntress / playful chaser (`weights`, `play_bats`, `steals`, `ambush_every`, `sleep_scale` 0.8): she
plays with the ball and pounces more, bats it 3-7 times per session, and sleeps and grooms less. Two extras (not
fights, so only Tor still starts those): *ball steal* - while Tor plays and she is idle/walking she may run to the ball
and take it (`steals` = chance per second, `STEAL_COOLDOWN`), Tor sits and grumbles "hmph!"; *ambush* - when both cats
are free and 120-600 px apart she creeps up (state `stalk`), crouches (pounce frames 0-1), leaps next to Tor, who yelps
"!" and runs ~250 px, while she sits or grooms (`AMBUSH_*` constants; shares `SOCIAL_COOLDOWN` with meetings/fights; a
sleeping Tor is never ambushed). Roughly 4-6 ambushes and 2-4 steals per hour. The web port is
`js/types/pets/sim.js` of the Advent calendar (numbers in `PETS` in its `js/config.js`).

## Cut new art
AI sheets (one horizontal row, transparent background): Tor in `assets/source/anim/`, Hela in
`assets/source/hela/`, same file names (A1_idle ... A11_play, ball B1_ball.png; poses fallback: Tor
`style/T1b_pixel.png`, Hela `hela/H0_master.png`).

    python tools/cut_sprites.py --all                       # every known sheet, missing ones skipped
    python tools/cut_sprites.py <sheet.png> <name> --cat hela --frames N [--height H] [--gap G]

Output goes to `assets/sprites/<cat>/<name>/NN.png` plus `_preview.png` - check the preview. The cutter warns
loudly if the frame count differs from `--frames`. Use `--gap` if frames touch/split wrongly. Without `--cat` the
output goes to `assets/sprites/<name>/` (used for the ball).

## Tune
Constants at the top of `tor.py`: `CATS` (name, `height`, `anim_size` per cat - re-measure after regenerating a
strip), `FPS`, `FRAME_TICKS`, speeds, timings, `WEIGHTS`, ball physics (`BALL_*`, `KICK_*`, `PLAY_*`), meeting
(`MEET_*`, `JOIN_*`).
