// Timecode data decoded from How-Tiny-Delays-SnapYT.App.mp4 (720x1280, 29.97 fps).
export const FPS = 30;
export const DURATION = 43.48;

// Caption phrases, word-timed to the narration.
export const CAPTIONS = [
  [0.00, 'When you enter'],
  [0.42, 'your password'],
  [2.05, 'some websites'],
  [2.80, 'check it'],
  [3.34, 'one character'],
  [4.04, 'at a time'],
  [5.20, 'So if the'],
  [5.75, 'first letter'],
  [6.40, 'is wrong'],
  [7.20, 'the login'],
  [7.85, 'fails'],
  [8.40, 'right away'],
  [9.20, 'But if the first letter'],
  [10.80, 'is correct'],
  [11.25, 'the system moves on'],
  [12.10, 'to check'],
  [12.80, 'the next one'],
  [13.60, 'And that causes'],
  [14.45, 'just a tiny delay'],
  [16.80, "It's so small"],
  [17.60, 'a person'],
  [18.15, 'would never'],
  [18.80, 'notice it'],
  [19.60, "But a hacker's"],
  [20.35, 'computer'],
  [21.20, 'can measure it'],
  [22.00, 'So they can try'],
  [22.80, 'every possible'],
  [23.60, 'first letter'],
  [24.80, 'and watch'],
  [25.30, 'which one'],
  [26.80, 'makes the website'],
  [27.45, 'take slightly longer'],
  [28.40, 'to respond'],
  [29.40, 'That tells them'],
  [30.00, 'the first letter'],
  [30.90, 'is right'],
  [31.80, 'Then they do'],
  [32.45, 'the same thing'],
  [33.10, 'for the second letter'],
  [34.60, 'Then the third'],
  [35.80, 'And if the website'],
  [36.60, 'keeps giving away'],
  [37.40, 'those tiny timing clues'],
  [39.40, 'The hacker can'],
  [40.00, 'slowly'],
  [40.45, 'piece together'],
  [41.05, 'the entire password'],
];

export function captionAt(t) {
  let text = '';
  for (const [start, words] of CAPTIONS) {
    if (t >= start) text = words; else break;
  }
  return t >= 42.1 ? '' : text;
}

// Shot list: set, framing, and the visual action keyed to absolute time.
export const SHOTS = [
  { t: 0.0,  set: 'room',  shot: 'wide',   label: 'hacker at the monitors' },
  { t: 1.15, set: 'room',  shot: 'shoulder', label: 'SIGN IN page, hands typing' },
  { t: 1.75, set: 'studio', shot: 'word',  label: 'PASSWORD letters' },
  { t: 2.80, set: 'studio', shot: 'track', label: 'letters slide along conveyor' },
  { t: 5.20, set: 'studio', shot: 'gate',  label: 'first letter reaches gate', letter: 'A', state: 'idle' },
  { t: 6.40, set: 'studio', shot: 'gate',  label: 'wrong letter rejected', letter: 'P', state: 'fail' },
  { t: 7.10, set: 'room',  shot: 'ui',     label: 'Login Failed popup', state: 'fail' },
  { t: 9.20, set: 'studio', shot: 'gate',  label: 'correct letter', letter: 'A', state: 'idle' },
  { t: 10.60,set: 'studio', shot: 'gate',  label: 'green check', letter: 'A', state: 'pass' },
  { t: 11.25,set: 'studio', shot: 'symmetry', label: 'gates recede, next letter', letter: 'R', state: 'pass' },
  { t: 13.60,set: 'studio', shot: 'timer', label: '2 / 6 / 12 / 18 ms counter', letter: 'R', state: 'timer' },
  { t: 16.65,set: 'office', shot: 'office',label: 'a person never notices' },
  { t: 19.40,set: 'room',  shot: 'wide',   label: "hacker's computer" },
  { t: 21.20,set: 'studio', shot: 'macro', label: 'huge 8 — measurable delay' },
  { t: 22.00,set: 'studio', shot: 'symmetry', label: 'try every possible letter', letter: 'S', state: 'idle' },
  { t: 23.10,set: 'studio', shot: 'track', label: 'letters rejected in a row', letter: 'L', state: 'fail' },
  { t: 24.80,set: 'studio', shot: 'two',    label: 'compare gates: red X vs green tick', letter: 'A', state: 'pass' },
  { t: 26.80,set: 'studio', shot: 'compare', label: '2 ms / 6 ms / 15 ms bars' },
  { t: 29.50,set: 'room',  shot: 'ui',     label: 'first letter is right', state: 'right', ms: 17 },
  { t: 31.80,set: 'studio', shot: 'gate',  label: 'second letter gate (2)', letter: '2', state: 'idle', badge: 2 },
  { t: 33.40,set: 'studio', shot: 'gate',  label: 'second letter rejected', letter: 'V', state: 'fail', badge: 2 },
  { t: 34.60,set: 'studio', shot: 'gate',  label: 'third letter gate (3)', letter: 'U', state: 'idle', badge: 3 },
  { t: 35.80,set: 'studio', shot: 'symmetry', label: 'keep guessing: gates 4, 5, 7', letter: 'A', state: 'idle', badge: 4 },
  { t: 39.25,set: 'room',  shot: 'ui',     label: 'slowly piece together the password', state: 'cracked' },
  { t: 41.50,set: 'room',  shot: 'wide',   label: 'hacker typing — timing table' },
  { t: 43.00,set: 'room',  shot: 'bump',   label: 'silent hamster fist bump' },
];

export function shotAt(t) {
  let shot = SHOTS[0];
  for (const s of SHOTS) { if (t >= s.t) shot = s; else break; }
  return shot;
}
