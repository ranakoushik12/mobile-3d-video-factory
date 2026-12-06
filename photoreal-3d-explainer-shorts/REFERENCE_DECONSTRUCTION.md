# Frame-by-frame deconstruction of `How-Tiny-Delays-SnapYT.App.mp4`

Extracted 2026-12-05 from the 43.48 s reference short. Contact sheets are in `frames/s1.png` … `frames/s10.png` (6 frames per sheet, 3×2 grid, 0.7 s apart), raw OCR in `frames/ocr_raw.txt`.

## 1. Source metadata

| Property | Measured |
|---|---|
| Duration | 43.477 s (1,303 frames) |
| Resolution / FPS | 720×1280, 29.97 fps (30000/1001) |
| Video | H.264, ~988 kb/s, yuv420p |
| Audio | AAC 44.1 kHz stereo, 128 kb/s |
| Loudness | **-11.0 LUFS integrated, LRA 1.4 LU, +1.1 dBFS true peak** (hard-limited, single loudness target) |
| Speech duty | ~31.3 s voiced of 43.5 s; clause gaps 0.30–0.80 s |
| Music | continuous low bed under VO, no stingers at cuts |
| Watermark | `ZACK D FILMS` on every UI screen; browser chrome shows `www.ZackDFilms.com` |

## 2. Narration + word-timed caption map

Reconstructed from OCR of every caption frame. Captions are bold white sans, black outline, centred at **y≈990–1030 (78% down)**, max 2 lines, 1–4 words, changing every 0.2–0.5 s with the spoken phrase.

| Time | Caption / phrase |
|---|---|
| 0.00–0.4 | When you enter |
| 0.4–1.7 | your password |
| 2.0–2.7 | some websites |
| 2.8–3.6 | check it / one character |
| 4.0–4.9 | at a time |
| 5.2–6.3 | So if the / first letter |
| 6.4–7.1 | is wrong |
| 7.2–8.3 | the login / fails |
| 8.4–9.1 | right away |
| 9.2–10.7 | But if the first letter |
| 10.8–11.1 | is correct |
| 11.2–12.7 | the system moves on / to check / the next one |
| 13.6–14.4 | And that causes |
| 14.4–16.6 | just a tiny delay |
| 16.8–17.5 | It's so small |
| 17.6–19.3 | a person / would never / notice it |
| 19.6–21.1 | But a hacker's / computer |
| 21.2–21.9 | can measure it |
| 22.0–22.7 | So they can try |
| 22.8–24.7 | every possible / first letter |
| 24.8–26.7 | and watch / which one |
| 26.8–28.3 | makes the website / take slightly longer |
| 28.4–29.3 | to respond |
| 29.4–31.7 | That tells them / the first letter / is right |
| 31.8–34.5 | Then they do / the same thing / for the second letter |
| 34.6–35.7 | Then the third |
| 35.8–39.3 | And if the website / keeps giving away / those tiny timing clues |
| 39.4–41.9 | The hacker can / slowly / piece together / the entire password |
| 42.0–43.5 | **no captions** — silent visual punchline |

Clean VO (≈125 words, second person, "but/so/and" chain):

> When you enter your password, some websites check it one character at a time. So if the first letter is wrong, the login fails right away. But if the first letter is correct, the system moves on to check the next one. And that causes just a tiny delay. It's so small a person would never notice it. But a hacker's computer can measure it. So they can try every possible first letter and watch which one makes the website take slightly longer to respond. That tells them the first letter is right! Then they do the same thing for the second letter. Then the third. And if the website keeps giving away those tiny timing clues, the hacker can slowly piece together the entire password.

Beat map: HOOK 0–5 s · MECHANISM 5–16 s · TURN 16–21 s · ESCALATE 21–39 s · REVERSAL 39–42 s · silent EPILOGUE 42–43.5 s.

## 3. Shot list (what is literally on screen)

### Set A — DARK CYBER ROOM (hacker)
Deep navy `#0e1636` → `#1a1f36`, black desk, dual monitors of falling blue Matrix code, desk lamp with silver shade, PC tower with red LEDs, red waste bin, white mechanical keyboard, black mouse. A **hooded figure in a black hoodie** (seen from behind/over shoulder) types. A small **fluffy hamster** (tan/grey fur, pink inner ears, black eyes and nose) sits beside the keyboard — it is the recurring prop and the final gag.

- **0.0–1.7** Wide behind-the-shoulder of the hooded hacker; slow push toward the monitors. → over-shoulder close-up of the SIGN IN page, hands typing, hamster in foreground.
- **6.6–8.4 / 8.4–9.2** Monitor close-up: dark navy login page with "Login Failed / Incorrect Password" red-X popup and blue OK button; hand on keyboard/mouse, hamster at right.
- **16.6–19.4** BRIGHT OFFICE insert: cool blue-lit room, cupboards, a **bald man in a blue ringer-T-shirt** at an open laptop; slow push-in as he clicks and frowns — "a person would never notice it".
- **19.4–21.2** Back to the dark room, hacker leaning toward screens of code.
- **29.4–31.8** Monitor macro: SIGN IN page with password field showing a green-underlined `A` and a green check below it; red `17 ms` + stopwatch icon and red downward arrow float over the scene.
- **39.2–41.5** Monitor close-up: field fills `A V M _ _ _ _ _`, then `A V O C A D O 2` in green — the password is solved.
- **41.5–43.0** Wide of hacker room; monitors show a timing table `A-9 ms`, `B-160 ms`. Hacker types.
- **43.0–43.5** Silent punchline: the hacker holds out a fist and the **hamster bumps it with its tiny paw**; the screen behind shows "Signed in / Welcome back / Sign out".

### Set B — BRIGHT CYAN STUDIO (the mechanism metaphor)
Vivid cyan gradient backdrop `#00aad8` → `#2c8ab4` with a soft white hotspot centre. A **glossy black conveyor track** runs to a vanishing point, with a blue riveted side wall. On it ride **glossy royal-blue extruded 3D letters** (some with a translucent blue circuit/glitch texture) standing on small dark-red bases. The **letter scanner gate**: brushed-grey metal frame with rounded top, 4–5 chrome vertical pistons across the top opening, screws along the edges, a black inset screen showing a padlock + green check (success) or red open padlock + red X (failure), thin green or red light strips inside the frame, and a small white numbered badge (`1`…`7`) on the top-right corner. Identical gates recede in a stack behind the hero gate. Yellow `?` floats above the next letter. Timing is shown as red text (`2 ms`, `6 ms`, `12 ms`, `18 ms`, `15 ms`, `17 ms`) with a red stopwatch/target icon and a red downward arrow.

- **2.0–2.7** Cut to cyan studio: giant blue `PASSWORD` letters on a dark grey UI panel behind the conveyor. "some websites"
- **2.8–5.2** Low tracking shot along the conveyor as `S S W O R D` slide past with glossy reflections. "check it / one character / at a time"
- **5.2–6.4** Gate enters frame right; a blue `A` sits in its slot. "first letter"
- **6.4–7.2** Gate screen turns red: unlocked red padlock + red X, letter `P` in slot. "is wrong"
- **9.2–10.6** Single blue `A` on the empty track, gate approaches from right. "But if the first letter"
- **10.6–11.2** Close frontal: green unlocked lock + check on the gate with `A` below. "is correct"
- **11.2–13.6** Symmetry shot straight down the rails, a stack of gates receding; `A` passes, then `R`, green checks, yellow `?` above. "the system moves on / to check / the next one"
- **13.6–16.6** Timer counter inside the gate: `2 ms → 6 ms → 12 ms → 18 ms`, red target and vertical green beam. "just a tiny delay"
- **21.2–22.0** Macro graphic: huge cyan `8` between a green and a blue vertical bar. "can measure it"
- **22.0–24.8** More letters on the track (`S`, `2`, `L`), gates with red X and numbered badges; low angles and whip-pans. "So they can try / every possible / first letter"
- **24.8–29.4** Two gates side by side, one red X, one green check. Then wide: blue letters on the track with floating `2 ms`, `6 ms`, `15 ms` labels and red arrows — the delay comparison. "which one / makes the website / take slightly longer / to respond"
- **31.8–35.8** Gates with badges `2` and `3`; letters `2`, `V`, `U` fail with red X; "Then they do / the same thing / for the second letter / Then the third"
- **35.8–39.2** Gates with badges `4`, `5`, `7`; letters pass with green checks and red Xs — repetition as escalation. "And if the website / keeps giving away / those tiny timing clues"

### Set C — LOGIN UI (flat 3D screen inserts)
Dark navy page, serif heading **SIGN IN**, small line *"Welcome back. Please sign in to continue."*, label **PASSWORD**, underlined input box with spaced letters, blue **LOGIN** button with a tiny lock icon, "Forgot Password?" link, `ZACK D FILMS` footer; inside a browser chrome with tab `ZACK D FILMS - Sign In` and address `www.ZackDFilms.com`. Appears at 0.4–1.7, 6.6–9.2, 29.4–31.8, 39.2–41.5.

## 4. Camera / transition rules measured

- **Cuts:** ~20 real shot cuts; 0.2–3.1 s shot lengths, average ~1.2 s; high-diff cut points at 1.74, 5.14, 7.57, 9.14, 16.78, 21.62, **29.53**, **39.24** s (world changes) — all land on a caption beat or clause boundary.
- **Within a shot:** slow push-in / dolly along the conveyor, low frontal symmetry, rack focus, small handheld drift in the dark room.
- **World changes are hard cuts**, not dissolves; match-cut on the letter or on the gate screen. Motion blur on the faster pushes; no flash frames.
- **Colour alternation:** dark navy world (brightness ~30–50) ↔ cyan studio (~110–135). Contrast between worlds is the main rhythm.
- **Captions never move**; only the text swaps. No karaoke colour change — always white with dark outline.

## 5. Asset / build checklist

1. **Characters:** hooded hacker (black hoodie, seen from behind), bald man in blue ringer tee, fluffy hamster with pink ears (hero prop, must be reusable). No identifiable real people.
2. **Hero prop:** grey metal letter-scanner gate with pistons, status screen, number badges, green/red light strips; glossy black conveyor + blue riveted side wall; modular so any letter/number and any badge can be swapped per shot.
3. **Typography props:** extruded blue A–Z, 0–9 with glossy PBR material; flat login UI with the exact text above; red stopwatch icon, red down arrow, yellow `?`.
4. **Sets:** dark cyber room (Matrix-code monitors, lamp, PC tower with red LEDs, keyboard, mouse), cyan studio with gradient backdrop, cool blue office.
5. **Timing:** word-timed captions from the table above; counters must visibly step 2 → 6 → 12 → 18 ms and 2 → 6 → 15 → 17 ms.
6. **Audio:** calm VO, continuous low music bed, -11 LUFS integrated, +1 dBFS true peak, 0.3–0.8 s pauses between clauses; no sound stings at cuts.
7. **Ending:** 0.5 s silent hamster fist-bump gag after the last word.

## 6. What differs from `PHOTOREAL_3D_SHORTS_PROMPT.md`

The spec describes three *other* references (deflation, time-travel party, DNA stretch) with a **bright high-key** look. This mp4 is a fourth reference with a **two-world contrast**: dark navy cyber room vs. saturated cyan commercial studio. The shared DNA is: second-person hook, literal on-screen visual metaphor, one repeating hero prop, countdown/counter, word-timed captions at 78% height, compressed audio, and a silent visual punchline. Build for this one should keep the cyan-studio/navy-room palette, not the spec's teal studio.
