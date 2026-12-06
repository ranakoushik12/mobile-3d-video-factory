import * as THREE from './vendor/three.module.js';
import {
  C, mat, makeLetterUnit, makeGate, setGateState, makeConveyor,
  makeHacker, makeHamster, makeMonitor, codeTexture, uiTexture, topicCardTexture,
} from './geometry.js';

const canvas = document.getElementById('view');
const timerEl = document.getElementById('timer');
const compareEl = document.getElementById('compare');

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.25;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(38, 9 / 16, 0.1, 200);

export function initViewport(width, height) {
  renderer.setSize(width, height, false);
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
}
initViewport(720, 1280);

scene.add(new THREE.HemisphereLight(0xdff6ff, 0x1b2b48, 2.2));
const sun = new THREE.DirectionalLight(0xffffff, 2.0);
sun.position.set(4, 9, 8); scene.add(sun);
const rim = new THREE.DirectionalLight(0x7fd6ff, 1.3);
rim.position.set(-6, 3, -8); scene.add(rim);

// --- STUDIO SET (Bright Cyan Conveyor + Scanner Gates + Giant 3D Letters) ---
const studio = new THREE.Group(); scene.add(studio);
function gradientTexture() {
  const cv = document.createElement('canvas'); cv.width = 64; cv.height = 512;
  const ctx = cv.getContext('2d');
  const g = ctx.createLinearGradient(0, 0, 0, 512);
  g.addColorStop(0, '#009ed0'); g.addColorStop(0.45, '#20c4ee');
  g.addColorStop(0.72, '#7de4f8'); g.addColorStop(1, '#1ba7d6');
  ctx.fillStyle = g; ctx.fillRect(0, 0, 64, 512);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const backdrop = new THREE.Mesh(
  new THREE.PlaneGeometry(120, 70),
  new THREE.MeshBasicMaterial({ map: gradientTexture(), toneMapped: false }),
);
backdrop.position.set(0, 4, -48); studio.add(backdrop);

const studioFloor = new THREE.Mesh(
  new THREE.PlaneGeometry(120, 120),
  mat(0x0a1626, { roughness: 0.16, metalness: 0.55 }),
);
studioFloor.rotation.x = -Math.PI / 2; studioFloor.position.y = -2.5; studio.add(studioFloor);
studio.add(makeConveyor());

const gates = [];
for (let i = 0; i < 6; i++) {
  const gate = makeGate();
  gate.position.set(0, -1.75, -i * 4.6);
  gate.scale.setScalar(i === 0 ? 1 : 0.98);
  studio.add(gate); gates.push(gate);
}

const wordPanel = new THREE.Mesh(
  new THREE.BoxGeometry(16, 4.4, 0.3),
  mat(0x263038, { roughness: 0.5, metalness: 0.3 }),
);
wordPanel.position.set(0, 1.3, -9); studio.add(wordPanel);
const wordGroup = new THREE.Group(); studio.add(wordGroup);
function setWord(text) {
  wordGroup.clear();
  const clean = (text || 'PASSWORD').replace(/[^A-Za-z0-9]/g, '').slice(0, 8) || 'SCIENCE';
  const spacing = 1.1;
  [...clean].forEach((ch, i) => {
    const u = makeLetterUnit(ch, { scale: 2.35 });
    u.position.set((i - (clean.length - 1) / 2) * spacing, 0.9, -8.6);
    wordGroup.add(u);
  });
}
setWord('PASSWORD');

const letterSlot = new THREE.Group(); studio.add(letterSlot);
const letterCache = new Map();
function setStudioLetter(ch, z, scale = 1.15) {
  letterSlot.clear();
  if (!ch) return;
  if (!letterCache.has(ch)) letterCache.set(ch, makeLetterUnit(ch, { scale }));
  const unit = letterCache.get(ch);
  unit.scale.setScalar(scale);
  unit.position.set(0, -1.78, z);
  letterSlot.add(unit);
}

// --- DARK CYBER ROOM SET (Monitors + SIGN IN UI + Keyboard + Hacker + Mascot) ---
const room = new THREE.Group(); scene.add(room);
const roomFloor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), mat(0x0a1024, { roughness: 0.7 }));
roomFloor.rotation.x = -Math.PI / 2; roomFloor.position.y = -2.6; room.add(roomFloor);
const backWall = new THREE.Mesh(new THREE.PlaneGeometry(40, 22), mat(0x0a1430, { roughness: 0.9 }));
backWall.position.set(0, 4, -9); room.add(backWall);
const desk = new THREE.Mesh(new THREE.BoxGeometry(11, 0.35, 4.4), mat(0x0c1223, { roughness: 0.28, metalness: 0.4 }));
desk.position.set(0, -1.1, 1.5); room.add(desk);
const keyboard = new THREE.Mesh(new THREE.BoxGeometry(3.4, 0.12, 1.15), mat(0x1a2233, { roughness: 0.6 }));
keyboard.position.set(-0.6, -0.86, 1.9); room.add(keyboard);
for (let r = 0; r < 4; r++) {
  for (let c = 0; c < 14; c++) {
    const key = new THREE.Mesh(new THREE.BoxGeometry(0.19, 0.05, 0.18), mat(0x394457, { roughness: 0.7 }));
    key.position.set(-2.0 + c * 0.22, -0.78, 1.52 + r * 0.23); room.add(key);
  }
}
const mouse = new THREE.Mesh(new THREE.SphereGeometry(0.25, 12, 8), mat(0x202839, { roughness: 0.4 }));
mouse.scale.set(1, 0.45, 1.45); mouse.position.set(1.8, -0.85, 2.0); room.add(mouse);

for (let i = 0; i < 3; i++) {
  const m = makeMonitor(codeTexture(i + 1), 3.2, 1.9);
  m.position.set(-4.2 + i * 4.2, 1.1 + (i === 1 ? 0.9 : 0), -2.2 - (i === 1 ? 1 : 0));
  m.rotation.y = (i - 1) * 0.12;
  room.add(m);
}
const uiMonitor = makeMonitor(uiTexture({ password: '', status: 'idle' }), 4.6, 2.6);
uiMonitor.position.set(0, 0.9, 0.1); room.add(uiMonitor);
const uiMonitorMat = uiMonitor.userData.screen.material;

const hacker = makeHacker(); hacker.position.set(0, -2.5, 4.2); room.add(hacker);
const hamster = makeHamster(); hamster.position.set(2.2, -0.94, 1.9); hamster.scale.setScalar(1.35); room.add(hamster);
const lampArm = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 2.2, 8), mat(0x2a3140, { metalness: 0.8 }));
lampArm.position.set(-4.4, 0.9, -1); lampArm.rotation.z = 0.5; room.add(lampArm);
const lampShade = new THREE.Mesh(
  new THREE.ConeGeometry(0.55, 0.5, 16, 1, true),
  mat(0xcfd6e2, { metalness: 0.7, side: THREE.DoubleSide }),
);
lampShade.position.set(-3.8, 1.85, -0.9); lampShade.rotation.z = -0.4; room.add(lampShade);
const lampLight = new THREE.PointLight(0xd8e8ff, 12, 12, 2); lampLight.position.set(-3.7, 1.6, -0.5); room.add(lampLight);
const screenGlow = new THREE.PointLight(0x2f7dff, 9, 14, 2); screenGlow.position.set(0, 1.2, -1.2); room.add(screenGlow);

const uiCache = new Map();
function setRoomScreen(opts) {
  const key = JSON.stringify(opts);
  if (!uiCache.has(key)) {
    uiCache.set(key, opts.topicMode
      ? topicCardTexture(opts.headline, opts.subtitle, opts.accent)
      : uiTexture(opts));
  }
  uiMonitorMat.map = uiCache.get(key);
  uiMonitorMat.needsUpdate = true;
}

function setTimer(text, x = 50, y = 48) {
  timerEl.textContent = text;
  timerEl.style.display = text ? 'block' : 'none';
  timerEl.style.left = x + '%';
  timerEl.style.top = y + '%';
}

function setCompare(on) {
  compareEl.style.display = on ? 'block' : 'none';
  if (on && !compareEl.innerHTML) {
    compareEl.innerHTML = `
      <div class="cmp" style="left:24%"><b>2 ms</b><span>▼</span></div>
      <div class="cmp" style="left:50%"><b>6 ms</b><span>▼</span></div>
      <div class="cmp" style="left:76%"><b>17 ms</b><span>▼</span></div>`;
  }
}

let SHOTS = [];
let DURATION = 12.0;

function buildDynamicShots(timings) {
  const scenes = timings.scenes || [];
  DURATION = Number(timings.total_video_duration_sec || timings.total_audio_duration_sec || 12.0);
  const isCyber = scenes.some((s) =>
    ['timing_gate', 'cyber_room', 'energy_core'].includes(s.visual_preset)
    || /password|delay|hacker|login|timing/i.test(s.narration || ''),
  );
  setWord(isCyber ? 'PASSWORD' : (scenes[0]?.prop_label || 'SCIENCE'));

  const subShots = [];
  scenes.forEach((sc, idx) => {
    const start = Number(sc.start_sec);
    const end = Number(sc.end_sec);
    const span = Math.max(0.5, end - start);

    if (isCyber) {
      if (idx === 0) {
        // Scene 1: Over-shoulder Dark Cyber Room -> Giant PASSWORD panel -> Conveyor letters
        const t1 = start + span * 0.42;
        const t2 = start + span * 0.72;
        subShots.push({ t: start, dur: t1 - start, set: 'room', shot: 'wide', state: 'idle' });
        subShots.push({ t: t1, dur: t2 - t1, set: 'studio', shot: 'word', state: 'idle' });
        subShots.push({ t: t2, dur: end - t2, set: 'studio', shot: 'track', letter: 'S', state: 'idle' });
      } else if (idx === scenes.length - 1) {
        // Final Scene: 17 ms hacker -> Multi-gate compare -> Solved AVOCADO2 + hamster bump
        const t1 = start + span * 0.35;
        const t2 = start + span * 0.68;
        subShots.push({ t: start, dur: t1 - start, set: 'studio', shot: 'compare', letter: 'A', state: 'pass', badge: 2 });
        subShots.push({ t: t1, dur: t2 - t1, set: 'room', shot: 'ui', state: 'cracked', ms: 17 });
        subShots.push({ t: t2, dur: end - t2, set: 'room', shot: 'bump', state: 'cracked' });
      } else {
        // Middle Mechanism Scene: Red Fail Gate -> Login Failed UI -> Green Pass Gate -> 2 ms Timer
        const q = span / 4.0;
        subShots.push({ t: start, dur: q, set: 'studio', shot: 'gate', letter: 'P', state: 'fail', badge: 1 });
        subShots.push({ t: start + q, dur: q, set: 'room', shot: 'ui', state: 'fail' });
        subShots.push({ t: start + q * 2, dur: q, set: 'studio', shot: 'symmetry', letter: 'A', state: 'pass', badge: 1 });
        subShots.push({ t: start + q * 3, dur: end - (start + q * 3), set: 'studio', shot: 'timer', letter: 'A', state: 'timer', badge: 1 });
      }
    } else {
      // Generalized multi-cut studio sequence for non-cyber topics
      const t1 = start + span * 0.5;
      const letters = (sc.prop_label || 'FACT').replace(/[^A-Z0-9]/gi, '');
      const ch = letters[0] || 'A';
      subShots.push({
        t: start, dur: t1 - start, set: 'studio',
        shot: idx % 2 === 0 ? 'word' : 'gate',
        letter: ch, state: idx === scenes.length - 1 ? 'pass' : 'timer', badge: idx + 1,
      });
      subShots.push({
        t: t1, dur: end - t1, set: 'room', shot: 'ui',
        topicMode: true, headline: sc.prop_label || `STEP ${idx + 1}`,
        subtitle: sc.narration, accent: sc.accent_color || '#00d4ff',
      });
    }
  });
  SHOTS = subShots;
}

const tmpLook = new THREE.Vector3();
function lerp(a, b, k) { return a + (b - a) * Math.min(1, Math.max(0, k)); }

function placeCamera(shot, local) {
  const k = Math.min(1, local / Math.max(0.01, shot.dur || 1));
  let p, look;
  switch (shot.shot) {
    case 'wide': p = [lerp(2.6, 1.3, k), lerp(1.5, 1.25, k), lerp(7.2, 5.2, k)]; look = [0, 0.7, -0.4]; break;
    case 'word': p = [lerp(0.8, 0.1, k), 0.5, lerp(8.2, 6.6, k)]; look = [0, 1.1, -8.6]; break;
    case 'track': p = [lerp(0.5, 0.0, k), -0.95, lerp(6.8, 5.4, k)]; look = [0, -1.5, -7]; break;
    case 'gate': p = [lerp(0.55, 0.0, k), -0.25, lerp(6.1, 4.9, k)]; look = [0, -0.1, 0]; break;
    case 'symmetry': p = [0, -0.55, lerp(11.6, 9.4, k)]; look = [0, -0.75, -12]; break;
    case 'timer': p = [0, -0.35, lerp(5.6, 4.8, k)]; look = [0, 0.3, 0]; break;
    case 'compare': p = [lerp(-0.4, 0.2, k), -1.05, lerp(10.8, 8.6, k)]; look = [0, -1.5, -9]; break;
    case 'ui': p = [lerp(0.55, 0, k), 0.9, lerp(5.1, 4.2, k)]; look = [0, 0.9, 0.1]; break;
    case 'bump': p = [1.55, 0.42, lerp(3.6, 3.2, k)]; look = [2.0, 0.0, 1.9]; break;
    default: p = [0, 0, 8]; look = [0, 0, 0];
  }
  camera.position.set(...p);
  tmpLook.set(...look);
  camera.lookAt(tmpLook);
}

function updateScene(shot, local) {
  const k = Math.min(1, local / Math.max(0.01, shot.dur || 1));
  studio.visible = shot.set === 'studio';
  room.visible = shot.set === 'room';

  if (shot.set === 'studio') {
    const showWord = shot.shot === 'word';
    wordGroup.visible = showWord;
    wordPanel.visible = showWord;

    const ch = showWord ? '' : (shot.letter || '');
    const z = shot.shot === 'gate' ? lerp(2.2, -0.5, k) : lerp(3.8, -1.2, k);
    setStudioLetter(ch, z, 1.2);

    gates.forEach((g, i) => {
      const st = i === 0
        ? (shot.state || 'idle')
        : (shot.shot === 'symmetry' || shot.shot === 'compare' ? (i % 2 ? 'pass' : 'fail') : 'idle');
      const num = (shot.badge || 1) + i;
      if (g.userData._st !== st || g.userData._num !== num) {
        setGateState(g, st, num);
        g.userData._st = st; g.userData._num = num;
      }
    });

    if (shot.shot === 'timer') {
      const steps = [2, 6, 12, 18];
      setTimer(`${steps[Math.min(3, Math.floor(k * 4))]} ms  ◎`, 50, 48);
    } else {
      setTimer('');
    }
    setCompare(shot.shot === 'compare');
  } else {
    setStudioLetter('', 0);
    setTimer('');
    setCompare(false);
    if (shot.topicMode) {
      setRoomScreen(shot);
    } else {
      setRoomScreen({
        status: shot.state || 'idle',
        password: shot.state === 'right' ? 'A' : '',
        ms: shot.ms ?? null,
        cracked: shot.state === 'cracked',
      });
    }
    if (shot.shot === 'bump') {
      hamster.rotation.y = lerp(0, -0.7, k);
      hamster.position.x = lerp(2.2, 1.85, k);
    } else {
      hamster.rotation.y = 0;
      hamster.position.x = 2.2;
    }
  }
}

window.loadTimings = (timings) => {
  buildDynamicShots(timings);
  window.setTime(0);
};

window.setTime = (t) => {
  if (!SHOTS.length) return;
  const clamped = Math.max(0, Math.min(DURATION - 0.001, t));
  let active = SHOTS[0];
  for (let i = 0; i < SHOTS.length; i++) {
    if (clamped >= SHOTS[i].t) active = SHOTS[i];
    else break;
  }
  const local = clamped - active.t;
  placeCamera(active, local);
  updateScene(active, local);
  renderer.render(scene, camera);
};

window.initViewport = initViewport;
