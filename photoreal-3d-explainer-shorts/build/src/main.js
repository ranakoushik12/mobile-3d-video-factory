import * as THREE from '../vendor/three.module.js';
import { C, mat, makeGlyph, makeLetterUnit, makeGate, setGateState, makeConveyor, makeHacker, makeHamster, makeOfficeMan, makeMonitor, codeTexture, uiTexture, browserTexture, badgeTexture } from './geometry.js';
import { CAPTIONS, SHOTS, DURATION, shotAt, captionAt } from './timeline.js';

const stage = document.getElementById('stage');
const canvas = document.getElementById('view');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.25;
renderer.shadowMap.enabled = false;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(38, 9 / 16, 0.1, 200);

function resize() {
  const w = stage.clientWidth || window.innerWidth, h = stage.clientHeight || window.innerHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
window.addEventListener('resize', resize);
resize();

scene.add(new THREE.HemisphereLight(0xdff6ff, 0x1b2b48, 2.1));
const sun = new THREE.DirectionalLight(0xffffff, 2.0);
sun.position.set(4, 9, 8); scene.add(sun);
const rim = new THREE.DirectionalLight(0x7fd6ff, 1.2);
rim.position.set(-6, 3, -8); scene.add(rim);

// ---------------------------------------------------------------- STUDIO ---
const studio = new THREE.Group(); scene.add(studio);
function gradientTexture() {
  const cv = document.createElement('canvas'); cv.width = 64; cv.height = 512;
  const ctx = cv.getContext('2d');
  const g = ctx.createLinearGradient(0, 0, 0, 512);
  g.addColorStop(0, '#009ed0'); g.addColorStop(0.45, '#20c4ee'); g.addColorStop(0.72, '#7de4f8'); g.addColorStop(1, '#1ba7d6');
  ctx.fillStyle = g; ctx.fillRect(0, 0, 64, 512);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const backdrop = new THREE.Mesh(new THREE.PlaneGeometry(120, 70), new THREE.MeshBasicMaterial({ map: gradientTexture(), toneMapped: false }));
backdrop.position.set(0, 4, -48); studio.add(backdrop);
const studioFloor = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), mat(0x0a1626, { roughness: 0.16, metalness: 0.55 }));
studioFloor.rotation.x = -Math.PI / 2; studioFloor.position.y = -2.5; studio.add(studioFloor);
const conveyor = makeConveyor(); studio.add(conveyor);

const gates = [];
for (let i = 0; i < 6; i++) {
  const gate = makeGate();
  gate.position.set(0, -1.75, -i * 4.6);
  gate.scale.setScalar(i === 0 ? 1 : 0.98);
  studio.add(gate); gates.push(gate);
}
const studioUI = new THREE.Group();
const uiPanel = new THREE.Mesh(new THREE.PlaneGeometry(5.4, 3.0), new THREE.MeshBasicMaterial({ map: uiTexture({ password: 'PASSWORD' }), toneMapped: false }));
uiPanel.position.set(0, 2.1, -16); studioUI.add(uiPanel);
studio.add(studioUI);

// giant word PASSWORD as blue 3D letters on a dark panel
const wordPanel = new THREE.Mesh(new THREE.BoxGeometry(16, 4.4, 0.3), mat(0x263038, { roughness: 0.5, metalness: 0.3 }));
wordPanel.position.set(0, 1.3, -9); studio.add(wordPanel);
const wordGroup = new THREE.Group(); studio.add(wordGroup);
let wordUnits = [];
function buildWord(text) {
  wordUnits.forEach((u) => wordGroup.remove(u)); wordUnits = [];
  const spacing = 1.1;
  [...text].forEach((ch, i) => {
    const u = makeLetterUnit(ch, { scale: 2.5 });
    u.position.set((i - (text.length - 1) / 2) * spacing, 0.9, -8.6);
    wordGroup.add(u); wordUnits.push(u);
  });
}
buildWord('PASSWORD');

const macro8 = new THREE.Group(); studio.add(macro8);
const big8 = makeGlyph('8', mat(0x14a8ec, { roughness: 0.3, metalness: 0.15, emissive: 0x063c66, emissiveIntensity: 0.6 }));
big8.scale.setScalar(14); big8.position.set(0, 0, -6); macro8.add(big8);
for (const [x, col] of [[-8, C.green], [8, C.blueLetter]]) {
  const bar = new THREE.Mesh(new THREE.BoxGeometry(1.4, 24, 0.4), new THREE.MeshBasicMaterial({ color: col }));
  bar.position.set(x, 0, -6.3); macro8.add(bar);
}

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

// ------------------------------------------------------------------ ROOM ---
const room = new THREE.Group(); scene.add(room);
const roomFloor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), mat(0x0a1024, { roughness: 0.7 }));
roomFloor.rotation.x = -Math.PI / 2; roomFloor.position.y = -2.6; room.add(roomFloor);
const backWall = new THREE.Mesh(new THREE.PlaneGeometry(40, 22), mat(0x0a1430, { roughness: 0.9 }));
backWall.position.set(0, 4, -9); room.add(backWall);
const desk = new THREE.Mesh(new THREE.BoxGeometry(11, 0.35, 4.4), mat(0x0c1223, { roughness: 0.28, metalness: 0.4 }));
desk.position.set(0, -1.1, 1.5); room.add(desk);
const keyboard = new THREE.Mesh(new THREE.BoxGeometry(3.4, 0.12, 1.15), mat(0x1a2233, { roughness: 0.6 }));
keyboard.position.set(-0.6, -0.86, 1.9); room.add(keyboard);
for (let r = 0; r < 4; r++) for (let c = 0; c < 14; c++) {
  const key = new THREE.Mesh(new THREE.BoxGeometry(0.19, 0.05, 0.18), mat(0x394457, { roughness: 0.7 }));
  key.position.set(-2.0 + c * 0.22, -0.78, 1.52 + r * 0.23); room.add(key);
}
const mouse = new THREE.Mesh(new THREE.SphereGeometry(0.25, 12, 8), mat(0x202839, { roughness: 0.4 }));
mouse.scale.set(1, 0.45, 1.45); mouse.position.set(1.8, -0.85, 2.0); room.add(mouse);

const codeScreens = [];
for (let i = 0; i < 3; i++) {
  const m = makeMonitor(codeTexture(i + 1), 3.2, 1.9);
  m.position.set(-4.2 + i * 4.2, 1.1 + (i === 1 ? 0.9 : 0), -2.2 - (i === 1 ? 1 : 0));
  m.rotation.y = (i - 1) * 0.12;
  room.add(m); codeScreens.push(m);
}
const uiMonitor = makeMonitor(uiTexture({ password: '', status: 'idle' }), 4.6, 2.6);
uiMonitor.position.set(0, 0.9, 0.1); room.add(uiMonitor);
const uiMonitorMat = uiMonitor.userData.screen.material;

const hacker = makeHacker(); hacker.position.set(0, -2.5, 4.2); room.add(hacker);
const hamster = makeHamster(); hamster.position.set(2.2, -0.94, 1.9); hamster.scale.setScalar(1.35); room.add(hamster);
const lampArm = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 2.2, 8), mat(0x2a3140, { metalness: 0.8 }));
lampArm.position.set(-4.4, 0.9, -1); lampArm.rotation.z = 0.5; room.add(lampArm);
const lampShade = new THREE.Mesh(new THREE.ConeGeometry(0.55, 0.5, 16, 1, true), mat(0xcfd6e2, { metalness: 0.7, side: THREE.DoubleSide }));
lampShade.position.set(-3.8, 1.85, -0.9); lampShade.rotation.z = -0.4; room.add(lampShade);
const lampLight = new THREE.PointLight(0xd8e8ff, 12, 12, 2); lampLight.position.set(-3.7, 1.6, -0.5); room.add(lampLight);
const screenGlow = new THREE.PointLight(0x2f7dff, 9, 14, 2); screenGlow.position.set(0, 1.2, -1.2); room.add(screenGlow);

// ---------------------------------------------------------------- OFFICE ---
const office = new THREE.Group(); scene.add(office);
const officeWall = new THREE.Mesh(new THREE.PlaneGeometry(30, 18), mat(0x8fb4d6, { roughness: 0.9 }));
officeWall.position.set(0, 4, -8); office.add(officeWall);
const officeFloor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), mat(0x9fb8ce, { roughness: 0.8 }));
officeFloor.rotation.x = -Math.PI / 2; officeFloor.position.y = -2.6; office.add(officeFloor);
for (const x of [-4.5, 4.5]) {
  const cab = new THREE.Mesh(new THREE.BoxGeometry(2.4, 6, 1.2), mat(0xc6d7e5, { roughness: 0.7 }));
  cab.position.set(x, 0.4, -7); office.add(cab);
}
const officeDesk = new THREE.Mesh(new THREE.BoxGeometry(6, 0.3, 3), mat(0xb9c9d8, { roughness: 0.6 }));
officeDesk.position.set(0, -1.2, 1); office.add(officeDesk);
const man = makeOfficeMan(); man.position.set(0, -2.5, -0.2); office.add(man);
const laptopBase = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.1, 1.5), mat(0x293445, { roughness: 0.4 }));
laptopBase.position.set(0, -1.0, 1.4); office.add(laptopBase);
const laptopLid = new THREE.Mesh(new THREE.BoxGeometry(2.2, 1.5, 0.1), mat(0x37445a, { roughness: 0.4 }));
laptopLid.position.set(0, -0.25, 0.72); laptopLid.rotation.x = -0.28; office.add(laptopLid);
office.add(new THREE.PointLight(0xdcefff, 18, 20, 2));

// -------------------------------------------------------- HTML OVERLAYS ---
const captionEl = document.getElementById('caption');
const timerEl = document.getElementById('timer');
const compareEl = document.getElementById('compare');
const progressEl = document.getElementById('progress');
const hintEl = document.getElementById('hint');

const cache = new Map();
function tex(key, make) { if (!cache.has(key)) cache.set(key, make()); return cache.get(key); }

function setUI({ password = '', status = 'idle', ms = null, cracked = false }) {
  uiMonitorMat.map = tex(`ui-${password}-${status}-${ms}-${cracked}`, () => uiTexture({ password, status, ms, cracked }));
  uiMonitorMat.needsUpdate = true;
}

function setTimer(text, x = 50, y = 46) {
  timerEl.textContent = text;
  timerEl.style.display = text ? 'block' : 'none';
  timerEl.style.left = x + '%';
  timerEl.style.top = y + '%';
}

let compareWasOn = false;
function setCompare(on) {
  if (on === compareWasOn) return;
  compareWasOn = on;
  compareEl.style.display = on ? 'block' : 'none';
  if (on) {
    compareEl.innerHTML = `
      <div class="cmp" style="left:26%"><b>2 ms</b><span>▼</span></div>
      <div class="cmp" style="left:50%"><b>6 ms</b><span>▼</span></div>
      <div class="cmp" style="left:76%"><b>15 ms</b><span>▼</span></div>`;
  }
}

const tmpLook = new THREE.Vector3();
function lerp(a, b, k) { return a + (b - a) * Math.min(1, Math.max(0, k)); }

function placeCamera(shot, local, t) {
  let p, look;
  const k = Math.min(1, local / Math.max(0.01, shot.dur || 1));
  switch (shot.shot) {
    case 'wide': p = [lerp(3.4, 2.4, k), lerp(1.5, 1.2, k), lerp(8.4, 7.2, k)]; look = [0, 0.6, -0.5]; break;
    case 'shoulder': p = [0.7, 1.45, 4.3]; look = [0, 0.9, 0]; break;
    case 'word': p = [lerp(0.7, 0.2, k), 0.4, lerp(8, 6.8, k)]; look = [0, 1.1, -8.6]; break;
    case 'track': p = [lerp(0.5, 0.0, k), -0.95, lerp(7, 5.8, k)]; look = [0, -1.5, -7]; break;
    case 'gate': p = [lerp(0.4, 0, k), -0.25, lerp(6.2, 5.1, k)]; look = [0, -0.1, 0]; break;
    case 'symmetry': p = [0, -0.55, lerp(12, 10.5, k)]; look = [0, -0.75, -12]; break;
    case 'timer': p = [0, -0.35, 5.4]; look = [0, 0.3, 0]; break;
    case 'macro': p = [0, 0, lerp(10, 8, k)]; look = [0, 0, -6]; break;
    case 'two': p = [lerp(5.8, 4.4, k), 0.5, 9]; look = [0, -0.4, -3]; break;
    case 'compare': p = [0, -1.15, lerp(11, 9, k)]; look = [0, -1.5, -9]; break;
    case 'ui': p = [lerp(0.5, 0, k), 0.9, lerp(5.2, 4.4, k)]; look = [0, 0.9, 0.1]; break;
    case 'office': p = [lerp(0.8, 0.2, k), 1.1, lerp(6.2, 5.0, k)]; look = [0, 0.9, -0.2]; break;
    case 'bump': p = [1.55, 0.4, 3.4]; look = [2.0, 0.0, 1.9]; break;
    default: p = [0, 0, 8]; look = [0, 0, 0];
  }
  camera.position.set(...p);
  tmpLook.set(...look);
  camera.lookAt(tmpLook);
}

function stateForShot(shot, local) {
  if (shot.set === 'studio') {
    // letters move along the belt; gate state from shot
    const k = Math.min(1, local / Math.max(0.01, shot.dur || 1));
    let ch = shot.letter || '';
    if (shot.shot === 'word') ch = '';
    if (shot.shot === 'macro') ch = '';
    if (shot.shot === 'compare' || shot.shot === 'timer') ch = shot.letter || '';
    const z = shot.shot === 'gate' ? lerp(2.4, -0.6, k) : lerp(4, -1.5, k);
    setStudioLetter(ch, z, shot.shot === 'macro' ? 1.4 : 1.2);
    gates.forEach((g, i) => {
      const st = i === 0 ? (shot.state || 'idle') : (shot.shot === 'symmetry' || shot.shot === 'compare' ? (i % 2 ? 'pass' : 'fail') : 'idle');
      if (g.userData._state !== st || g.userData._num !== (shot.badge || 1)) {
        setGateState(g, st, shot.badge ? shot.badge + i : i + 1);
        g.userData._state = st; g.userData._num = shot.badge || 1;
      }
    });
    macro8.visible = shot.shot === 'macro';
    wordGroup.visible = shot.shot === 'word';
    wordPanel.visible = shot.shot === 'word';
    studioUI.visible = shot.shot === 'word';
    // red timer digits
    if (shot.shot === 'timer') {
      const steps = [2, 6, 12, 18];
      setTimer(`${steps[Math.min(3, Math.floor(local / 0.75))]} ms  ◎`, 50, 55);
    } else setTimer('');
    setCompare(shot.shot === 'compare');
  } else {
    setStudioLetter('', 0);
    setTimer('');
    setCompare(false);
    if (shot.set === 'room') {
      let status = shot.state || 'idle', password = '', ms = null, cracked = !!shot.cracked;
      if (shot.state === 'right') password = 'A';
      if (shot.state === 'cracked') cracked = true;
      if (shot.ms) ms = shot.ms;
      setUI({ status, password, ms, cracked });
      if (shot.shot === 'bump') {
        const k = Math.min(1, local / 0.5);
        hamster.rotation.y = lerp(0, -0.7, k);
        hamster.position.x = lerp(2.2, 1.85, k);
      } else {
        hamster.rotation.y = 0; hamster.position.x = 2.2;
      }
    }
  }
  studio.visible = shot.set === 'studio';
  room.visible = shot.set === 'room';
  office.visible = shot.set === 'office';
}

function setTime(t) {
  t = Math.max(0, Math.min(DURATION - 0.001, t));
  let idx = 0;
  for (let i = 0; i < SHOTS.length; i++) { if (t >= SHOTS[i].t) idx = i; else break; }
  const shot = SHOTS[idx];
  const next = SHOTS[idx + 1];
  const dur = (next ? next.t : DURATION) - shot.t;
  const local = t - shot.t;
  const full = { ...shot, dur };
  placeCamera(full, local, t);
  stateForShot(full, local);
  const cap = captionAt(t);
  captionEl.textContent = cap;
  captionEl.style.opacity = cap ? '1' : '0';
  progressEl.style.width = (t / DURATION * 100) + '%';
  hintEl.textContent = `${t.toFixed(2)}s · ${shot.label}`;
}

// playback (performance.now based so seeking never shifts the clock)
const audio = document.getElementById('audio');
const playBtn = document.getElementById('play');
const slider = document.getElementById('slider');
let playing = false, baseT = 0, startMs = 0;
function currentTime() {
  return playing ? baseT + (performance.now() - startMs) / 1000 : baseT;
}
function tick() {
  if (playing) {
    const t = currentTime();
    if (t >= DURATION) { playing = false; baseT = DURATION - 0.01; setTime(baseT); playBtn.textContent = '▶ Play'; }
    else setTime(t);
  }
  renderer.render(scene, camera);
  requestAnimationFrame(tick);
}
tick();

window.seek = (t) => {
  playing = false; audio.pause();
  baseT = Math.max(0, Math.min(DURATION - 0.001, t));
  playBtn.textContent = '▶ Play';
  setTime(baseT);
  renderer.render(scene, camera);
  return baseT;
};
window.play = () => {
  if (playing) return;
  baseT = currentTime();
  if (baseT >= DURATION - 0.01) baseT = 0;
  startMs = performance.now(); playing = true;
  playBtn.textContent = '❚❚ Pause';
  audio.currentTime = baseT;
  audio.play().catch(() => {});
};
window.stop = () => {
  baseT = currentTime(); playing = false;
  playBtn.textContent = '▶ Play'; audio.pause();
};
window.getState = () => ({ t: currentTime(), playing });

const param = new URLSearchParams(location.search);
if (param.has('t')) window.seek(parseFloat(param.get('t')));
else setTime(0);

playBtn.addEventListener('click', () => { if (playing) window.stop(); else window.play(); });
slider.addEventListener('input', (e) => window.seek(parseFloat(e.target.value)));
setInterval(() => { if (playing) slider.value = String(Math.min(currentTime(), DURATION)); }, 100);

// ---- one-click WebM recorder: plays the whole timeline and downloads it ----
const recBtn = document.getElementById('record');
let recorder = null;
recBtn.addEventListener('click', () => {
  if (recorder && recorder.state === 'recording') { recorder.stop(); return; }
  const stream = canvas.captureStream(30);
  if (audio.captureStream) {
    const astream = audio.captureStream();
    astream.getAudioTracks().forEach((tr) => stream.addTrack(tr));
  }
  const types = ['video/webm;codecs=vp9,opus', 'video/webm;codecs=vp8,opus', 'video/webm'];
  const mime = types.find((x) => MediaRecorder.isTypeSupported(x)) || '';
  recorder = new MediaRecorder(stream, mime ? { mimeType: mime, videoBitsPerSecond: 8_000_000 } : undefined);
  const chunks = [];
  recorder.ondataavailable = (e) => { if (e.data.size) chunks.push(e.data); };
  recorder.onstop = () => {
    recBtn.textContent = '● Record'; recBtn.classList.remove('recording');
    const blob = new Blob(chunks, { type: 'video/webm' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = 'timing_attack.webm'; a.click();
    setTimeout(() => URL.revokeObjectURL(url), 5000);
  };
  recorder.start(250);
  recBtn.textContent = '■ Stop'; recBtn.classList.add('recording');
  window.seek(0);
  window.play();
  const guard = setInterval(() => {
    if (!recorder || recorder.state !== 'recording') { clearInterval(guard); return; }
    if (currentTime() >= DURATION - 0.02) { clearInterval(guard); recorder.stop(); }
  }, 200);
});
