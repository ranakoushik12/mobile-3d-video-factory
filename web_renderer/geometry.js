import * as THREE from './vendor/three.module.js';

export const PALETTE = {
  obsidian: 0x070b16,
  slate: 0x10192e,
  steel: 0x8d99ae,
  titanium: 0xcbd5e1,
  cyan: 0x00f0ff,
  cyanDeep: 0x0077aa,
  amber: 0xffb020,
  amberDeep: 0xaa5500,
  green: 0x22f59e,
  red: 0xff3b5c,
  white: 0xffffff,
};

export function mat(color, opts = {}) {
  return new THREE.MeshStandardMaterial({
    color,
    roughness: opts.roughness ?? 0.32,
    metalness: opts.metalness ?? 0.45,
    emissive: opts.emissive ?? 0x000000,
    emissiveIntensity: opts.emissiveIntensity ?? 0,
    transparent: !!opts.transparent,
    opacity: opts.opacity ?? 1,
    side: opts.side ?? THREE.FrontSide,
    map: opts.map ?? null,
  });
}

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

export function obsidianSkyTexture() {
  return canvasTexture(64, 512, (ctx, w, h) => {
    const g = ctx.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0.0, '#040710');
    g.addColorStop(0.45, '#0b1429');
    g.addColorStop(0.75, '#132448');
    g.addColorStop(1.0, '#070c18');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);
  });
}

export function radarGridTexture() {
  return canvasTexture(1024, 1024, (ctx, w, h) => {
    ctx.fillStyle = '#060a14';
    ctx.fillRect(0, 0, w, h);

    // Subtle precision coordinate grid
    ctx.strokeStyle = 'rgba(0, 240, 255, 0.12)';
    ctx.lineWidth = 2;
    const step = 64;
    for (let i = 0; i <= w; i += step) {
      ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i, h); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, i); ctx.lineTo(w, i); ctx.stroke();
    }

    // Concentric radar rings
    const cx = w / 2, cy = h / 2;
    [130, 240, 360, 470].forEach((r, idx) => {
      ctx.strokeStyle = idx % 2 === 0 ? 'rgba(0, 240, 255, 0.32)' : 'rgba(255, 176, 32, 0.22)';
      ctx.lineWidth = idx === 3 ? 4 : 2;
      ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.stroke();
    });
  });
}

export function telemetryPanelTexture({
  stage = 'STAGE 01 // INTAKE',
  title = 'ACTIVE NOISE CONTROL',
  metricLabel = 'INCOMING NOISE',
  metricValue = '+85 dB',
  metricColor = '#ffb020',
  waveMode = 'incoming',
}) {
  return canvasTexture(1024, 576, (ctx, w, h) => {
    // Glassmorphic dark obsidian panel
    const g = ctx.createLinearGradient(0, 0, w, h);
    g.addColorStop(0, '#081022');
    g.addColorStop(1, '#0e1a36');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);

    // Glowing cyan/amber border
    ctx.strokeStyle = metricColor;
    ctx.lineWidth = 6;
    ctx.strokeRect(14, 14, w - 28, h - 28);

    // Header bar
    ctx.fillStyle = 'rgba(0, 240, 255, 0.12)';
    ctx.fillRect(28, 28, w - 56, 62);
    ctx.fillStyle = '#00f0ff';
    ctx.font = 'bold 26px monospace';
    ctx.textAlign = 'left';
    ctx.fillText(stage, 48, 68);

    ctx.fillStyle = '#94a3b8';
    ctx.textAlign = 'right';
    ctx.fillText('OBSIDIAN LAB', w - 48, 68);

    // Title
    ctx.fillStyle = '#f8fafc';
    ctx.font = 'bold 44px sans-serif';
    ctx.textAlign = 'left';
    ctx.fillText(title.slice(0, 28), 48, 152);

    // Metric readout
    ctx.fillStyle = '#94a3b8';
    ctx.font = 'bold 22px monospace';
    ctx.fillText(metricLabel, 48, 224);

    ctx.fillStyle = metricColor;
    ctx.font = 'bold 74px monospace';
    ctx.fillText(metricValue, 48, 304);

    // Mini waveform graph box
    ctx.fillStyle = 'rgba(4, 8, 18, 0.85)';
    ctx.fillRect(48, 344, w - 96, 176);
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.25)';
    ctx.lineWidth = 2;
    ctx.strokeRect(48, 344, w - 96, 176);

    const midY = 432;
    ctx.strokeStyle = 'rgba(255,255,255,0.15)';
    ctx.beginPath(); ctx.moveTo(64, midY); ctx.lineTo(w - 64, midY); ctx.stroke();

    const drawWave = (color, amp, phase) => {
      ctx.strokeStyle = color;
      ctx.lineWidth = 5;
      ctx.beginPath();
      for (let x = 64; x <= w - 64; x += 6) {
        const u = (x - 64) / (w - 128);
        const y = midY + Math.sin(u * Math.PI * 6 + phase) * amp;
        if (x === 64) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
    };

    if (waveMode === 'incoming') {
      drawWave('#ffb020', 54, 0);
    } else if (waveMode === 'inverted') {
      drawWave('#ffb020', 50, 0);
      drawWave('#00f0ff', 50, Math.PI);
    } else {
      drawWave('rgba(255, 176, 32, 0.35)', 44, 0);
      drawWave('rgba(0, 240, 255, 0.35)', 44, Math.PI);
      drawWave('#22f59e', 2, 0);
    }
  });
}

export function makeLabStage() {
  const g = new THREE.Group();

  const sky = new THREE.Mesh(
    new THREE.PlaneGeometry(110, 80),
    new THREE.MeshBasicMaterial({ map: obsidianSkyTexture(), toneMapped: false }),
  );
  sky.position.set(0, 6, -34);
  g.add(sky);

  const floor = new THREE.Mesh(
    new THREE.CircleGeometry(18, 64),
    mat(0x090f1d, { roughness: 0.16, metalness: 0.72, map: radarGridTexture() }),
  );
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -1.6;
  g.add(floor);

  // Glowing perimeter rings
  const ring1 = new THREE.Mesh(
    new THREE.TorusGeometry(4.2, 0.03, 12, 64),
    mat(PALETTE.cyan, { emissive: PALETTE.cyan, emissiveIntensity: 1.6, roughness: 0.2 }),
  );
  ring1.rotation.x = Math.PI / 2;
  ring1.position.y = -1.56;
  g.add(ring1);

  const ring2 = new THREE.Mesh(
    new THREE.TorusGeometry(5.6, 0.025, 12, 64),
    mat(PALETTE.amber, { emissive: PALETTE.amber, emissiveIntensity: 1.2, roughness: 0.2 }),
  );
  ring2.rotation.x = Math.PI / 2;
  ring2.position.y = -1.56;
  g.add(ring2);

  // Floating subtle lab light particles
  const motes = new THREE.Group();
  const moteMatCyan = mat(PALETTE.cyan, { emissive: PALETTE.cyan, emissiveIntensity: 2.0 });
  const moteMatAmber = mat(PALETTE.amber, { emissive: PALETTE.amber, emissiveIntensity: 1.8 });
  const moteGeo = new THREE.SphereGeometry(0.035, 6, 6);
  for (let i = 0; i < 42; i++) {
    const ang = i * 1.37;
    const r = 2.6 + (i % 5) * 1.1;
    const m = new THREE.Mesh(moteGeo, i % 3 === 0 ? moteMatAmber : moteMatCyan);
    m.position.set(Math.cos(ang) * r, -0.8 + (i % 7) * 0.65, Math.sin(ang) * r - 2.0);
    motes.add(m);
  }
  g.add(motes);
  g.userData = { ring1, ring2, motes };
  return g;
}

export function makeHeadphones() {
  const g = new THREE.Group();
  const bodyMat = mat(0x182238, { roughness: 0.26, metalness: 0.72 });
  const padMat = mat(0x0d1220, { roughness: 0.8, metalness: 0.1 });
  const metalMat = mat(PALETTE.titanium, { roughness: 0.18, metalness: 0.9 });
  const cyanGlow = mat(PALETTE.cyan, { emissive: PALETTE.cyan, emissiveIntensity: 1.8, roughness: 0.2 });
  const amberGlow = mat(PALETTE.amber, { emissive: PALETTE.amber, emissiveIntensity: 1.8, roughness: 0.2 });

  // Headband arch
  const band = new THREE.Mesh(new THREE.TorusGeometry(1.15, 0.12, 16, 48, Math.PI), bodyMat);
  band.position.y = 0.45;
  g.add(band);

  const bandTrim = new THREE.Mesh(new THREE.TorusGeometry(1.25, 0.03, 10, 48, Math.PI), metalMat);
  bandTrim.position.y = 0.45;
  g.add(bandTrim);

  // Left and Right Ear Cups
  for (const side of [-1, 1]) {
    const cupGroup = new THREE.Group();
    cupGroup.position.set(side * 1.15, 0.35, 0);
    cupGroup.rotation.z = side * -0.08;

    const shell = new THREE.Mesh(new THREE.CylinderGeometry(0.58, 0.52, 0.42, 32), bodyMat);
    shell.rotation.z = Math.PI / 2;
    cupGroup.add(shell);

    const pad = new THREE.Mesh(new THREE.TorusGeometry(0.46, 0.16, 16, 32), padMat);
    pad.rotation.y = Math.PI / 2;
    pad.position.x = -side * 0.22;
    cupGroup.add(pad);

    const ring = new THREE.Mesh(
      new THREE.TorusGeometry(0.48, 0.032, 12, 36),
      side < 0 ? amberGlow : cyanGlow,
    );
    ring.rotation.y = Math.PI / 2;
    ring.position.x = side * 0.22;
    cupGroup.add(ring);

    // Outer ANC Microphone capsule
    const mic = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.14, 16), metalMat);
    mic.rotation.z = Math.PI / 2;
    mic.position.set(side * 0.26, 0.24, 0.16);
    cupGroup.add(mic);

    const micLed = new THREE.Mesh(new THREE.SphereGeometry(0.045, 10, 10), amberGlow);
    micLed.position.set(side * 0.33, 0.24, 0.16);
    cupGroup.add(micLed);

    g.add(cupGroup);
  }

  return g;
}

export function makeDspChip() {
  const g = new THREE.Group();
  const base = new THREE.Mesh(
    new THREE.BoxGeometry(1.4, 0.18, 1.4),
    mat(0x0b1222, { roughness: 0.22, metalness: 0.78 }),
  );
  g.add(base);

  const core = new THREE.Mesh(
    new THREE.BoxGeometry(0.75, 0.22, 0.75),
    mat(0x0b2538, { emissive: PALETTE.cyan, emissiveIntensity: 0.45, roughness: 0.2, metalness: 0.85 }),
  );
  core.position.y = 0.04;
  g.add(core);

  const ring = new THREE.Mesh(
    new THREE.BoxGeometry(0.52, 0.24, 0.52),
    mat(PALETTE.cyan, { emissive: PALETTE.cyan, emissiveIntensity: 1.1, roughness: 0.2 }),
  );
  ring.position.y = 0.04;
  g.add(ring);

  const pinMat = mat(PALETTE.amber, { metalness: 0.9, roughness: 0.2, emissive: PALETTE.amber, emissiveIntensity: 0.5 });
  for (let i = -2; i <= 2; i++) {
    for (const s of [-1, 1]) {
      const px = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.06, 0.09), pinMat);
      px.position.set(s * 0.78, -0.02, i * 0.24);
      g.add(px);
      const pz = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.06, 0.18), pinMat);
      pz.position.set(i * 0.24, -0.02, s * 0.78);
      g.add(pz);
    }
  }
  return g;
}

export function makeWaveCollisionRig(count = 26) {
  const g = new THREE.Group();
  const amberMat = mat(PALETTE.amber, { emissive: PALETTE.amber, emissiveIntensity: 1.5, roughness: 0.2 });
  const cyanMat = mat(PALETTE.cyan, { emissive: PALETTE.cyan, emissiveIntensity: 1.5, roughness: 0.2 });
  const greenMat = mat(PALETTE.green, { emissive: PALETTE.green, emissiveIntensity: 1.8, roughness: 0.15 });

  const amberBars = [];
  const cyanBars = [];
  const sumBars = [];
  const barGeo = new THREE.BoxGeometry(0.14, 1.0, 0.14);

  for (let i = 0; i < count; i++) {
    const x = (i - (count - 1) / 2) * 0.24;
    const bA = new THREE.Mesh(barGeo, amberMat);
    bA.position.set(x, 0.4, -0.45);
    g.add(bA); amberBars.push(bA);

    const bC = new THREE.Mesh(barGeo, cyanMat);
    bC.position.set(x, 0.4, 0.45);
    g.add(bC); cyanBars.push(bC);

    const bS = new THREE.Mesh(barGeo, greenMat);
    bS.position.set(x, -0.55, 0);
    g.add(bS); sumBars.push(bS);
  }

  g.userData = { amberBars, cyanBars, sumBars };
  return g;
}

export function makeHologramCore() {
  const g = new THREE.Group();
  const shell = new THREE.Mesh(
    new THREE.IcosahedronGeometry(0.85, 2),
    mat(PALETTE.cyan, { transparent: true, opacity: 0.24, emissive: PALETTE.cyan, emissiveIntensity: 0.6, roughness: 0.15 }),
  );
  g.add(shell);

  const inner = new THREE.Mesh(
    new THREE.SphereGeometry(0.45, 24, 24),
    mat(PALETTE.amber, { emissive: PALETTE.amber, emissiveIntensity: 1.5, roughness: 0.2 }),
  );
  g.add(inner);

  const gyro1 = new THREE.Mesh(
    new THREE.TorusGeometry(1.15, 0.035, 14, 48),
    mat(PALETTE.cyan, { emissive: PALETTE.cyan, emissiveIntensity: 1.6 }),
  );
  const gyro2 = new THREE.Mesh(
    new THREE.TorusGeometry(1.38, 0.03, 14, 48),
    mat(PALETTE.amber, { emissive: PALETTE.amber, emissiveIntensity: 1.4 }),
  );
  gyro2.rotation.x = Math.PI / 3;
  g.add(gyro1, gyro2);
  g.userData = { shell, inner, gyro1, gyro2 };
  return g;
}

export function makeTelemetryScreen(width = 3.2, height = 1.8) {
  const g = new THREE.Group();
  const bezel = new THREE.Mesh(
    new THREE.BoxGeometry(width + 0.14, height + 0.14, 0.08),
    mat(0x0c1324, { roughness: 0.25, metalness: 0.7 }),
  );
  g.add(bezel);
  const screenMat = new THREE.MeshBasicMaterial({
    map: telemetryPanelTexture({}),
    toneMapped: false,
  });
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(width, height), screenMat);
  screen.position.z = 0.05;
  g.add(screen);
  g.userData = { screen, screenMat };
  return g;
}
