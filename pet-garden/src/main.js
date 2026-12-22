/* The Little Garden v2 - PixiJS 8.24.0 + Official CC0 Sprites
 * Cats: LuizMelo Pet Cats Pack (CC0) - 50x50 frames, 9 animations per cat
 * Environment & Weather: SpritePilot (CC0) - 4-layer Forest parallax + 8 weather strips
 * Behaviour Engine: Autonomous PetBrain adapted from Webmeji (Unlicense)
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
import { PetBrain, SUPPORTED_ANIMATIONS } from "./behaviour.js";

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
    x: 82,
    speed: 38,
    facing: 1,
    shelterX: 72,
    phrases: ["mrrp!", "meow!", "yarn?", "hi!"],
  },
  {
    id: "mochi",
    name: "Mochi",
    trait: "relaxed",
    x: 192,
    speed: 28,
    facing: -1,
    shelterX: 292,
    phrases: ["purr", "zzz", "pet?", "mew!"],
  },
  {
    id: "mocha",
    name: "Mocha",
    trait: "playful",
    x: 304,
    speed: 34,
    facing: -1,
    shelterX: 308,
    phrases: ["mrrp!", "play?", "hi!", "boop!"],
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
  // Crisp pixel crescent moon (true polygon - no dark box cutout over twilight sky)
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
  catsLayer.sortableChildren = true;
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

    const brain = new PetBrain(spec, {
      minX: MIN_X,
      maxX: MAX_X,
      midX: LOGICAL_W * 0.5,
    });

    const cat = {
      ...spec,
      holder,
      sprite,
      shadow,
      animTextures,
      bubbleBox,
      bubbleG,
      bubbleText,
      bubbleTimer: 0,
      brain,
      hopY: 0,
      hopVy: 0,
      dragging: false,
      falling: false,
      fallVy: 0,
      dragOffsetX: 0,
      dragOffsetY: 0,
      dragStartX: 0,
      dragStartY: 0,
      dragMoved: false,
      blockedTime: 0,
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

    function setFacing(dir) {
      if (!dir) return;
      cat.facing = dir >= 0 ? 1 : -1;
      cat.sprite.scale.set(cat.facing * CAT_SCALE, CAT_SCALE);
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

    function applyBehaviour(name, opts = {}, isInterrupt = false) {
      const def = isInterrupt
        ? cat.brain.interrupt(name, cat.holder.x, opts)
        : cat.brain.startBehaviour(name, cat.holder.x, opts);
      if (cat.brain.targetX !== null) {
        const dx = cat.brain.targetX - cat.holder.x;
        if (Math.abs(dx) > 2) setFacing(dx);
      }
      playAnim(def.anim);
      return def;
    }

    cat.playAnim = playAnim;
    cat.setFacing = setFacing;
    cat.speak = speak;
    cat.applyBehaviour = applyBehaviour;

    // Independent initial behaviours so each cat starts with its own distinct rhythm
    if (cat.id === "marmalade") {
      applyBehaviour("explore", { targetX: 224 });
    } else if (cat.id === "mochi") {
      applyBehaviour("sit", { minDuration: 1.8, maxDuration: 3.4 });
    } else {
      applyBehaviour("wander", { targetX: 162 });
    }

    holder.on("pointerover", () => {
      if (!cat.brain.isSleeping() && !cat.dragging) {
        cat.speak("?", 0.8);
      }
    });

    holder.on("pointerdown", (ev) => {
      ev.stopPropagation();
      const pos = ev.global;
      activeDragCat = cat;
      cat.dragStartX = pos.x;
      cat.dragStartY = pos.y;
      cat.dragOffsetX = cat.holder.x - pos.x;
      cat.dragOffsetY = cat.holder.y - pos.y;
      cat.dragMoved = false;
      cat.dragging = false;
    });

    cats.push(cat);
  }

  // Global drag-and-drop (Webmeji-inspired) while preserving short click-to-pet/wake
  let activeDragCat = null;
  app.stage.eventMode = "static";
  app.stage.hitArea = new Rectangle(0, 0, LOGICAL_W, LOGICAL_H);
  app.stage.on("pointermove", (ev) => {
    if (!activeDragCat) return;
    const pos = ev.global;
    const dist = Math.hypot(pos.x - activeDragCat.dragStartX, pos.y - activeDragCat.dragStartY);
    if (!activeDragCat.dragging && dist >= 6) {
      activeDragCat.dragging = true;
      activeDragCat.dragMoved = true;
      activeDragCat.falling = false;
      activeDragCat.playAnim("idle");
      activeDragCat.speak("!", 0.9);
      setStatus(`Carrying ${activeDragCat.name}...`);
    }
    if (activeDragCat.dragging) {
      activeDragCat.holder.x = Math.max(MIN_X, Math.min(MAX_X, pos.x + activeDragCat.dragOffsetX));
      activeDragCat.holder.y = Math.max(42, Math.min(GROUND_Y, pos.y + activeDragCat.dragOffsetY));
      activeDragCat.shadow.alpha = Math.max(0.18, 1 - (GROUND_Y - activeDragCat.holder.y) / 140);
      activeDragCat.shadow.y = GROUND_Y - activeDragCat.holder.y;
    }
  });

  function finishDrag() {
    if (!activeDragCat) return;
    const cat = activeDragCat;
    activeDragCat = null;
    if (cat.dragMoved) {
      cat.dragging = false;
      if (cat.holder.y < GROUND_Y - 2) {
        cat.falling = true;
        cat.fallVy = 0;
      } else {
        cat.holder.y = GROUND_Y;
        cat.shadow.y = 0;
        cat.shadow.alpha = 1;
        cat.applyBehaviour("observe", { minDuration: 0.9, maxDuration: 1.8 }, true);
      }
      setStatus(`${cat.name} landed softly.`);
      return;
    }
    // Short click: pet or wake
    if (cat.brain.isSleeping()) {
      cat.applyBehaviour("stretch", { minDuration: 1.5, maxDuration: 2.1 }, true);
      cat.speak("yawn...", 1.6);
      setStatus(`${cat.name} woke up and stretched.`);
    } else {
      cat.applyBehaviour("social", { minDuration: 1.2, maxDuration: 1.7 }, true);
      cat.hopVy = -68;
      const msg = cat.phrases[Math.floor(Math.random() * cat.phrases.length)];
      cat.speak(msg, 1.5);
      setStatus(`You petted ${cat.name} (${cat.trait}).`);
    }
  }
  app.stage.on("pointerup", finishDrag);
  app.stage.on("pointerupoutside", finishDrag);

  // Click empty ground/sky to call nearest awake cat (cat holders stopPropagation)
  app.stage.on("pointerdown", (ev) => {
    if (activeDragCat) return;
    const pos = ev.global;
    const tx = Math.max(MIN_X, Math.min(MAX_X, pos.x));
    const awake = cats
      .filter((c) => !c.brain.isSleeping() && !c.dragging)
      .sort((a, b) => Math.abs(a.holder.x - tx) - Math.abs(b.holder.x - tx));
    const chosen = awake[0] || cats[0];
    chosen.applyBehaviour("wander", { targetX: tx, minDuration: 4.5, maxDuration: 6.5 }, true);
    chosen.speak("!", 0.7);
    setStatus(`${chosen.name} is trotting over.`);
  });

  // Weather switcher (no page reload, preserves cat positions & state!)
  let currentWeather = "autumn";
  function applyWeather(key) {
    const preset = WEATHER_PRESETS[key] || WEATHER_PRESETS.autumn;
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
        .filter((c) => !c.brain.isSleeping() && !c.dragging)
        .sort((a, b) => {
          const biasA = a.trait === "curious" || a.trait === "playful" ? -42 : 0;
          const biasB = b.trait === "curious" || b.trait === "playful" ? -42 : 0;
          return Math.abs(a.holder.x - yarn.x) + biasA - (Math.abs(b.holder.x - yarn.x) + biasB);
        })[0] || cats[0];
    chaser.applyBehaviour("run", { targetX: yarn.x, minDuration: 4.5, maxDuration: 6.2 }, true);
    chaser.speak("!", 0.8);
    setStatus(`${chaser.name} is chasing the yarn ball!`);
  }

  function wakeAll() {
    let count = 0;
    for (const c of cats) {
      if (c.brain.isSleeping()) {
        c.applyBehaviour("stretch", { minDuration: 1.5, maxDuration: 2.2 }, true);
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

  // Reusable scratch buffer for neighbour queries (zero per-frame heap churn)
  const otherScratch = [];
  let worldTime = 0;

  // Read-only state snapshot for automated QA verification
  window.__GARDEN_STATE__ = () => ({
    weather: currentWeather,
    paused: userPaused,
    reducedMode,
    osReducedMotion,
    supportedAnimations: SUPPORTED_ANIMATIONS,
    worldTime: Number(worldTime.toFixed(2)),
    cats: cats.map((c) => ({
      id: c.id,
      trait: c.trait,
      x: Number(c.holder.x.toFixed(1)),
      y: Number(c.holder.y.toFixed(1)),
      facing: c.facing,
      behaviour: c.brain.behaviour,
      anim: c.brain.anim,
      targetX: c.brain.targetX !== null ? Number(c.brain.targetX.toFixed(1)) : null,
      scale: Math.abs(c.sprite.scale.x),
    })),
  });

  app.ticker.add((ticker) => {
    // Pause when explicitly paused, tab hidden, or scrolled off-screen.
    // Reduced-motion preference gently tones down ambient effects without freezing pets.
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

    // Autonomous per-cat update (each PetBrain decides independently)
    for (let i = 0; i < cats.length; i++) {
      const c = cats[i];
      c.brain.tickCooldowns(catDt);

      if (c.bubbleTimer > 0) {
        c.bubbleTimer -= catDt;
        if (c.bubbleTimer <= 0) c.bubbleBox.visible = false;
      }

      if (c.dragging) {
        c.holder.zIndex = 200;
        continue;
      }

      // Gravity fall after drag release
      if (c.falling) {
        c.fallVy += 420 * catDt;
        c.holder.y += c.fallVy * catDt;
        if (c.holder.y >= GROUND_Y) {
          c.holder.y = GROUND_Y;
          c.falling = false;
          c.fallVy = 0;
          c.shadow.y = 0;
          c.shadow.alpha = 1;
          c.applyBehaviour("observe", { minDuration: 0.7, maxDuration: 1.4 }, true);
        } else {
          c.shadow.y = GROUND_Y - c.holder.y;
          c.shadow.alpha = Math.max(0.18, 1 - (GROUND_Y - c.holder.y) / 140);
        }
        c.holder.zIndex = 120;
        continue;
      }

      // Playful hop physics
      if (c.hopY < 0 || c.hopVy !== 0) {
        c.hopVy += 320 * catDt;
        c.hopY += c.hopVy * catDt;
        if (c.hopY >= 0) { c.hopY = 0; c.hopVy = 0; }
        c.holder.y = GROUND_Y + c.hopY;
        c.shadow.y = -c.hopY;
      }

      c.brain.timer -= catDt;
      c.brain.elapsed += catDt;

      // Active yarn chasing takes priority when running toward yarn
      if (c.brain.behaviour === "run" && yarn.active) {
        const dx = yarn.x - c.holder.x;
        if (Math.abs(dx) > 18) {
          c.setFacing(dx);
          c.holder.x += c.facing * c.speed * 1.85 * catDt;
        } else {
          yarn.vx = c.facing * (68 + Math.random() * 24);
          yarn.vy = -78;
          yarn.restTimer = 0;
          c.hopVy = -58;
          c.speak("boop!", 0.9);
          c.brain.targetX = yarn.x + c.facing * 42;
          if (c.brain.timer <= 0.8) {
            c.applyBehaviour("observe", { minDuration: 1.0, maxDuration: 2.0 });
          }
        }
      } else if (c.brain.targetX !== null) {
        const dx = c.brain.targetX - c.holder.x;
        const speedMult = c.brain.getSpeedMultiplier() || 1;
        const movePx = c.speed * speedMult * catDt;
        if (Math.abs(dx) > 5) {
          const prevX = c.holder.x;
          c.setFacing(dx);
          c.holder.x += Math.sign(dx) * Math.min(Math.abs(dx), movePx);
          c.playAnim(c.brain.anim);
          // Safety anti-stuck check if collision holds cat in place
          if (Math.abs(c.holder.x - prevX) < 0.05) {
            c.blockedTime += catDt;
            if (c.blockedTime > 1.4) {
              c.blockedTime = 0;
              c.brain.targetX = null;
              c.brain.timer = 0;
            }
          } else {
            c.blockedTime = 0;
          }
        } else {
          c.blockedTime = 0;
          c.brain.targetX = null;
          c.brain.timer = Math.min(c.brain.timer, 0.05);
        }
      }

      // Autonomous decision transition when timer expires
      if (c.brain.timer <= 0) {
        otherScratch.length = 0;
        for (let j = 0; j < cats.length; j++) {
          if (j === i) continue;
          otherScratch.push({
            id: cats[j].id,
            x: cats[j].holder.x,
            behaviour: cats[j].brain.behaviour,
          });
        }
        const def = c.brain.chooseNext(c.holder.x, {
          weather: currentWeather,
          yarn,
          otherCats: otherScratch,
        });
        if (c.brain.targetX !== null) {
          const dx = c.brain.targetX - c.holder.x;
          if (Math.abs(dx) > 2) c.setFacing(dx);
        }
        if (c.brain.behaviour === "social") {
          const msg = c.phrases[Math.floor(Math.random() * c.phrases.length)];
          c.speak(msg, 1.3);
        }
        c.playAnim(def.anim);
      }

      // Smooth collision avoidance & separation (never stack or walk through)
      for (let j = 0; j < cats.length; j++) {
        if (j === i) continue;
        const other = cats[j];
        if (other.dragging || other.falling) continue;
        const dx = c.holder.x - other.holder.x;
        if (Math.abs(dx) < MIN_CAT_GAP) {
          const push = dx === 0 ? (c.id < other.id ? -1 : 1) : Math.sign(dx);
          c.holder.x += push * 44 * catDt;
          if (Math.abs(dx) < 38) {
            c.holder.x += push * (38 - Math.abs(dx)) * 0.35;
          }
          // Gently steer away if both are wandering into each other
          if (
            c.brain.targetX !== null &&
            other.brain.targetX !== null &&
            Math.sign(c.brain.targetX - c.holder.x) === -push &&
            Math.abs(dx) < MIN_CAT_GAP * 0.85
          ) {
            c.brain.targetX = Math.max(MIN_X, Math.min(MAX_X, c.holder.x + push * 72));
          }
        }
      }

      // Clamp to walkable bounds & cleanly redirect at walls
      if (c.holder.x <= MIN_X) {
        c.holder.x = MIN_X;
        if (c.facing < 0) c.setFacing(1);
        if (c.brain.targetX !== null && c.brain.targetX <= MIN_X) {
          c.brain.targetX = Math.min(MAX_X, MIN_X + 90);
        }
      } else if (c.holder.x >= MAX_X) {
        c.holder.x = MAX_X;
        if (c.facing > 0) c.setFacing(-1);
        if (c.brain.targetX !== null && c.brain.targetX >= MAX_X) {
          c.brain.targetX = Math.max(MIN_X, MAX_X - 90);
        }
      }

      // Subtle depth order: active/moving cats layer slightly in front
      c.holder.zIndex = c.brain.isMoving() ? 20 + i : 10 + i;
    }
  });
}

init();
