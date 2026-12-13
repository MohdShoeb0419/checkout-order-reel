# checkout-order-reel

A 14-second, seamlessly looping 9:16 reel (1440x2560, 30 fps, H.264 + AAC), drawn entirely in code.

**Story:** a checkout page, then **Pay**, then a card details sheet. The card illustration fills in as the details are typed and flips over for the CVV. Then one pill button does the rest: it shows the brand icon while it processes the payment, plays the parcel and truck animation inside the pill, and ends as **Order placed**. A Paid to Order placed tracker fills underneath. The pill then shrinks back into the Pay button, so the loop is seamless.

## Requirements
- Node 18+ and `ffmpeg` on PATH
- Python 3 with `numpy` (sound is synthesized, nothing is downloaded)

## Build
```bash
npm install
npx playwright install chromium
pip install -r requirements.txt
./build.sh            # -> out/reel.mp4 and out/cover.png
```
`CHROME_PATH=/path/to/chromium ./build.sh` uses a specific browser binary instead.

## Preview in a browser
Open `code/index.html` (no server, no dependencies). It plays on a loop. Add `?t=7.8` to the URL to freeze on one moment.

## Project layout
| Path | What it is |
|---|---|
| `code/index.html` | The whole animation. One pure function `render(t)` draws frame `t` seconds (loop = 14 s). |
| `code/fonts/` | Inter 500/600/700 (SIL Open Font License, see `LICENSE-Inter-OFL.txt`). |
| `tools/render.mjs` | Playwright renderer: `stills`, `film` and `cover` modes. |
| `tools/gen_audio.py` | All sound effects, synthesized with numpy, mixed to about -14 LUFS. |
| `tools/sheet.py` | Contact sheet of stills for visual QA (marks the Instagram safe zone). |
| `build.sh` | Sound, film, mux and cover in one step. |

## Customising
- **Brand logo:** set `LOGO_SRC` near the bottom of `code/index.html` to a PNG data URL. The left square part of the logo is used as the icon on the card, the truck and the pill, and the full logo is shown at the bottom. With the default empty string, a neutral bag icon is drawn and no logo is shown.
- **Text and prices:** edit the strings in `code/index.html`: product, price, hook line, card number (`NUM`, `EXP`, `CVV`).
- **Timing:** every animation is keyed to seconds inside `render(t)`. The sound cue times live in `tools/gen_audio.py`.

## Quick check
```bash
node tools/render.mjs stills out 0 3.6 7.2 9.3 11.6
python3 tools/sheet.py out out/sheet.jpg
```
