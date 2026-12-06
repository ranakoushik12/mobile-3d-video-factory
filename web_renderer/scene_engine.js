import * as THREE from './vendor/three.module.js';
import {
  PALETTE, mat, makeLabStage, makeHeadphones, makeDspChip,
  makeWaveCollisionRig, makeHologramCore, makeTelemetryScreen, telemetryPanelTexture,
} from './geometry.js';

const canvas = document.getElementById('view');
const hudBadge = document.getElementById('hud-badge');
const hudMetric = document.getElementById('hud-metric');

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.2;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, 9 / 16, 0.1, 200);

export function initViewport(width, height) {
  renderer.setSize(width, height, false);
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
}
initViewport(720, 1280);

// Signature Obsidian Lab 3-Point Rim Lighting (Electric Cyan + Warm Amber + Overhead White)
scene.add(new THREE.HemisphereLight(0xd8f3ff, 0x090d1a, 1.4));
const keyLight = new THREE.DirectionalLight(0xffffff, 2.2);
keyLight.position.set(4, 9, 7); scene.add(keyLight);
const cyanRim = new THREE.DirectionalLight(0x00f0ff, 2.6);
cyanRim.position.set(-6, 3, -4); scene.add(cyanRim);
const amberRim = new THREE.DirectionalLight(0xffb020, 2.2);
amberRim.position.set(6, 2, -3); scene.add(amberRim);

const labStage = makeLabStage();
scene.add(labStage);

// Hero Diorama Assemblies
const acousticGroup = new THREE.Group();
scene.add(acousticGroup);
const headphones = makeHeadphones();
headphones.position.set(0, 0.4, 0);
acousticGroup.add(headphones);

const dspChip = makeDspChip();
dspChip.position.set(0, -0.75, 1.2);
acousticGroup.add(dspChip);

const waveRig = makeWaveCollisionRig(26);
waveRig.position.set(0, -0.05, 0.4);
acousticGroup.add(waveRig);

const holoGroup = new THREE.Group();
scene.add(holoGroup);
const holoCore = makeHologramCore();
holoCore.position.set(0, 0.45, 0);
holoGroup.add(holoCore);

// Glassmorphic 3D Telemetry Screen
const telemetryScreen = makeTelemetryScreen(2.7, 1.52);
telemetryScreen.position.set(0, 1.92, -2.2);
scene.add(telemetryScreen);

const panelCache = new Map();
function setScreenState(opts) {
  const key = JSON.stringify(opts);
  if (!panelCache.has(key)) {
    panelCache.set(key, telemetryPanelTexture(opts));
  }
  const m = telemetryScreen.userData.screenMat;
  m.map = panelCache.get(key);
  m.needsUpdate = true;
}

let SHOTS = [];
let DURATION = 14.0;
let ACTIVE_MODE = 'acoustic_wave';

function buildDynamicShots(timings) {
  const scenes = timings.scenes || [];
  DURATION = Number(timings.total_video_duration_sec || timings.total_audio_duration_sec || 14.0);
  const firstPreset = scenes[0]?.visual_preset || 'hologram_lab';
  const allText = scenes.map((s) => s.narration || '').join(' ');
  ACTIVE_MODE = (firstPreset === 'acoustic_wave' || /headphone|noise|sound|wave/i.test(allText))
    ? 'acoustic_wave'
    : 'hologram_lab';

  const subShots = [];
  scenes.forEach((sc, idx) => {
    const start = Number(sc.start_sec);
    const end = Number(sc.end_sec);
    const span = Math.max(0.6, end - start);
    const t1 = start + span * 0.34;
    const t2 = start + span * 0.68;

    if (ACTIVE_MODE === 'acoustic_wave') {
      if (idx === 0) {
        subShots.push({ t: start, dur: t1 - start, shot: 'hero_wide', wavePhase: 'incoming', stage: 'STAGE 01 // INTAKE', title: 'NOISE CANCELLING', label: 'OUTSIDE NOISE', val: '+85 dB', col: '#ffb020', hud: 'NOISE IN: +85 dB' });
        subShots.push({ t: t1, dur: t2 - t1, shot: 'mic_zoom', wavePhase: 'incoming', stage: 'STAGE 01 // SENSOR', title: 'MICROPHONE ARRAY', label: 'AMPLITUDE', val: '1,200 Hz', col: '#ffb020', hud: 'MIC SAMPLING...' });
        subShots.push({ t: t2, dur: end - t2, shot: 'wave_amber', wavePhase: 'incoming', stage: 'STAGE 01 // WAVE', title: 'SOUND PRESSURE', label: 'PEAK ENERGY', val: '+85 dB', col: '#ffb020', hud: 'WAVE CAPTURED' });
      } else if (idx === scenes.length - 1) {
        subShots.push({ t: start, dur: t1 - start, shot: 'collision_track', wavePhase: 'collide', stage: 'STAGE 03 // COLLISION', title: 'PHASE INTERFERENCE', label: 'DELTA WAVE', val: '±0.00', col: '#00f0ff', hud: 'PHASE COLLISION' });
        subShots.push({ t: t1, dur: t2 - t1, shot: 'flatline_macro', wavePhase: 'cancelled', stage: 'STAGE 03 // ZEROED', title: 'DESTRUCTIVE CANCEL', label: 'NET OUTPUT', val: '0 dB', col: '#22f59e', hud: '0 dB // SILENCE' });
        subShots.push({ t: t2, dur: end - t2, shot: 'hero_pullback', wavePhase: 'cancelled', stage: 'STAGE 03 // PROOF', title: 'ACTIVE SILENCE', label: 'REDUCTION', val: '-99%', col: '#22f59e', hud: 'CANCELLED (-99%)' });
      } else {
        subShots.push({ t: start, dur: t1 - start, shot: 'mic_zoom', wavePhase: 'incoming', stage: 'STAGE 02 // CAPTURE', title: 'OUTER MICROPHONE', label: 'LATENCY', val: '0.02 ms', col: '#00f0ff', hud: 'LATENCY: 0.02 ms' });
        subShots.push({ t: t1, dur: t2 - t1, shot: 'dsp_closeup', wavePhase: 'inverted', stage: 'STAGE 02 // INVERSION', title: 'DSP INVERTER CHIP', label: 'ANTI-WAVE', val: '-85 dB', col: '#00f0ff', hud: 'ANTI-WAVE: -85 dB' });
        subShots.push({ t: t2, dur: end - t2, shot: 'wave_dual', wavePhase: 'inverted', stage: 'STAGE 02 // MIRROR', title: 'INVERTED POLARITY', label: 'PHASE SHIFT', val: '180°', col: '#00f0ff', hud: '180° PHASE FLIP' });
      }
    } else {
      const stageTag = `STAGE 0${idx + 1} // LAB`;
      const metric = sc.prop_label || `STEP ${idx + 1}`;
      subShots.push({ t: start, dur: t1 - start, shot: 'hero_wide', stage: stageTag, title: (sc.role || 'MECHANISM').toUpperCase(), label: 'TELEMETRY', val: metric, col: '#00f0ff', hud: metric, wavePhase: idx === scenes.length - 1 ? 'cancelled' : 'incoming' });
      subShots.push({ t: t1, dur: t2 - t1, shot: 'dsp_closeup', stage: stageTag, title: metric, label: 'SIGNAL', val: idx === scenes.length - 1 ? 'LOCKED' : 'ACTIVE', col: '#ffb020', hud: metric, wavePhase: 'inverted' });
      subShots.push({ t: t2, dur: end - t2, shot: 'hero_pullback', stage: stageTag, title: metric, label: 'VERIFIED', val: '100%', col: '#22f59e', hud: metric, wavePhase: 'cancelled' });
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
    case 'hero_wide':
      p = [lerp(-1.2, 0.9, k), lerp(1.3, 1.5, k), lerp(6.4, 5.2, k)];
      look = [0, 0.65, -0.4];
      break;
    case 'mic_zoom':
      p = [lerp(-2.8, -1.9, k), lerp(0.85, 0.55, k), lerp(2.8, 2.0, k)];
      look = [-1.15, 0.45, 0.1];
      break;
    case 'wave_amber':
      p = [lerp(-1.8, 1.8, k), 0.75, 3.8];
      look = [0, 0.1, 0.2];
      break;
    case 'dsp_closeup':
      p = [lerp(2.0, -1.1, k), lerp(0.95, 0.55, k), lerp(4.2, 3.3, k)];
      look = [0, -0.35, 0.85];
      break;
    case 'wave_dual':
      p = [lerp(1.9, -1.4, k), 0.95, 4.4];
      look = [0, 0.2, 0.2];
      break;
    case 'collision_track':
      p = [0, lerp(1.2, 0.65, k), lerp(5.0, 3.8, k)];
      look = [0, 0.25, 0.0];
      break;
    case 'flatline_macro':
      p = [lerp(-0.6, 0.6, k), 0.75, lerp(4.6, 3.9, k)];
      look = [0, 0.4, -0.5];
      break;
    case 'hero_pullback':
    default:
      p = [lerp(1.2, -0.6, k), lerp(1.1, 1.45, k), lerp(4.8, 6.2, k)];
      look = [0, 0.7, -0.4];
      break;
  }
  camera.position.set(...p);
  tmpLook.set(...look);
  camera.lookAt(tmpLook);
}

function updateLab(shot, local, t) {
  const isAcoustic = ACTIVE_MODE === 'acoustic_wave';
  acousticGroup.visible = isAcoustic;
  holoGroup.visible = !isAcoustic;

  // Rotate radar rings and drift particles smoothly
  labStage.userData.ring1.rotation.z = t * 0.25;
  labStage.userData.ring2.rotation.z = -t * 0.18;
  labStage.userData.motes.rotation.y = t * 0.08;

  if (isAcoustic) {
    const showHp = ['hero_wide', 'mic_zoom', 'hero_pullback'].includes(shot.shot);
    const showChip = ['dsp_closeup', 'wave_dual'].includes(shot.shot);
    const showWaves = ['wave_amber', 'wave_dual', 'collision_track', 'flatline_macro', 'hero_wide', 'hero_pullback'].includes(shot.shot);

    headphones.visible = showHp;
    headphones.rotation.y = Math.sin(t * 0.9) * 0.25;
    dspChip.visible = showChip;
    dspChip.rotation.y = t * 0.6;
    waveRig.visible = showWaves;

    const { amberBars, cyanBars, sumBars } = waveRig.userData;
    const cancelAmt = shot.wavePhase === 'cancelled'
      ? 1.0
      : (shot.wavePhase === 'collide' ? Math.min(1, local / Math.max(0.1, shot.dur)) : 0.0);
    const showCyan = shot.wavePhase !== 'incoming';

    amberBars.forEach((bA, i) => {
      const x = i * 0.45 - t * 4.5;
      const vA = Math.sin(x);
      const bC = cyanBars[i];
      const bS = sumBars[i];

      const amp = 0.72 * (1 - cancelAmt * 0.92);
      bA.scale.y = Math.max(0.03, Math.abs(vA) * amp * 1.4);
      bA.position.y = 0.15 + vA * amp * 0.35;

      bC.visible = showCyan;
      const vC = -vA;
      bC.scale.y = Math.max(0.03, Math.abs(vC) * amp * 1.4);
      bC.position.y = 0.15 + vC * amp * 0.35;
      bC.position.z = lerp(0.55, 0.06, cancelAmt);
      bA.position.z = lerp(-0.55, -0.06, cancelAmt);

      bS.visible = showCyan;
      const net = showCyan ? (1 - cancelAmt) * 0.55 : 0.0;
      bS.scale.y = Math.max(0.04, Math.abs(Math.sin(x)) * net + 0.04);
    });
  } else {
    const { shell, inner, gyro1, gyro2 } = holoCore.userData;
    shell.rotation.y = t * 0.55;
    gyro1.rotation.y = t * 1.1;
    gyro1.rotation.x = t * 0.4;
    gyro2.rotation.z = -t * 0.9;
    inner.scale.setScalar(1.0 + 0.1 * Math.sin(t * 4.0));
  }

  setScreenState({
    stage: shot.stage,
    title: shot.title,
    metricLabel: shot.label,
    metricValue: shot.val,
    metricColor: shot.col,
    waveMode: shot.wavePhase || 'incoming',
  });

  hudBadge.textContent = shot.stage;
  hudMetric.textContent = shot.hud;
  hudMetric.style.color = shot.col;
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
  updateLab(active, local, clamped);
  renderer.render(scene, camera);
};

window.initViewport = initViewport;
