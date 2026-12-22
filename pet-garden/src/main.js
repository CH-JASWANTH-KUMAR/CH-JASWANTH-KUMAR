/* The Little Garden v2 — PixiJS 8.24.0 + Official CC0 Sprites
 * Cats: LuizMelo Pet Cats Pack (CC0) — 50x50 frames, 9 animations per cat
 * Environment & Weather: SpritePilot (CC0) — 4-layer Forest parallax + 8 weather strips
 * Palette: Locked Risograph Studio tokens
 */
import {
  Application,
  Assets,
  AnimatedSprite,
  Container,
  Graphics,
  Rectangle,
  Text,
  Texture,
  TextureStyle,
  TilingSprite,
} from "pixi.js";

// Enforce crisp nearest-neighbour filtering globally BEFORE loading any texture
TextureStyle.defaultOptions.scaleMode = "nearest";

const LOGICAL_W = 384;
const LOGICAL_H = 216;
const GROUND_Y = 204; // Seat LuizMelo 50x50 paws cleanly on SpritePilot grass line
const CAT_SCALE = 1.5; // Crisp 1.5x enlargement (nearest-neighbour, un-recoloured)
const CAT_ANCHOR_Y = 0.64; // Actual pixel paws sit at y=32 in 50x50 frames
const MIN_X = 36;
const MAX_X = LOGICAL_W - 36;
const MIN_CAT_GAP = 54;

const PALETTE = {
  obsidian: 0x141210,
  walnut: 0x1e1a17,
  slate: 0x352e28,
  paper: 0xf4efe6,
  stone: 0xa39a8e,
  persimmon: 0xe85d3f,
  sage: 0x7fb685,
  gold: 0xe5b869,
};

const WEATHER_PRESETS = {
  dusk: {
    label: "Golden Dusk",
    skyTint: 0xffffff,
    layerTint: 0xf5e8da,
    overlayColor: PALETTE.persimmon,
    overlayAlpha: 0.05,
    clouds: true,
    fireflies: true,
    rain: false,
    snow: false,
    leaves: false,
    wind: false,
    lightning: false,
    stars: false,
  },
  rain: {
    label: "Rainy Evening",
    skyTint: 0x9aa2aa,
    layerTint: 0x8f979e,
    overlayColor: 0x141210,
    overlayAlpha: 0.24,
    clouds: true,
    fireflies: false,
    rain: true,
    snow: false,
    leaves: false,
    wind: true,
    lightning: true,
    stars: false,
  },
  autumn: {
    label: "Autumn",
    skyTint: 0xf0cfa8,
    layerTint: 0xe6c7a4,
    overlayColor: PALETTE.persimmon,
    overlayAlpha: 0.09,
    clouds: true,
    fireflies: false,
    rain: false,
    snow: false,
    leaves: true,
    wind: true,
    lightning: false,
    stars: false,
  },
  snow: {
    label: "Winter",
    skyTint: 0xd0d4dc,
    layerTint: 0xc8ccd4,
    overlayColor: PALETTE.paper,
    overlayAlpha: 0.12,
    clouds: true,
    fireflies: false,
    rain: false,
    snow: true,
    leaves: false,
    wind: false,
    lightning: false,
    stars: false,
  },
  night: {
    label: "Midnight",
    skyTint: 0x5c5856,
    layerTint: 0x5a5652,
    overlayColor: PALETTE.obsidian,
    overlayAlpha: 0.34,
    clouds: false,
    fireflies: true,
    rain: false,
    snow: false,
    leaves: false,
    wind: false,
    lightning: false,
    stars: true,
  },
};

function sliceStrip(texture, frameW, frameH) {
  const count = Math.max(1, Math.floor(texture.width / frameW));
  const frames = [];
  for (let i = 0; i < count; i++) {
    frames.push(
      new Texture({
        source: texture.source,
        frame: new Rectangle(i * frameW, 0, frameW, frameH),
      })
    );
  }
  return frames;
}

const CAT_SPECS = [
  {
    id: "marmalade",
    name: "Marmalade",
    trait: "curious",
    x: 78,
    speed: 38,
    facing: 1,
    initialState: "walk",
    shelterX: 72,
    phrases: ["mrrp!", "meow!", "yarn?", "hi!"],
  },
  {
    id: "mochi",
    name: "Mochi",
    trait: "friendly",
    x: 192,
    speed: 30,
    facing: 1,
    initialState: "walk",
    shelterX: 292,
    phrases: ["purr", "hi!", "pet?", "mew!"],
  },
  {
    id: "mocha",
    name: "Mocha",
    trait: "sleepy",
    x: 306,
    speed: 24,
    facing: -1,
    initialState: "walk",
    shelterX: 308,
    phrases: ["zzz", "yawn...", "cozy", "purr"],
  },
];

const ANIM_LIST = [
  { key: "idle", file: "idle.png", speed: 0.14, loop: true },
  { key: "walk", file: "walk.png", speed: 0.16, loop: true },
  { key: "run", file: "run.png", speed: 0.24, loop: true },
  { key: "meow", file: "meow.png", speed: 0.15, loop: false },
  { key: "sitting", file: "sitting.png", speed: 0.08, loop: true },
  { key: "sleeping1", file: "sleeping1.png", speed: 0.06, loop: true },
  { key: "licking_1", file: "licking_1.png", speed: 0.14, loop: true },
  { key: "stretching", file: "stretching.png", speed: 0.18, loop: false },
  { key: "itch", file: "itch.png", speed: 0.14, loop: true },
];

const statusText = document.getElementById("status-text");
const btnYarn = document.getElementById("btn-yarn");
const btnWake = document.getElementById("btn-wake");
const btnAmbient = document.getElementById("btn-ambient");
const btnMotion = document.getElementById("btn-motion");
const wxButtons = Array.from(document.querySelectorAll(".wx-btn"));

function setStatus(msg) {
  if (statusText) statusText.textContent = msg;
}

async function init() {
  const stageEl = document.getElementById("stage");
  const app = new Application();

  try {
    await app.init({
      width: LOGICAL_W,
      height: LOGICAL_H,
      backgroundColor: PALETTE.obsidian,
      antialias: false,
      roundPixels: true,
      resolution: 1,
    });
  } catch (err) {
    stageEl.innerHTML =
      '<div class="fallback">WebGL is unavailable in this browser. Enable hardware acceleration to visit The Little Garden.</div>';
    console.error("PixiJS init failed:", err);
    return;
  }

  stageEl.appendChild(app.canvas);

  // Load 4-layer SpritePilot Forest parallax (adapted to Risograph palette)
  const [skyTex, farTex, midTex, nearTex] = await Promise.all([
    Assets.load("./assets/backgrounds/forest-1-sky.png"),
    Assets.load("./assets/backgrounds/forest-2-far.png"),
    Assets.load("./assets/backgrounds/forest-3-middle.png"),
    Assets.load("./assets/backgrounds/forest-4-near.png"),
  ]);

  // Load SpritePilot CC0 weather sprite sheets
  const [
    rainTex,
    splashTex,
    snowTex,
    leavesTex,
    cloudTex,
    fireflyTex,
    windTex,
    lightningTex,
  ] = await Promise.all([
    Assets.load("./assets/weather/rain-32px_strip16.png"),
    Assets.load("./assets/weather/rain-splash-32px_strip8.png"),
    Assets.load("./assets/weather/snow-32px_strip16.png"),
    Assets.load("./assets/weather/falling-leaves-32px_strip16.png"),
    Assets.load("./assets/weather/cloud-32px_strip12.png"),
    Assets.load("./assets/weather/fireflies-32px_strip16.png"),
    Assets.load("./assets/weather/wind-gust-32px_strip12.png"),
    Assets.load("./assets/weather/lightning-32px_strip9.png"),
  ]);

  const weatherFrames = {
    rain: sliceStrip(rainTex, 32, 32),
    splash: sliceStrip(splashTex, 32, 32),
    snow: sliceStrip(snowTex, 32, 32),
    leaves: sliceStrip(leavesTex, 32, 32),
    cloud: sliceStrip(cloudTex, 32, 32),
    firefly: sliceStrip(fireflyTex, 32, 32),
    wind: sliceStrip(windTex, 32, 32),
    lightning: sliceStrip(lightningTex, 32, 32),
  };

  // --- Layered scene graph ---
  const bgLayer = new Container();
  const skySprite = new TilingSprite({ texture: skyTex, width: LOGICAL_W, height: LOGICAL_H });
  const farSprite = new TilingSprite({ texture: farTex, width: LOGICAL_W, height: LOGICAL_H });
  const midSprite = new TilingSprite({ texture: midTex, width: LOGICAL_W, height: LOGICAL_H });
  const nearSprite = new TilingSprite({ texture: nearTex, width: LOGICAL_W, height: LOGICAL_H });
  bgLayer.addChild(skySprite, farSprite, midSprite, nearSprite);
  app.stage.addChild(bgLayer);

  // Midnight stars & crescent moon (visible in Night preset)
  const nightLayer = new Container();
  // Crisp pixel crescent moon (true polygon — no dark box cutout over twilight sky)
  const moonG = new Graphics();
  moonG.rect(334, 18, 6, 2).fill(PALETTE.paper);
  moonG.rect(332, 20, 4, 2).fill(PALETTE.paper);
  moonG.rect(330, 22, 4, 6).fill(PALETTE.paper);
  moonG.rect(332, 28, 4, 2).fill(PALETTE.paper);
  moonG.rect(334, 30, 6, 2).fill(PALETTE.paper);
  moonG.rect(338, 28, 2, 2).fill(PALETTE.paper);
  moonG.rect(338, 20, 2, 2).fill(PALETTE.paper);
  const starPositions = [
    [28, 18], [72, 32], [118, 14], [164, 28], [214, 16], [262, 30], [298, 14], [362, 42], [44, 48], [192, 44],
  ];
  const starSprites = starPositions.map(([sx, sy]) => {
    const g = new Graphics();
    g.rect(sx, sy, 2, 2).fill(PALETTE.paper);
    return g;
  });
  nightLayer.addChild(moonG, ...starSprites);
  nightLayer.visible = false;
  app.stage.addChild(nightLayer);

  // Subtle ambient snow accumulation strip (Winter preset)
  const snowGround = new Graphics();
  for (let x = 0; x < LOGICAL_W; x += 6) {
    const h = 2 + ((x * 5) % 2);
    snowGround.rect(x, GROUND_Y - 2, 6, h).fill({ color: PALETTE.paper, alpha: 0.52 });
  }
  snowGround.visible = false;
  app.stage.addChild(snowGround);

  // Drifting SpritePilot clouds (tinted warm muted stone to match Risograph palette)
  const cloudLayer = new Container();
  const clouds = [];
  for (let i = 0; i < 3; i++) {
    const c = new AnimatedSprite(weatherFrames.cloud);
    c.animationSpeed = 0.05;
    c.tint = PALETTE.stone;
    c.alpha = 0.28;
    c.scale.set(1.5 + (i % 2) * 0.5);
    c.x = i * 145 + 16;
    c.y = 14 + (i % 2) * 18;
    c.play();
    cloudLayer.addChild(c);
    clouds.push({ sprite: c, vx: 3 + i * 1.4 });
  }
  app.stage.addChild(cloudLayer);

  // Subtle weather tint overlay (NEVER blurs or glows foreground cats)
  const tintOverlay = new Graphics();
  tintOverlay.rect(0, 0, LOGICAL_W, LOGICAL_H).fill(0xffffff);
  app.stage.addChild(tintOverlay);

  // Subtle Warm Obsidian ground contrast band BEHIND cats so original sprites pop cleanly
  const groundScrim = new Graphics();
  groundScrim.rect(0, GROUND_Y - 30, LOGICAL_W, 12).fill({ color: PALETTE.obsidian, alpha: 0.16 });
  groundScrim.rect(0, GROUND_Y - 18, LOGICAL_W, 18).fill({ color: PALETTE.obsidian, alpha: 0.30 });
  groundScrim.rect(0, GROUND_Y, LOGICAL_W, LOGICAL_H - GROUND_Y).fill({ color: PALETTE.obsidian, alpha: 0.42 });
  app.stage.addChild(groundScrim);

  // Cats container (rendered crisp on top of background, under front rain)
  const catsLayer = new Container();
  app.stage.addChild(catsLayer);

  // Foreground weather FX layer
  const wxLayer = new Container();
  app.stage.addChild(wxLayer);

  // Rain streaks + splashes
  const rainSprites = [];
  for (let i = 0; i < 14; i++) {
    const r = new AnimatedSprite(weatherFrames.rain);
    r.animationSpeed = 0.38;
    r.alpha = i % 2 === 0 ? 0.55 : 0.32;
    r.x = (i * 31) % LOGICAL_W;
    r.y = ((i * 53) % (LOGICAL_H - 20)) - 10;
    r.gotoAndPlay(i % weatherFrames.rain.length);
    wxLayer.addChild(r);
    rainSprites.push({ sprite: r, vy: i % 2 === 0 ? 96 : 64 });
  }
  const splashes = [];
  for (let i = 0; i < 6; i++) {
    const s = new AnimatedSprite(weatherFrames.splash);
    s.animationSpeed = 0.24;
    s.alpha = 0.52;
    s.x = 24 + i * 62;
    s.y = GROUND_Y - 28;
    s.gotoAndPlay(i % weatherFrames.splash.length);
    wxLayer.addChild(s);
    splashes.push(s);
  }

  // Snowflakes
  const snowSprites = [];
  for (let i = 0; i < 14; i++) {
    const s = new AnimatedSprite(weatherFrames.snow);
    s.animationSpeed = 0.14;
    s.alpha = 0.72;
    s.x = (i * 29) % LOGICAL_W;
    s.y = (i * 41) % LOGICAL_H;
    s.gotoAndPlay(i % weatherFrames.snow.length);
    wxLayer.addChild(s);
    snowSprites.push({ sprite: s, vx: (i % 2 === 0 ? 1 : -1) * 6, vy: 14 + (i % 3) * 5 });
  }

  // Autumn falling leaves
  const leafSprites = [];
  for (let i = 0; i < 8; i++) {
    const l = new AnimatedSprite(weatherFrames.leaves);
    l.animationSpeed = 0.12;
    l.tint = i % 2 === 0 ? PALETTE.persimmon : PALETTE.gold;
    l.alpha = 0.85;
    l.x = (i * 49) % LOGICAL_W;
    l.y = (i * 37) % LOGICAL_H;
    l.gotoAndPlay(i % weatherFrames.leaves.length);
    wxLayer.addChild(l);
    leafSprites.push({ sprite: l, vx: 12 + (i % 3) * 5, vy: 16 + (i % 2) * 7, phase: i * 1.1 });
  }

  // Wind gusts
  const windSprites = [];
  for (let i = 0; i < 2; i++) {
    const w = new AnimatedSprite(weatherFrames.wind);
    w.animationSpeed = 0.18;
    w.alpha = 0.36;
    w.x = i * 210;
    w.y = 74 + i * 56;
    w.gotoAndPlay(i * 4);
    wxLayer.addChild(w);
    windSprites.push(w);
  }

  // Fireflies (Dusk & Midnight)
  const fireflySprites = [];
  for (let i = 0; i < 6; i++) {
    const ff = new AnimatedSprite(weatherFrames.firefly);
    ff.animationSpeed = 0.16;
    ff.tint = i % 2 === 0 ? PALETTE.gold : PALETTE.sage;
    ff.alpha = 0.85;
    ff.x = 34 + i * 58;
    ff.y = 88 + (i % 3) * 26;
    ff.gotoAndPlay(i * 2);
    wxLayer.addChild(ff);
    fireflySprites.push({ sprite: ff, baseY: ff.y, phase: i * 1.4, vx: (i % 2 === 0 ? 1 : -1) * 5 });
  }

  // Occasional lightning flash (Rainy Evening)
  const lightning = new AnimatedSprite(weatherFrames.lightning);
  lightning.animationSpeed = 0.32;
  lightning.loop = false;
  lightning.x = 240;
  lightning.y = 10;
  lightning.scale.set(2);
  lightning.visible = false;
  wxLayer.addChild(lightning);
  let lightningTimer = 6.5;

  // Bouncy Persimmon yarn ball
  const yarnG = new Graphics();
  yarnG.rect(-4, -4, 8, 8).fill(PALETTE.obsidian);
  yarnG.rect(-3, -4, 6, 8).fill(PALETTE.persimmon);
  yarnG.rect(-4, -3, 8, 6).fill(PALETTE.persimmon);
  yarnG.rect(-2, -1, 4, 1).fill(PALETTE.paper);
  yarnG.rect(-1, 1, 3, 1).fill(PALETTE.paper);
  yarnG.visible = false;
  catsLayer.addChild(yarnG);
  const yarn = { active: false, x: 0, y: 0, vx: 0, vy: 0, restTimer: 0 };

  // Load LuizMelo CC0 cat sprite sheets (50x50 frames, nearest-neighbour crisp)
  const cats = [];
  for (const spec of CAT_SPECS) {
    const animTextures = {};
    await Promise.all(
      ANIM_LIST.map(async (anim) => {
        try {
          const tex = await Assets.load(`./assets/cats/${spec.id}/${anim.file}`);
          animTextures[anim.key] = { frames: sliceStrip(tex, 50, 50), ...anim };
        } catch {
          // Skip missing optional animation (e.g. Itch)
        }
      })
    );

    const holder = new Container();
    holder.x = spec.x;
    holder.y = GROUND_Y;
    holder.eventMode = "static";
    holder.cursor = "pointer";

    // Crisp ground contact shadow for clear separation from foliage
    const shadow = new Graphics();
    shadow.rect(-15, -1, 30, 3).fill({ color: PALETTE.obsidian, alpha: 0.65 });
    holder.addChild(shadow);

    const sprite = new AnimatedSprite(animTextures.idle.frames);
    sprite.anchor.set(0.5, CAT_ANCHOR_Y); // Align actual pixel paws (y=32) squarely on grass line
    sprite.scale.set(spec.facing * CAT_SCALE, CAT_SCALE);
    holder.addChild(sprite);

    // Compact pixel speech bubble
    const bubbleG = new Graphics();
    const bubbleText = new Text({
      text: "",
      style: {
        fontFamily: "monospace",
        fontSize: 8,
        fontWeight: "bold",
        fill: PALETTE.obsidian,
      },
    });
    const bubbleBox = new Container();
    bubbleBox.addChild(bubbleG, bubbleText);
    bubbleBox.visible = false;
    holder.addChild(bubbleBox);

    catsLayer.addChild(holder);

    const cat = {
      ...spec,
      holder,
      sprite,
      animTextures,
      bubbleBox,
      bubbleG,
      bubbleText,
      bubbleTimer: 0,
      state: spec.initialState,
      stateTimer: 2.5 + Math.random() * 2.5,
      targetX: null,
      hopY: 0,
      hopVy: 0,
    };

    function playAnim(key) {
      const def = cat.animTextures[key] || cat.animTextures.idle;
      if (!def) return;
      if (cat.sprite.textures !== def.frames) {
        cat.sprite.textures = def.frames;
        cat.sprite.animationSpeed = def.speed;
        cat.sprite.loop = def.loop;
        cat.sprite.gotoAndPlay(0);
      } else if (!cat.sprite.playing) {
        cat.sprite.play();
      }
    }

    function speak(msg, secs = 1.8) {
      cat.bubbleText.text = msg;
      const bw = Math.ceil(cat.bubbleText.width) + 8;
      const bh = 12;
      cat.bubbleG.clear();
      cat.bubbleG.rect(-bw / 2, -56, bw, bh).fill(PALETTE.paper);
      cat.bubbleG.rect(-bw / 2, -56, bw, bh).stroke({ color: PALETTE.obsidian, width: 1 });
      cat.bubbleText.x = -bw / 2 + 4;
      cat.bubbleText.y = -55;
      cat.bubbleBox.visible = true;
      cat.bubbleTimer = secs;
    }

    cat.playAnim = playAnim;
    cat.speak = speak;
    playAnim(cat.state);

    holder.on("pointerover", () => {
      if (cat.state !== "sleeping1") {
        cat.speak("?", 0.8);
      }
    });

    holder.on("pointerdown", (ev) => {
      ev.stopPropagation();
      if (cat.state === "sleeping1") {
        cat.state = "stretching";
        cat.playAnim("stretching");
        cat.stateTimer = 2.4;
        cat.speak("yawn...", 1.6);
        setStatus(`${cat.name} woke up and stretched.`);
      } else {
        cat.state = "meow";
        cat.playAnim("meow");
        cat.stateTimer = 1.3;
        cat.hopVy = -68;
        const msg = cat.phrases[Math.floor(Math.random() * cat.phrases.length)];
        cat.speak(msg, 1.5);
        setStatus(`You petted ${cat.name} (${cat.trait}).`);
      }
    });

    cats.push(cat);
  }

  // Click empty ground to call nearest awake cat
  bgLayer.eventMode = "static";
  bgLayer.on("pointerdown", (ev) => {
    const pos = ev.global;
    const tx = Math.max(MIN_X, Math.min(MAX_X, pos.x));
    const awake = cats
      .filter((c) => c.state !== "sleeping1")
      .sort((a, b) => Math.abs(a.holder.x - tx) - Math.abs(b.holder.x - tx));
    const chosen = awake[0] || cats[0];
    chosen.targetX = tx;
    chosen.state = "walk";
    chosen.facing = tx >= chosen.holder.x ? 1 : -1;
    chosen.sprite.scale.set(chosen.facing * CAT_SCALE, CAT_SCALE);
    chosen.playAnim("walk");
    chosen.stateTimer = 5.0;
    chosen.speak("!", 0.7);
    setStatus(`${chosen.name} is trotting over.`);
  });

  // Weather switcher (no page reload, preserves cat positions & state!)
  let currentWeather = "dusk";
  function applyWeather(key) {
    const preset = WEATHER_PRESETS[key] || WEATHER_PRESETS.dusk;
    currentWeather = key;
    skySprite.tint = preset.skyTint;
    farSprite.tint = preset.layerTint;
    midSprite.tint = preset.layerTint;
    nearSprite.tint = preset.layerTint;
    tintOverlay.clear().rect(0, 0, LOGICAL_W, LOGICAL_H).fill({ color: preset.overlayColor, alpha: preset.overlayAlpha });

    cloudLayer.visible = preset.clouds;
    nightLayer.visible = preset.stars;
    snowGround.visible = preset.snow;
    rainSprites.forEach((r) => (r.sprite.visible = preset.rain));
    splashes.forEach((s) => (s.visible = preset.rain));
    snowSprites.forEach((s) => (s.sprite.visible = preset.snow));
    leafSprites.forEach((l) => (l.sprite.visible = preset.leaves));
    windSprites.forEach((w) => (w.visible = preset.wind));
    fireflySprites.forEach((f) => (f.sprite.visible = preset.fireflies));
    if (!preset.lightning) lightning.visible = false;

    wxButtons.forEach((b) => b.classList.toggle("active", b.dataset.weather === key));
    setStatus(`Weather: ${preset.label}.`);
  }

  wxButtons.forEach((btn) => {
    btn.addEventListener("click", () => applyWeather(btn.dataset.weather));
  });

  function throwYarn() {
    yarn.active = true;
    yarn.x = 60 + Math.random() * (LOGICAL_W - 120);
    yarn.y = 46;
    yarn.vx = (yarn.x > LOGICAL_W * 0.5 ? -1 : 1) * (58 + Math.random() * 26);
    yarn.vy = -25;
    yarn.restTimer = 0;
    yarnG.visible = true;

    const chaser =
      cats
        .filter((c) => c.state !== "sleeping1")
        .sort((a, b) => {
          const biasA = a.trait === "curious" ? -50 : 0;
          const biasB = b.trait === "curious" ? -50 : 0;
          return Math.abs(a.holder.x - yarn.x) + biasA - (Math.abs(b.holder.x - yarn.x) + biasB);
        })[0] || cats[0];
    chaser.state = "run";
    chaser.playAnim("run");
    chaser.stateTimer = 5.5;
    chaser.speak("!", 0.8);
    setStatus(`${chaser.name} is chasing the yarn ball!`);
  }

  function wakeAll() {
    let count = 0;
    for (const c of cats) {
      if (c.state === "sleeping1") {
        c.state = "stretching";
        c.playAnim("stretching");
        c.stateTimer = 2.4;
        c.speak("yawn...", 1.5);
        count++;
      }
    }
    setStatus(count ? "All cats woke up and stretched." : "Everyone is already awake.");
  }

  const params = new URLSearchParams(window.location.search);
  const initialWx = params.get("weather");
  applyWeather(WEATHER_PRESETS[initialWx] ? initialWx : "autumn");

  let userPaused = false;
  let isVisible = true;
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver((entries) => {
      isVisible = entries[0] ? entries[0].isIntersecting : true;
    });
    observer.observe(stageEl);
  }
  const osReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let reducedMode = osReducedMotion;

  function syncAmbientButton() {
    if (!btnAmbient) return;
    btnAmbient.textContent = reducedMode ? "Motion: Reduced" : "Motion: Full";
    btnAmbient.setAttribute("aria-pressed", String(reducedMode));
  }
  syncAmbientButton();
  if (osReducedMotion) {
    setStatus("Reduced ambient motion active. Click Motion: Reduced for full animation.");
  }

  btnYarn?.addEventListener("click", throwYarn);
  btnWake?.addEventListener("click", wakeAll);
  btnAmbient?.addEventListener("click", () => {
    reducedMode = !reducedMode;
    syncAmbientButton();
    setStatus(reducedMode ? "Reduced ambient motion enabled." : "Full motion enabled.");
  });
  btnMotion?.addEventListener("click", () => {
    userPaused = !userPaused;
    btnMotion.textContent = userPaused ? "Resume" : "Pause";
    btnMotion.setAttribute("aria-pressed", String(userPaused));
    setStatus(userPaused ? "Garden paused." : "Garden resumed.");
  });
  window.addEventListener("keydown", (ev) => {
    if (ev.key === "y" || ev.key === "Y") throwYarn();
  });

  function isMovingState(state) {
    return state === "walk" || state === "run";
  }

  function startWalking(c, minSec = 3.2, maxSec = 5.6) {
    c.state = "walk";
    if (c.holder.x > LOGICAL_W * 0.72) c.facing = -1;
    else if (c.holder.x < LOGICAL_W * 0.28) c.facing = 1;
    else c.facing = Math.random() < 0.5 ? 1 : -1;
    c.sprite.scale.set(c.facing * CAT_SCALE, CAT_SCALE);
    c.stateTimer = minSec + Math.random() * (maxSec - minSec);
    c.playAnim("walk");
  }

  function pickNextState(c) {
    const r = Math.random();
    if (currentWeather === "rain" && r < 0.30) {
      c.targetX = c.shelterX;
      c.state = "sitting";
      c.playAnim("sitting");
      c.stateTimer = 2.6 + Math.random() * 1.8;
      return;
    }
    if (currentWeather === "night" && r < 0.32) {
      c.state = r < 0.18 ? "sleeping1" : "sitting";
      c.playAnim(c.state);
      c.stateTimer = 2.8 + Math.random() * 2.0;
      return;
    }
    if (c.trait === "sleepy") {
      if (r < 0.42) { startWalking(c, 3.0, 5.2); return; }
      else if (r < 0.62) c.state = "sleeping1";
      else if (r < 0.80) c.state = "sitting";
      else c.state = "licking_1";
    } else if (c.trait === "friendly") {
      if (r < 0.52) { startWalking(c, 3.2, 5.6); return; }
      else if (r < 0.68) c.state = "idle";
      else if (r < 0.82) c.state = "sitting";
      else if (r < 0.92) c.state = "licking_1";
      else c.state = "stretching";
    } else {
      if (r < 0.64) { startWalking(c, 3.4, 6.0); return; }
      else if (r < 0.78) {
        c.state = "run";
        c.facing = c.holder.x > LOGICAL_W * 0.65 ? -1 : (c.holder.x < LOGICAL_W * 0.35 ? 1 : (Math.random() < 0.5 ? 1 : -1));
        c.sprite.scale.set(c.facing * CAT_SCALE, CAT_SCALE);
        c.stateTimer = 1.6 + Math.random() * 1.2;
        c.playAnim("run");
        return;
      }
      else if (r < 0.90) c.state = "idle";
      else c.state = "itch";
    }
    c.stateTimer = 1.8 + Math.random() * 2.0;
    c.playAnim(c.state);
  }

  let worldTime = 0;
  // Read-only state snapshot for automated QA verification
  window.__GARDEN_STATE__ = () => ({
    weather: currentWeather,
    paused: userPaused,
    reducedMode,
    osReducedMotion,
    worldTime: Number(worldTime.toFixed(2)),
    cats: cats.map((c) => ({
      id: c.id,
      x: Number(c.holder.x.toFixed(1)),
      y: Number(c.holder.y.toFixed(1)),
      state: c.state,
      scale: Math.abs(c.sprite.scale.x),
    })),
  });

  app.ticker.add((ticker) => {
    // Always pause when explicitly paused or hidden/off-screen.
    // Reduced-motion preference tones down ambient effects instead of freezing the app.
    if (userPaused || document.hidden || !isVisible) return;
    const rawDt = Math.min(0.05, ticker.deltaMS / 1000);
    const ambientScale = reducedMode ? 0.35 : 1;
    const catDt = reducedMode ? rawDt * 0.65 : rawDt;
    const dt = rawDt * ambientScale;
    worldTime += rawDt;

    // Gentle multi-layer parallax drift
    skySprite.tilePosition.x -= dt * 0.9;
    farSprite.tilePosition.x -= dt * 2.4;
    midSprite.tilePosition.x -= dt * 4.8;
    nearSprite.tilePosition.x -= dt * 7.6;

    // Drifting clouds
    if (cloudLayer.visible) {
      for (const cl of clouds) {
        cl.sprite.x += cl.vx * dt;
        if (cl.sprite.x > LOGICAL_W + 20) cl.sprite.x = -64;
      }
    }

    // Active weather motion
    const preset = WEATHER_PRESETS[currentWeather];
    if (preset.rain) {
      rainSprites.forEach((r, idx) => {
        r.sprite.visible = !reducedMode || idx % 3 === 0;
        r.sprite.y += r.vy * dt;
        r.sprite.x -= 12 * dt;
        if (r.sprite.y > LOGICAL_H) {
          r.sprite.y = -32;
          r.sprite.x = ((r.sprite.x + 120) % LOGICAL_W);
        }
      });
      if (preset.lightning && !reducedMode) {
        lightningTimer -= dt;
        if (lightningTimer <= 0) {
          lightning.visible = true;
          lightning.gotoAndPlay(0);
          lightningTimer = 7 + Math.random() * 6;
        }
        if (lightning.visible && !lightning.playing) lightning.visible = false;
      } else {
        lightning.visible = false;
      }
    }

    if (preset.snow) {
      snowSprites.forEach((s, idx) => {
        s.sprite.visible = !reducedMode || idx % 2 === 0;
        s.sprite.y += s.vy * dt;
        s.sprite.x = ((s.sprite.x + s.vx * dt) % LOGICAL_W + LOGICAL_W) % LOGICAL_W;
        if (s.sprite.y > LOGICAL_H) s.sprite.y = -32;
      });
    }

    if (preset.leaves) {
      leafSprites.forEach((l, idx) => {
        l.sprite.visible = !reducedMode || idx % 2 === 0;
        l.sprite.y += l.vy * dt;
        l.sprite.x += (l.vx + Math.sin(worldTime * 2 + l.phase) * 9) * dt;
        if (l.sprite.y > LOGICAL_H) l.sprite.y = -24;
        if (l.sprite.x > LOGICAL_W + 20) l.sprite.x = -24;
      });
    }

    if (preset.wind) {
      for (const w of windSprites) {
        w.visible = !reducedMode;
        w.x += 28 * dt;
        if (w.x > LOGICAL_W + 20) w.x = -40;
      }
    }

    if (preset.fireflies) {
      for (const ff of fireflySprites) {
        ff.sprite.x = ((ff.sprite.x + ff.vx * dt) % LOGICAL_W + LOGICAL_W) % LOGICAL_W;
        ff.sprite.y = ff.baseY + Math.sin(worldTime * 1.8 + ff.phase) * (reducedMode ? 2 : 6);
      }
    }

    if (preset.stars) {
      starSprites.forEach((st, i) => {
        st.alpha = reducedMode ? 0.75 : (Math.sin(worldTime * 1.6 + i * 1.3) > 0.1 ? 0.95 : 0.35);
      });
    }

    // Yarn physics
    if (yarn.active) {
      yarn.vy += 240 * catDt;
      yarn.x += yarn.vx * catDt;
      yarn.y += yarn.vy * catDt;
      if (yarn.y >= GROUND_Y - 4) {
        yarn.y = GROUND_Y - 4;
        yarn.vy = Math.abs(yarn.vy) > 24 ? -yarn.vy * 0.56 : 0;
        yarn.vx *= Math.pow(0.28, catDt);
      }
      if (yarn.x < 18) { yarn.x = 18; yarn.vx = Math.abs(yarn.vx) * 0.72; }
      if (yarn.x > LOGICAL_W - 18) { yarn.x = LOGICAL_W - 18; yarn.vx = -Math.abs(yarn.vx) * 0.72; }
      yarnG.x = yarn.x;
      yarnG.y = yarn.y;
      if (Math.abs(yarn.vx) < 2 && yarn.y >= GROUND_Y - 4.5) {
        yarn.restTimer += catDt;
        if (yarn.restTimer > 9) { yarn.active = false; yarnG.visible = false; }
      }
    }

    // Guarantee at least one cat is always visibly exploring
    const anyMoving = cats.some((c) => isMovingState(c.state) || c.targetX !== null);
    if (!anyMoving) {
      const candidate = [...cats].sort((a, b) => a.stateTimer - b.stateTimer)[0];
      if (candidate) startWalking(candidate, 3.6, 5.8);
    }

    // Update cats
    for (const c of cats) {
      if (c.bubbleTimer > 0) {
        c.bubbleTimer -= catDt;
        if (c.bubbleTimer <= 0) c.bubbleBox.visible = false;
      }

      if (c.hopY < 0 || c.hopVy !== 0) {
        c.hopVy += 320 * catDt;
        c.hopY += c.hopVy * catDt;
        if (c.hopY >= 0) { c.hopY = 0; c.hopVy = 0; }
        c.holder.y = GROUND_Y + c.hopY;
      }

      c.stateTimer -= catDt;
      if (c.state === "run" && yarn.active) {
        const dx = yarn.x - c.holder.x;
        if (Math.abs(dx) > 18) {
          c.facing = dx >= 0 ? 1 : -1;
          c.sprite.scale.set(c.facing * CAT_SCALE, CAT_SCALE);
          c.holder.x += c.facing * c.speed * 1.9 * catDt;
        } else {
          yarn.vx = c.facing * (70 + Math.random() * 20);
          yarn.vy = -78;
          yarn.restTimer = 0;
          c.hopVy = -58;
          c.speak("boop!", 0.9);
          if (c.stateTimer <= 1.0) pickNextState(c);
        }
      } else if (c.state === "run") {
        c.holder.x += c.facing * c.speed * 1.55 * catDt;
        if (c.holder.x <= MIN_X) { c.holder.x = MIN_X; c.facing = 1; c.sprite.scale.set(CAT_SCALE, CAT_SCALE); }
        if (c.holder.x >= MAX_X) { c.holder.x = MAX_X; c.facing = -1; c.sprite.scale.set(-CAT_SCALE, CAT_SCALE); }
      } else if (c.targetX !== null) {
        const dx = c.targetX - c.holder.x;
        if (Math.abs(dx) > 6) {
          c.facing = dx >= 0 ? 1 : -1;
          c.sprite.scale.set(c.facing * CAT_SCALE, CAT_SCALE);
          c.holder.x += c.facing * c.speed * catDt;
          c.playAnim("walk");
        } else {
          c.targetX = null;
          c.state = "sitting";
          c.playAnim("sitting");
          c.stateTimer = 2.2;
        }
      } else if (c.state === "walk") {
        c.holder.x += c.facing * c.speed * catDt;
        if (c.holder.x <= MIN_X) { c.holder.x = MIN_X; c.facing = 1; c.sprite.scale.set(CAT_SCALE, CAT_SCALE); }
        if (c.holder.x >= MAX_X) { c.holder.x = MAX_X; c.facing = -1; c.sprite.scale.set(-CAT_SCALE, CAT_SCALE); }
      }

      if (c.stateTimer <= 0 && c.targetX === null) {
        pickNextState(c);
      }

      // Stronger collision separation scaled for 1.5x cats so sprites never overlap
      for (const other of cats) {
        if (other === c) continue;
        const dx = c.holder.x - other.holder.x;
        if (Math.abs(dx) < MIN_CAT_GAP) {
          const push = dx === 0 ? (c.id < other.id ? -1 : 1) : Math.sign(dx);
          c.holder.x += push * 26 * catDt;
        }
      }

      c.holder.x = Math.max(MIN_X, Math.min(MAX_X, c.holder.x));
    }
  });
}

init();
