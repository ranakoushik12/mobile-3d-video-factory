import * as THREE from '../vendor/three.module.js';

// ---- palettes -------------------------------------------------------------
export const C = {
  cyan: 0x12b3df,
  cyanLight: 0x5fd6f2,
  navy: 0x0b1636,
  navyDeep: 0x060c22,
  blueLetter: 0x1744f5,
  metal: 0x9aa3ae,
  metalDark: 0x454c59,
  track: 0x0d1016,
  rail: 0x1544d8,
  green: 0x27f26b,
  red: 0xff2d3d,
  yellow: 0xffd400,
  white: 0xffffff,
};

export function mat(color, opts = {}) {
  return new THREE.MeshStandardMaterial({
    color, roughness: opts.roughness ?? 0.45, metalness: opts.metalness ?? 0.25,
    emissive: opts.emissive ?? 0x000000, emissiveIntensity: opts.emissiveIntensity ?? 0,
    transparent: !!opts.transparent, opacity: opts.opacity ?? 1,
    side: opts.side ?? THREE.FrontSide, map: opts.map ?? null,
  });
}

// ---- 5x7 block alphabet (bold geometric, matches the reference letters) ----
const GLYPHS = {
  A:['.###.','#...#','#...#','#####','#...#','#...#','#...#'],
  B:['####.','#...#','#...#','####.','#...#','#...#','####.'],
  C:['.####','#....','#....','#....','#....','#....','.####'],
  D:['####.','#...#','#...#','#...#','#...#','#...#','####.'],
  E:['#####','#....','#....','####.','#....','#....','#####'],
  F:['#####','#....','#....','####.','#....','#....','#....'],
  G:['.####','#....','#....','#.###','#...#','#...#','.###.'],
  H:['#...#','#...#','#...#','#####','#...#','#...#','#...#'],
  I:['#####','..#..','..#..','..#..','..#..','..#..','#####'],
  J:['..###','....#','....#','....#','#...#','#...#','.###.'],
  K:['#...#','#..#.','#.#..','##...','#.#..','#..#.','#...#'],
  L:['#....','#....','#....','#....','#....','#....','#####'],
  M:['#...#','##.##','#.#.#','#.#.#','#...#','#...#','#...#'],
  N:['#...#','##..#','#.#.#','#..##','#...#','#...#','#...#'],
  O:['.###.','#...#','#...#','#...#','#...#','#...#','.###.'],
  P:['####.','#...#','#...#','####.','#....','#....','#....'],
  Q:['.###.','#...#','#...#','#...#','#.#.#','#..#.','.##.#'],
  R:['####.','#...#','#...#','####.','#.#..','#..#.','#...#'],
  S:['.####','#....','#....','.###.','....#','....#','####.'],
  T:['#####','..#..','..#..','..#..','..#..','..#..','..#..'],
  U:['#...#','#...#','#...#','#...#','#...#','#...#','.###.'],
  V:['#...#','#...#','#...#','#...#','#...#','.#.#.','..#..'],
  W:['#...#','#...#','#...#','#.#.#','#.#.#','##.##','#...#'],
  X:['#...#','#...#','.#.#.','..#..','.#.#.','#...#','#...#'],
  Y:['#...#','#...#','.#.#.','..#..','..#..','..#..','..#..'],
  Z:['#####','....#','...#.','..#..','.#...','#....','#####'],
  0:['.###.','#...#','#..##','#.#.#','##..#','#...#','.###.'],
  1:['..#..','.##..','..#..','..#..','..#..','..#..','.###.'],
  2:['.###.','#...#','....#','...#.','..#..','.#...','#####'],
  3:['####.','....#','....#','.###.','....#','....#','####.'],
  4:['...#.','..##.','.#.#.','#..#.','#####','...#.','...#.'],
  5:['#####','#....','#....','####.','....#','....#','####.'],
  6:['.###.','#....','#....','####.','#...#','#...#','.###.'],
  7:['#####','....#','...#.','..#..','.#...','.#...','.#...'],
  8:['.###.','#...#','#...#','.###.','#...#','#...#','.###.'],
  9:['.###.','#...#','#...#','.####','....#','....#','.###.'],
  '?':['.###.','#...#','....#','...#.','..#..','.....','..#..'],
};

const CELL = 0.115;
const DEPTH = 0.16;

export function makeGlyph(char, material) {
  const rows = GLYPHS[char] || GLYPHS['?'];
  const shapes = [];
  const w = rows[0].length, h = rows.length;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      if (rows[y][x] !== '#') continue;
      // map grid cell to centered XY
      const px = (x - w / 2 + 0.5) * CELL;
      const py = ((h - 1 - y) - h / 2 + 0.5) * CELL;
      const s = new THREE.Shape();
      s.moveTo(px - CELL * 0.52, py - CELL * 0.52);
      s.lineTo(px + CELL * 0.52, py - CELL * 0.52);
      s.lineTo(px + CELL * 0.52, py + CELL * 0.52);
      s.lineTo(px - CELL * 0.52, py + CELL * 0.52);
      s.closePath();
      shapes.push(s);
    }
  }
  const geo = new THREE.ExtrudeGeometry(shapes, {
    depth: DEPTH, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.012, bevelSegments: 1,
  });
  geo.translate(0, 0, -DEPTH / 2);
  return new THREE.Mesh(geo, material);
}

export function makeLetterUnit(char, opts = {}) {
  const group = new THREE.Group();
  const blue = mat(opts.color ?? C.blueLetter, { roughness: 0.18, metalness: 0.55, emissive: 0x0a1670, emissiveIntensity: 0.35 });
  const glyph = makeGlyph(char, blue);
  glyph.position.y = 0.55;
  group.add(glyph);
  const base = new THREE.Mesh(new THREE.BoxGeometry(0.92, 0.12, 0.42), mat(0x5a2418, { roughness: 0.5, metalness: 0.2 }));
  base.position.y = 0.03;
  group.add(base);
  group.scale.setScalar(opts.scale ?? 1.15);
  return group;
}

// ---- canvas textures ------------------------------------------------------
function canvasTexture(w, h, draw) {
  const cv = document.createElement('canvas');
  cv.width = w; cv.height = h;
  const ctx = cv.getContext('2d');
  draw(ctx, w, h);
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  return tex;
}

export function gateScreenTexture(state) {
  return canvasTexture(512, 260, (ctx, w, h) => {
    ctx.fillStyle = '#05070c'; ctx.fillRect(0, 0, w, h);
    const color = state === 'pass' ? '#24f36b' : state === 'fail' ? '#ff3344' : '#7b8798';
    ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = 16; ctx.lineCap = 'round';
    // padlock shackle
    ctx.beginPath(); ctx.arc(w/2, 108, 54, Math.PI, 0); ctx.stroke();
    // padlock body
    ctx.fillRect(w/2 - 74, 108, 148, 100);
    ctx.fillStyle = '#05070c';
    if (state === 'pass') {
      ctx.lineWidth = 18; ctx.beginPath();
      ctx.moveTo(w/2 - 38, 158); ctx.lineTo(w/2 - 8, 188); ctx.lineTo(w/2 + 44, 132); ctx.stroke();
    } else if (state === 'fail') {
      ctx.lineWidth = 16; ctx.beginPath();
      ctx.moveTo(w/2 - 34, 134); ctx.lineTo(w/2 + 34, 194); ctx.moveTo(w/2 + 34, 134); ctx.lineTo(w/2 - 34, 194); ctx.stroke();
    } else {
      ctx.beginPath(); ctx.arc(w/2, 156, 14, 0, Math.PI*2); ctx.fill();
    }
  });
}

export function badgeTexture(n) {
  return canvasTexture(128, 128, (ctx, w, h) => {
    ctx.fillStyle = '#e8eaee'; ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = '#1b2430'; ctx.lineWidth = 5; ctx.strokeRect(4, 4, w-8, h-8);
    ctx.fillStyle = '#141b26'; ctx.font = 'bold 78px sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(String(n), w/2, h/2 + 4);
  });
}

export function codeTexture(seed = 1) {
  return canvasTexture(512, 320, (ctx, w, h) => {
    ctx.fillStyle = '#02040e'; ctx.fillRect(0, 0, w, h);
    let s = seed * 9301 + 49297;
    const rnd = () => { s = (s * 9301 + 49297) % 233280; return s / 233280; };
    ctx.font = '15px monospace';
    for (let x = 8; x < w; x += 17) {
      for (let y = 10; y < h; y += 18) {
        const v = rnd();
        ctx.fillStyle = v > 0.93 ? '#9fe8ff' : v > 0.5 ? '#1660a8' : '#0a2c55';
        ctx.fillText(rnd() > 0.5 ? '1' : '0', x, y);
      }
    }
  });
}

export function uiTexture(opts = {}) {
  const { password = '', status = 'idle', ms = null, cracked = false } = opts;
  return canvasTexture(1024, 576, (ctx, w, h) => {
    ctx.fillStyle = '#071538'; ctx.fillRect(0, 0, w, h);
    ctx.textAlign = 'center';
    ctx.fillStyle = '#f3f1e8'; ctx.font = 'bold 58px Georgia, serif';
    ctx.fillText('SIGN IN', w/2, 108);
    ctx.fillStyle = '#b8c4db'; ctx.font = '22px Georgia, serif';
    ctx.fillText('Welcome back. Please sign in to continue.', w/2, 148);
    ctx.fillStyle = '#9fb2d4'; ctx.font = 'bold 20px sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('PASSWORD', 300, 226);
    // input box
    ctx.strokeStyle = '#5fd0ff'; ctx.lineWidth = 3;
    ctx.strokeRect(300, 244, 424, 58);
    const chars = (cracked ? 'AVOCADO2' : password).split('');
    ctx.font = 'bold 36px monospace'; ctx.textAlign = 'left';
    ctx.fillStyle = cracked || status === 'right' ? '#3df07a' : '#e9f1ff';
    chars.forEach((c, i) => ctx.fillText(c, 318 + i * 46, 286));
    for (let i = chars.length; i < 8; i++) {
      ctx.fillStyle = '#4d6184'; ctx.fillRect(320 + i * 46, 280, 30, 3);
    }
    // LOGIN button
    ctx.fillStyle = '#1455c8'; ctx.fillRect(452, 330, 120, 42);
    ctx.fillStyle = '#fff'; ctx.font = 'bold 20px sans-serif'; ctx.textAlign = 'center';
    ctx.fillText('LOGIN', 512, 358);
    ctx.fillStyle = '#78a7ea'; ctx.font = '18px sans-serif';
    ctx.fillText('Forgot Password?', 512, 404);
    ctx.fillStyle = '#d8e2f2'; ctx.font = 'bold 17px sans-serif';
    ctx.fillText('ZACK D FILMS', 512, 548);
    if (status === 'fail') {
      ctx.fillStyle = 'rgba(10,14,28,0.78)'; ctx.fillRect(318, 180, 388, 220);
      ctx.fillStyle = '#ff3a48'; ctx.beginPath(); ctx.arc(512, 232, 26, 0, Math.PI*2); ctx.fill();
      ctx.strokeStyle = '#fff'; ctx.lineWidth = 6; ctx.beginPath();
      ctx.moveTo(502, 222); ctx.lineTo(522, 242); ctx.moveTo(522, 222); ctx.lineTo(502, 242); ctx.stroke();
      ctx.fillStyle = '#fff'; ctx.font = 'bold 26px sans-serif';
      ctx.fillText('Login Failed', 512, 292);
      ctx.font = '19px sans-serif'; ctx.fillText('Incorrect Password', 512, 324);
      ctx.fillStyle = '#1455c8'; ctx.fillRect(432, 344, 160, 36);
      ctx.fillStyle = '#fff'; ctx.font = 'bold 17px sans-serif'; ctx.fillText('OK', 512, 369);
    }
    if (status === 'right') {
      ctx.fillStyle = '#24f36b'; ctx.font = 'bold 40px sans-serif'; ctx.fillText('✓', 746, 284);
    }
    if (ms !== null) {
      ctx.fillStyle = '#ff3344'; ctx.font = 'bold 44px sans-serif'; ctx.textAlign = 'right';
      ctx.fillText(`${ms} ms  ◎`, 1000, 200);
      ctx.fillStyle = '#ff3344';
      ctx.fillRect(996, 214, 4, 60);
      ctx.beginPath(); ctx.moveTo(998, 274); ctx.lineTo(988, 254); ctx.lineTo(1008, 254); ctx.fill();
    }
  });
}

export function browserTexture(seed = 1) {
  return canvasTexture(1024, 576, (ctx, w, h) => {
    ctx.fillStyle = '#d7dbe2'; ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#f4f5f7'; ctx.fillRect(0, 0, w, 44);
    ctx.fillStyle = '#384152'; ctx.font = '18px sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('ZACK D FILMS - Sign In   ×', 28, 29);
    ctx.fillStyle = '#e9ebef'; ctx.fillRect(0, 52, w, 40);
    ctx.fillStyle = '#4c5666'; ctx.font = '17px sans-serif';
    ctx.fillText('←  →  ⟳    www.ZackDFilms.com', 28, 79);
    const ui = uiTexture({ password: 'A', status: 'right' });
    ctx.drawImage(ui.image, 60, 100, 904, 470);
  });
}

// ---- models ----------------------------------------------------------------
export function makeGate() {
  const g = new THREE.Group();
  const metal = mat(C.metal, { roughness: 0.32, metalness: 0.82 });
  const dark = mat(C.metalDark, { roughness: 0.4, metalness: 0.7 });
  // posts and top beam
  const postGeo = new THREE.BoxGeometry(0.42, 4.8, 0.75);
  const left = new THREE.Mesh(postGeo, metal); left.position.set(-2.05, 0.4, 0);
  const right = new THREE.Mesh(postGeo, metal); right.position.set(2.05, 0.4, 0);
  g.add(left, right);
  const top = new THREE.Mesh(new THREE.BoxGeometry(4.5, 0.42, 0.85), metal);
  top.position.set(0, 2.95, 0); g.add(top);
  // pistons
  for (let i = 0; i < 5; i++) {
    const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 1.3, 12), mat(0xd8dde6, { metalness: 0.95, roughness: 0.12 }));
    rod.position.set(-1.45 + i * 0.72, 2.2, -0.05);
    g.add(rod);
  }
  // front control box
  const box = new THREE.Mesh(new THREE.BoxGeometry(3.5, 2.0, 0.38), metal);
  box.position.set(0, 0.5, 0.5); g.add(box);
  const screenMat = new THREE.MeshBasicMaterial({ map: gateScreenTexture('idle'), toneMapped: false });
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(2.15, 1.05), screenMat);
  screen.position.set(0, 0.85, 0.705); g.add(screen);
  // status light strips
  const strips = new THREE.Group();
  for (const side of [-1, 1]) {
    const strip = new THREE.Mesh(new THREE.BoxGeometry(0.07, 3.5, 0.08), mat(0x101820, { emissive: 0x000000 }));
    strip.position.set(side * 1.78, 0.3, 0.42); strips.add(strip);
  }
  g.add(strips);
  // rivets
  for (let y = -1.7; y <= 2.6; y += 0.55) {
    for (const x of [-2.05, 2.05]) {
      const rivet = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.03, 8), dark);
      rivet.rotation.x = Math.PI / 2; rivet.position.set(x, y, 0.39); g.add(rivet);
    }
  }
  // number badge
  const badge = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.42), new THREE.MeshBasicMaterial({ map: badgeTexture(1), toneMapped: false }));
  badge.position.set(1.62, 2.2, 0.72); g.add(badge);
  g.userData = { screen, screenMat, strips, badge, badgeMat: badge.material };
  return g;
}

export function setGateState(gate, state, number) {
  const u = gate.userData;
  u.screenMat.map?.dispose();
  u.screenMat.map = gateScreenTexture(state);
  u.screenMat.needsUpdate = true;
  const color = state === 'pass' || state === 'timer' ? C.green : state === 'fail' ? C.red : 0x101820;
  for (const strip of u.strips.children) {
    strip.material.emissive.setHex(color);
    strip.material.emissiveIntensity = color === 0x101820 ? 0 : 1.4;
  }
  if (number) {
    u.badgeMat.map?.dispose();
    u.badgeMat.map = badgeTexture(number);
    u.badgeMat.needsUpdate = true;
  }
}

export function makeConveyor(length = 46) {
  const g = new THREE.Group();
  const top = new THREE.Mesh(new THREE.BoxGeometry(3.4, 0.35, length), mat(C.track, { roughness: 0.12, metalness: 0.8 }));
  top.position.set(0, -2.1, -length/2 + 8); g.add(top);
  for (const side of [-1, 1]) {
    const wall = new THREE.Mesh(new THREE.BoxGeometry(0.35, 1.1, length), mat(C.rail, { roughness: 0.28, metalness: 0.45 }));
    wall.position.set(side * 1.9, -2.35, -length/2 + 8); g.add(wall);
    const rail = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.09, length), mat(0xc6d3e8, { metalness: 0.95, roughness: 0.1 }));
    rail.position.set(side * 1.55, -1.88, -length/2 + 8); g.add(rail);
    for (let z = -length + 8; z < 10; z += 1.8) {
      const rivet = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), mat(0x9fb0c4, { metalness: 0.9, roughness: 0.2 }));
      rivet.position.set(side * 2.08, -2.35, z); g.add(rivet);
    }
  }
  return g;
}

export function makeHacker() {
  const g = new THREE.Group();
  const dark = mat(0x0a0c14, { roughness: 0.95 });
  const torso = new THREE.Mesh(new THREE.CapsuleGeometry(0.62, 1.15, 4, 12), dark);
  torso.position.y = 0.9; g.add(torso);
  const hood = new THREE.Mesh(new THREE.SphereGeometry(0.5, 16, 12), dark);
  hood.scale.set(1, 1.15, 1); hood.position.y = 2.05; g.add(hood);
  const face = new THREE.Mesh(new THREE.SphereGeometry(0.32, 12, 10), mat(0x151923, { roughness: 1 }));
  face.position.set(0, 2.0, 0.34); g.add(face);
  return g;
}

export function makeHamster() {
  const g = new THREE.Group();
  const fur = mat(0xb99168, { roughness: 1 });
  const furGrey = mat(0x8d8f93, { roughness: 1 });
  const pink = mat(0xf0a4ad, { roughness: 0.9 });
  const body = new THREE.Mesh(new THREE.SphereGeometry(0.42, 16, 12), fur);
  body.scale.set(1, 0.85, 1.25); body.position.y = 0.34; g.add(body);
  const patch = new THREE.Mesh(new THREE.SphereGeometry(0.3, 14, 10), furGrey);
  patch.scale.set(1, 0.5, 1); patch.position.set(0, 0.56, 0.05); g.add(patch);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.31, 16, 12), fur);
  head.position.set(0, 0.55, 0.42); g.add(head);
  for (const s of [-1, 1]) {
    const ear = new THREE.Mesh(new THREE.SphereGeometry(0.17, 12, 10), fur);
    ear.scale.set(1, 1.25, 0.45); ear.position.set(s * 0.25, 0.78, 0.36); g.add(ear);
    const inner = new THREE.Mesh(new THREE.SphereGeometry(0.12, 12, 10), pink);
    inner.scale.set(1, 1.2, 0.4); inner.position.set(s * 0.25, 0.79, 0.43); g.add(inner);
    const eye = new THREE.Mesh(new THREE.SphereGeometry(0.045, 8, 8), mat(0x080808, { roughness: 0.2 }));
    eye.position.set(s * 0.13, 0.58, 0.68); g.add(eye);
    const paw = new THREE.Mesh(new THREE.SphereGeometry(0.09, 8, 8), fur);
    paw.position.set(s * 0.26, 0.12, 0.42); g.add(paw);
  }
  const nose = new THREE.Mesh(new THREE.SphereGeometry(0.045, 8, 8), mat(0x3a2020));
  nose.position.set(0, 0.49, 0.72); g.add(nose);
  return g;
}

export function makeOfficeMan() {
  const g = new THREE.Group();
  const skin = mat(0xd7a68a, { roughness: 0.85 });
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.42, 18, 14), skin);
  head.scale.set(1, 1.18, 1); head.position.y = 2.15; g.add(head);
  const shirt = new THREE.Mesh(new THREE.CapsuleGeometry(0.62, 1.0, 4, 12), mat(0x1a50d8, { roughness: 0.75 }));
  shirt.position.y = 0.85; g.add(shirt);
  const trim = new THREE.Mesh(new THREE.TorusGeometry(0.55, 0.06, 8, 20), mat(0x0b1020));
  trim.rotation.x = Math.PI / 2; trim.position.y = 1.57; g.add(trim);
  return g;
}

export function makeMonitor(texture, width = 3.6, height = 2.05) {
  const g = new THREE.Group();
  const bezel = new THREE.Mesh(new THREE.BoxGeometry(width + 0.18, height + 0.18, 0.12), mat(0x0a0d14, { roughness: 0.5 }));
  g.add(bezel);
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(width, height), new THREE.MeshBasicMaterial({ map: texture, toneMapped: false }));
  screen.position.z = 0.07; g.add(screen);
  const stand = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.7, 0.25), mat(0x11151d));
  stand.position.y = -height/2 - 0.42; g.add(stand);
  const foot = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.09, 0.8), mat(0x151a24));
  foot.position.y = -height/2 - 0.78; g.add(foot);
  g.userData = { screen };
  return g;
}
