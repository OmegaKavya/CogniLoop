// The landing page's 3D show: the five quizzes as five booklets lit like a
// product shot. The page's own timeline says which scene is on (an
// "lp-scene" event with its index; one past the last booklet is the shelf),
// and this module moves the booklets to match. Built into
// static/js/landing3d.min.js by scripts/build_landing3d.sh.
import {
  WebGLRenderer, Scene, PerspectiveCamera, BoxGeometry, PlaneGeometry, Mesh, Group,
  MeshPhysicalMaterial, MeshStandardMaterial, ShadowMaterial, DirectionalLight,
  CanvasTexture, SRGBColorSpace, ACESFilmicToneMapping, PCFSoftShadowMap, PMREMGenerator,
} from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';

const W = 1.5, H = 2.1, D = 0.12;           // booklet size in scene units (A5 proportions)
const ENTER_MS = 1000, EXIT_MS = 900, SHELF_MS = 1300;

// cubic-bezier solver, so the scene uses the site's own curves.
function bezier(p1x, p1y, p2x, p2y) {
  return (x) => {
    let t = x;
    for (let i = 0; i < 8; i++) {
      const bx = 3 * (1 - t) ** 2 * t * p1x + 3 * (1 - t) * t * t * p2x + t ** 3;
      const dx = 3 * (1 - t) ** 2 * p1x + 6 * (1 - t) * t * (p2x - p1x) + 3 * t * t * (1 - p2x);
      if (Math.abs(dx) < 1e-6) break;
      t = Math.min(1, Math.max(0, t - (bx - x) / dx));
    }
    return 3 * (1 - t) ** 2 * t * p1y + 3 * (1 - t) * t * t * p2y + t ** 3;
  };
}
const easeOut = bezier(0.23, 1, 0.32, 1);
const easeInOut = bezier(0.77, 0, 0.175, 1);

function lemniscate(ctx, cx, cy, a) {
  ctx.beginPath();
  for (let i = 0; i <= 96; i++) {
    const t = (i / 96) * Math.PI * 2, d = 1 + Math.sin(t) ** 2;
    const x = cx + (a * Math.cos(t)) / d, y = cy + (a * Math.sin(t) * Math.cos(t)) / d;
    if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y);
  }
  ctx.closePath();
  ctx.stroke();
}

function canvasTexture(w, h, draw, renderer) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const tex = new CanvasTexture(c);
  tex.colorSpace = SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

// Each cover carries the loop as a fine-line pattern at its own density, so
// the five read as one series.
function coverTexture(book, i, renderer) {
  return canvasTexture(768, 1076, (ctx, w, h) => {
    ctx.fillStyle = book.cover;
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = 'rgba(255,255,255,0.13)';
    ctx.lineWidth = 2;
    const step = 150 - i * 18;
    for (let y = step * 0.6; y < h * 0.62; y += step * 0.55) {
      for (let x = (Math.round(y / step) % 2) * step * 0.5; x < w + step; x += step) lemniscate(ctx, x, y, step * 0.42);
    }
    ctx.fillStyle = 'rgba(255,255,255,0.92)';
    ctx.font = '600 34px "IBM Plex Sans", sans-serif';
    ctx.fillText('CogniLoop', 64, h - 300);
    ctx.font = '700 104px Literata, Georgia, serif';
    ctx.fillText(book.name, 60, h - 180, w - 120);
    ctx.font = '500 40px "IBM Plex Sans", sans-serif';
    ctx.fillStyle = 'rgba(255,255,255,0.78)';
    ctx.fillText(book.detail, 64, h - 110);
    ctx.font = '700 150px Literata, Georgia, serif';
    ctx.fillStyle = 'rgba(255,255,255,0.92)';
    ctx.fillText(String(i + 1), w - 150, 190);
  }, renderer);
}

function spineTexture(book, renderer) {
  return canvasTexture(96, 1076, (ctx, w, h) => {
    ctx.fillStyle = book.cover;
    ctx.fillRect(0, 0, w, h);
    ctx.save();
    ctx.translate(w / 2 + 12, h - 70);
    ctx.rotate(-Math.PI / 2);
    ctx.fillStyle = 'rgba(255,255,255,0.9)';
    ctx.font = '600 40px Literata, Georgia, serif';
    ctx.fillText(book.name, 0, 0);
    ctx.restore();
  }, renderer);
}

function pagesTexture(renderer, vertical) {
  return canvasTexture(vertical ? 64 : 512, vertical ? 512 : 64, (ctx, w, h) => {
    ctx.fillStyle = '#f3ede2';
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = 'rgba(120,100,80,0.18)';
    for (let k = 3; k < (vertical ? w : h); k += 4) {
      ctx.beginPath();
      if (vertical) { ctx.moveTo(k, 0); ctx.lineTo(k, h); } else { ctx.moveTo(0, k); ctx.lineTo(w, k); }
      ctx.stroke();
    }
  }, renderer);
}

function makeBooklet(book, i, renderer, pagesSide, pagesEnd) {
  const cover = new MeshPhysicalMaterial({ map: coverTexture(book, i, renderer), roughness: 0.42, clearcoat: 0.55, clearcoatRoughness: 0.35 });
  const back = new MeshPhysicalMaterial({ color: book.cover, roughness: 0.5, clearcoat: 0.4 });
  const spine = new MeshPhysicalMaterial({ map: spineTexture(book, renderer), roughness: 0.45, clearcoat: 0.5 });
  const side = new MeshStandardMaterial({ map: pagesSide, roughness: 0.9 });
  const end = new MeshStandardMaterial({ map: pagesEnd, roughness: 0.9 });
  // Box faces: +x, -x, +y, -y, +z, -z.
  const mesh = new Mesh(new BoxGeometry(W, H, D), [side, spine, end, end, cover, back]);
  mesh.castShadow = true;
  const group = new Group();
  group.add(mesh);
  group.visible = false;
  return group;
}

const POSE = {
  right: { p: [3.8, 0.35, -1.6], r: [0.25, -1.3, 0.12], s: 1 },
  centre: { p: [0, 0, 0], r: [0.1, -0.5, 0.03], s: 1 },
  left: { p: [-3.9, -0.3, -1.3], r: [0.12, 1.15, -0.1], s: 1 },
};

export function start(canvas, books) {
  let renderer;
  try {
    renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  } catch (e) {
    return null;
  }
  renderer.outputColorSpace = SRGBColorSpace;
  renderer.toneMapping = ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = PCFSoftShadowMap;
  let dpr = Math.min(window.devicePixelRatio || 1, 2);
  renderer.setPixelRatio(dpr);

  const scene = new Scene();
  const pmrem = new PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.85;

  const camera = new PerspectiveCamera(32, 1, 0.1, 60);

  const key = new DirectionalLight(0xffffff, 1.6);
  key.position.set(2.5, 6, 4);
  key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024);
  key.shadow.camera.left = -5; key.shadow.camera.right = 5;
  key.shadow.camera.top = 5; key.shadow.camera.bottom = -5;
  key.shadow.radius = 6;
  key.shadow.normalBias = 0.02;
  scene.add(key);

  const ground = new Mesh(new PlaneGeometry(30, 30), new ShadowMaterial({ opacity: 0.16 }));
  ground.rotation.x = -Math.PI / 2;
  ground.position.y = -H / 2 - 0.22;
  ground.receiveShadow = true;
  scene.add(ground);

  const pagesSide = pagesTexture(renderer, true);
  const pagesEnd = pagesTexture(renderer, false);
  const booklets = books.map((b, i) => {
    const g = makeBooklet(b, i, renderer, pagesSide, pagesEnd);
    g.userData.pose = POSE.right;
    g.userData.tween = null;
    scene.add(g);
    return g;
  });

  let visible = true, running = false, dirty = true, firstFrame = true, stopped = false;
  let current = -1, frameId = 0;
  let slowFrames = 0, lastNow = 0;
  let visibleWidth = 4;
  function resize() {
    const box = canvas.parentElement.getBoundingClientRect();
    const w = Math.max(1, box.width), h = Math.max(1, box.height);
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    // Keep a booklet about half of the frame's height, and never wider than
    // most of its width on a tall phone.
    const span = 2 * Math.tan((camera.fov * Math.PI) / 360);
    const z = Math.max(H / 0.53 / span, W / 0.7 / (span * camera.aspect));
    camera.position.set(0, 0.25, z);
    // Aim below centre so the booklet sits in the upper part of the frame,
    // above the title that runs across the lower part.
    camera.lookAt(0, -0.42, 0);
    camera.updateProjectionMatrix();
    visibleWidth = z * span * camera.aspect;
    // On the shelf, the spacing depends on the frame's width: a rotated
    // phone gets the new spacing now, not when the next scene starts.
    if (current >= books.length) {
      booklets.forEach((g, i) => {
        const pose = shelfPose(i);
        g.userData.pose = pose;
        if (g.userData.tween) g.userData.tween.to = pose;
        else applyPose(g, pose, pose, 1);
      });
    }
    dirty = true;
  }

  function shelfPose(i) {
    const scale = Math.min(0.62, (visibleWidth * 0.86) / (books.length * W * 1.08));
    const gap = W * scale * 1.08;
    return {
      p: [(i - (books.length - 1) / 2) * gap, -H / 2 * (1 - scale) - 0.02, i % 2 ? -0.25 : 0.05],
      r: [0, -0.32 + (i % 2) * 0.12, 0],
      s: scale,
    };
  }

  function tweenTo(g, pose, ms, ease, delay = 0) {
    const from = currentPose(g);
    g.userData.tween = { from, to: pose, start: performance.now() + delay, ms, ease };
    g.userData.pose = pose;
    g.visible = true;
  }

  function currentPose(g) {
    return { p: [g.position.x, g.position.y, g.position.z], r: [g.rotation.x, g.rotation.y, g.rotation.z], s: g.scale.x };
  }

  function applyPose(g, a, b, k) {
    g.position.set(a.p[0] + (b.p[0] - a.p[0]) * k, a.p[1] + (b.p[1] - a.p[1]) * k, a.p[2] + (b.p[2] - a.p[2]) * k);
    g.rotation.set(a.r[0] + (b.r[0] - a.r[0]) * k, a.r[1] + (b.r[1] - a.r[1]) * k, a.r[2] + (b.r[2] - a.r[2]) * k);
    g.scale.setScalar(a.s + (b.s - a.s) * k);
  }

  function show(index) {
    if (index >= books.length) {
      booklets.forEach((g, i) => {
        if (!g.visible) applyPose(g, POSE.right, POSE.right, 1);
        tweenTo(g, shelfPose(i), SHELF_MS, easeInOut, 80 * i - 6 * i * i);
      });
    } else {
      booklets.forEach((g, i) => {
        if (i === index) {
          if (!g.visible) applyPose(g, POSE.right, POSE.right, 1);
          tweenTo(g, POSE.centre, ENTER_MS, easeOut, current >= 0 ? 180 : 0);
        } else if (g.visible) {
          tweenTo(g, POSE.left, EXIT_MS, easeInOut);
        }
      });
    }
    current = index;
    loop();
  }

  function onScene(e) { show(e.detail.index); }
  window.addEventListener('lp-scene', onScene);

  resize();
  const sizeWatch = new ResizeObserver(resize);
  sizeWatch.observe(canvas.parentElement);

  const viewWatch = new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; if (visible) loop(); });
  viewWatch.observe(canvas);
  function onVisibility() { if (!document.hidden) loop(); }
  document.addEventListener('visibilitychange', onVisibility);

  function frame(now) {
    let moving = false;
    booklets.forEach((g, i) => {
      const tw = g.userData.tween;
      if (tw) {
        const k = Math.min(1, Math.max(0, (now - tw.start) / tw.ms));
        applyPose(g, tw.from, tw.to, tw.ease(k));
        if (k >= 1) {
          g.userData.tween = null;
          g.userData.heldSince = now;
          if (tw.to === POSE.left) g.visible = false;
        }
        moving = true;
      } else if (i === current && g.visible) {
        // The booklet on stage turns slowly and floats while it holds.
        const held = (now - (g.userData.heldSince || now)) / 1000;
        g.rotation.y = POSE.centre.r[1] + Math.min(1, held / 3) * 0.55;
        g.position.y = Math.sin(held * 1.6) * 0.05;
        moving = true;
      } else if (current >= books.length && g.visible) {
        const held = (now - (g.userData.heldSince || now)) / 1000;
        g.position.y = g.userData.pose.p[1] + (Math.sin(held * 1.2 + i) - Math.sin(i)) * 0.02;
        moving = true;
      }
    });
    if (moving || dirty) {
      renderer.render(scene, camera);
      dirty = false;
      if (firstFrame) { firstFrame = false; canvas.classList.add('is-live'); }
    }
    // Step down to 1x resolution after a run of slow frames.
    if (lastNow && now - lastNow > 28 && dpr > 1) {
      if (++slowFrames > 90) { dpr = 1; renderer.setPixelRatio(1); resize(); }
    } else slowFrames = Math.max(0, slowFrames - 1);
    lastNow = now;
    return moving;
  }

  function loop() {
    if (running || stopped) return;
    running = true;
    const tick = (now) => {
      if (stopped || !visible || document.hidden) { running = false; lastNow = 0; return; }
      const moving = frame(now);
      if (!moving && !dirty) { running = false; lastNow = 0; return; }
      frameId = requestAnimationFrame(tick);
    };
    frameId = requestAnimationFrame(tick);
  }
  loop();
  window.dispatchEvent(new CustomEvent('lp-3d-ready'));

  return {
    stop() {
      stopped = true;
      cancelAnimationFrame(frameId);
      running = false;
      window.removeEventListener('lp-scene', onScene);
      document.removeEventListener('visibilitychange', onVisibility);
      viewWatch.disconnect(); sizeWatch.disconnect();
      renderer.dispose();
    },
  };
}
