/* The Little Garden — Interactive Risograph Pixel Pet Garden
 * Original pixel-art simulation using strictly the 8 locked Risograph Studio tokens.
 * Zero external dependencies, zero network requests.
 */
(() => {
  "use strict";

  const PALETTE = {
    obsidian: "#141210",
    walnut: "#1E1A17",
    slate: "#352E28",
    paper: "#F4EFE6",
    stone: "#A39A8E",
    persimmon: "#E85D3F",
    sage: "#7FB685",
    gold: "#E5B869",
  };

  const W = 480;
  const H = 196;
  const GROUND_Y = 148;
  const MIN_X = 34;
  const MAX_X = W - 34;
  const PIX = 2; // Logical sprite pixel scale

  const params = new URLSearchParams(window.location.search);
  const PREVIEW_MODE = params.get("preview") === "1";
  if (PREVIEW_MODE) {
    document.body.classList.add("preview-mode");
  }

  const canvas = document.getElementById("garden");
  const ctx = canvas.getContext("2d");
  ctx.imageSmoothingEnabled = false;

  const statusText = document.getElementById("status-text");
  const btnYarn = document.getElementById("btn-yarn");
  const btnWake = document.getElementById("btn-wake");
  const btnMotion = document.getElementById("btn-motion");

  function setStatus(msg) {
    if (statusText) statusText.textContent = msg;
  }

  // Respect prefers-reduced-motion cleanly
  const motionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
  let reducedMotion = motionQuery.matches && !PREVIEW_MODE;
  let userPaused = false;
  let isVisible = true;
  let lastTime = performance.now();
  let worldTime = 0;

  // --- Original handcrafted 14x10 pixel kitten sprites ---
  // Legend:
  //   '.' transparent
  //   'C' primary coat
  //   'M' marking / stripe / outline accent
  //   'W' cream / belly / muzzle / paw highlight
  //   'E' eyes
  //   'A' tiny accent (collar / nose / inner ear)
  const SPRITE_WALK_A = [
    "..C..C........",
    ".CACCA........",
    ".CMCCM..CC....",
    ".CECEW...CC...",
    ".CWAAW..CCC...",
    "..CCCCCCCCC...",
    "..CMCCCMCCC...",
    "..CCCCCCCCC...",
    "..W.W...W.W...",
    "..W.....W.....",
  ];
  const SPRITE_WALK_B = [
    "..C..C........",
    ".CACCA........",
    ".CMCCM...CC...",
    ".CECEW..CC....",
    ".CWAAW..CCC...",
    "..CCCCCCCCC...",
    "..CMCCCMCCC...",
    "..CCCCCCCCC...",
    "...W.W.W.W....",
    ".....W...W....",
  ];
  const SPRITE_SIT = [
    "..C..C........",
    ".CACCA........",
    ".CMCCM........",
    ".CECEW........",
    ".CWAAW..CC....",
    "..CCCCC.CC....",
    "..CMCCC.C.....",
    "..CCCCCCC.....",
    "..CCCCCC......",
    "..W..W........",
  ];
  const SPRITE_SLEEP = [
    "..............",
    "..............",
    "..............",
    "..C..C........",
    ".CACCC..CC....",
    ".CMCCCCCCCM...",
    ".CWCWCCCCCC...",
    ".CCCCCCCCCC...",
    "..WWWWWWWW....",
    "..............",
  ];
  const SPRITE_GROOM = [
    "..C..C........",
    ".CACCA........",
    ".CMCCM........",
    ".CECEW........",
    ".CWAAW..C.....",
    "..CCCCCCC.....",
    "..CMCCCC......",
    "..CCCCCCC.....",
    "..WW.W.W......",
    "..............",
  ];

  // --- Environmental decorations (fixed positions, gentle sway) ---
  const GRASS_BLADES = [];
  for (let x = 14; x < W - 12; x += 9) {
    const h = 4 + ((x * 7) % 6);
    const phase = x * 0.13;
    const tone = (x % 27 === 0) ? PALETTE.paper : PALETTE.sage;
    GRASS_BLADES.push({ x, h, phase, tone });
  }

  const FLOWERS = [
    { x: 64, y: GROUND_Y, stem: 11, color: PALETTE.paper, center: PALETTE.gold, phase: 0.4 },
    { x: 148, y: GROUND_Y, stem: 9, color: PALETTE.paper, center: PALETTE.persimmon, phase: 1.9 },
    { x: 244, y: GROUND_Y, stem: 13, color: PALETTE.paper, center: PALETTE.gold, phase: 3.1 },
    { x: 322, y: GROUND_Y, stem: 10, color: PALETTE.paper, center: PALETTE.persimmon, phase: 4.2 },
    { x: 416, y: GROUND_Y, stem: 12, color: PALETTE.paper, center: PALETTE.gold, phase: 5.0 },
  ];

  const MUSHROOMS = [
    { x: 104, size: 1 },
    { x: 288, size: 1.2 },
    { x: 382, size: 0.9 },
  ];

  const PEBBLES = [
    { x: 46, y: GROUND_Y + 9, w: 6, h: 3 },
    { x: 132, y: GROUND_Y + 18, w: 9, h: 3 },
    { x: 214, y: GROUND_Y + 11, w: 5, h: 2 },
    { x: 306, y: GROUND_Y + 21, w: 8, h: 3 },
    { x: 358, y: GROUND_Y + 10, w: 6, h: 2 },
    { x: 438, y: GROUND_Y + 16, w: 7, h: 3 },
  ];

  const FIREFLIES = [
    { x: 92, y: 82, vx: 6, phase: 0.2, color: PALETTE.gold },
    { x: 212, y: 66, vx: -5, phase: 2.1, color: PALETTE.sage },
    { x: 344, y: 74, vx: 4, phase: 4.0, color: PALETTE.paper },
    { x: 418, y: 92, vx: -6, phase: 1.3, color: PALETTE.gold },
  ];

  // --- Three original kittens with distinct palettes & personalities ---
  const kittens = [
    {
      id: "marmalade",
      name: "Marmalade",
      trait: "curious",
      x: 112,
      y: GROUND_Y,
      facing: 1,
      speed: 38,
      state: "walk_right",
      stateTimer: 2.6,
      targetX: 196,
      animPhase: 0,
      hopY: 0,
      hopVy: 0,
      bubble: null,
      bubbleTimer: 0,
      hovering: false,
      playPartner: null,
      colors: {
        C: PALETTE.persimmon,
        M: PALETTE.slate,
        W: PALETTE.paper,
        E: PALETTE.obsidian,
        A: PALETTE.obsidian,
      },
      phrases: ["mrrp!", "yarn?", "hi!", "purr"],
    },
    {
      id: "mochi",
      name: "Mochi",
      trait: "friendly",
      x: 248,
      y: GROUND_Y,
      facing: -1,
      speed: 28,
      state: "sit",
      stateTimer: 3.4,
      targetX: null,
      animPhase: 1.4,
      hopY: 0,
      hopVy: 0,
      bubble: null,
      bubbleTimer: 0,
      hovering: false,
      playPartner: null,
      colors: {
        C: PALETTE.paper,
        M: PALETTE.stone,
        W: PALETTE.paper,
        E: PALETTE.obsidian,
        A: PALETTE.persimmon,
      },
      phrases: ["hi!", "purr", "pet?", "mew"],
    },
    {
      id: "mocha",
      name: "Mocha",
      trait: "sleepy",
      x: 368,
      y: GROUND_Y,
      facing: -1,
      speed: 22,
      state: "sleep",
      stateTimer: 6.5,
      targetX: null,
      animPhase: 2.8,
      hopY: 0,
      hopVy: 0,
      bubble: null,
      bubbleTimer: 0,
      hovering: false,
      playPartner: null,
      colors: {
        C: PALETTE.walnut,
        M: PALETTE.slate,
        W: PALETTE.paper,
        E: PALETTE.gold,
        A: PALETTE.stone,
      },
      phrases: ["zzz", "yawn...", "mornin", "purr"],
    },
  ];

  // Bouncy yarn ball object
  const yarn = {
    active: false,
    x: 0,
    y: 0,
    vx: 0,
    vy: 0,
    angle: 0,
    restTimer: 0,
  };

  let cursor = { x: -100, y: -100, inside: false };

  function speak(k, text, secs = 1.9) {
    k.bubble = text;
    k.bubbleTimer = secs;
  }

  function hop(k, strength = -92) {
    if (k.hopY === 0) k.hopVy = strength;
  }

  function pickNextState(k) {
    const r = Math.random();
    if (k.trait === "sleepy") {
      if (r < 0.42) {
        k.state = "sleep";
        k.stateTimer = 4.5 + Math.random() * 4.5;
      } else if (r < 0.65) {
        k.state = "sit";
        k.stateTimer = 2.6 + Math.random() * 2.5;
      } else if (r < 0.80) {
        k.state = "groom";
        k.stateTimer = 2.2 + Math.random() * 2.0;
      } else {
        k.state = k.x > W * 0.5 ? "walk_left" : "walk_right";
        k.facing = k.state === "walk_right" ? 1 : -1;
        k.stateTimer = 2.0 + Math.random() * 2.2;
      }
      return;
    }

    if (k.trait === "friendly") {
      if (r < 0.25) {
        k.state = "sit";
        k.stateTimer = 2.2 + Math.random() * 2.5;
      } else if (r < 0.46) {
        k.state = "groom";
        k.stateTimer = 2.2 + Math.random() * 1.8;
      } else if (r < 0.60) {
        k.state = "look_around";
        k.stateTimer = 2.0 + Math.random() * 1.5;
      } else if (r < 0.72) {
        k.state = "sleep";
        k.stateTimer = 3.5 + Math.random() * 3.0;
      } else {
        k.state = k.x > W * 0.55 ? "walk_left" : (k.x < W * 0.45 ? "walk_right" : (Math.random() < 0.5 ? "walk_left" : "walk_right"));
        k.facing = k.state === "walk_right" ? 1 : -1;
        k.stateTimer = 2.2 + Math.random() * 2.4;
      }
      return;
    }

    // Curious / playful (Marmalade)
    if (r < 0.52) {
      k.state = k.x > W * 0.68 ? "walk_left" : (k.x < W * 0.32 ? "walk_right" : (Math.random() < 0.5 ? "walk_left" : "walk_right"));
      k.facing = k.state === "walk_right" ? 1 : -1;
      k.stateTimer = 2.2 + Math.random() * 2.8;
    } else if (r < 0.70) {
      k.state = "look_around";
      k.stateTimer = 1.8 + Math.random() * 1.4;
    } else if (r < 0.85) {
      k.state = "sit";
      k.stateTimer = 2.0 + Math.random() * 2.0;
    } else {
      k.state = "idle";
      k.stateTimer = 1.4 + Math.random() * 1.2;
    }
  }

  function throwYarn(targetX) {
    yarn.active = true;
    yarn.x = targetX !== undefined ? Math.max(46, Math.min(W - 46, targetX)) : 60 + Math.random() * (W - 120);
    yarn.y = 48;
    yarn.vx = (yarn.x > W * 0.5 ? -1 : 1) * (62 + Math.random() * 28);
    yarn.vy = -30;
    yarn.restTimer = 0;

    // Nearest playful/awake kitten immediately chases
    const chaser = kittens
      .filter((k) => k.state !== "sleep")
      .sort((a, b) => {
        const biasA = a.trait === "curious" ? -70 : 0;
        const biasB = b.trait === "curious" ? -70 : 0;
        return Math.abs(a.x - yarn.x) + biasA - (Math.abs(b.x - yarn.x) + biasB);
      })[0] || kittens[0];

    chaser.state = "chase_yarn";
    chaser.stateTimer = 6.0;
    chaser.targetX = yarn.x;
    hop(chaser, -75);
    speak(chaser, "!", 0.9);
    setStatus(`${chaser.name} spotted the yarn ball!`);
  }

  function wakeAll() {
    let woke = 0;
    for (const k of kittens) {
      if (k.state === "sleep") {
        k.state = "idle";
        k.stateTimer = 2.0;
        hop(k, -70);
        speak(k, "yawn...", 1.6);
        woke += 1;
      }
    }
    setStatus(woke ? "Everyone is awake and stretching." : "All kittens are already awake.");
  }

  function avoidOverlap(k, dt) {
    for (const other of kittens) {
      if (other === k) continue;
      const dx = k.x - other.x;
      const minSep = 36;
      if (Math.abs(dx) < minSep) {
        const push = dx === 0 ? (k.id < other.id ? -1 : 1) : Math.sign(dx);
        k.x += push * 28 * dt;
        // Occasional gentle play_together moment
        if (
          k.state !== "sleep" &&
          other.state !== "sleep" &&
          k.state !== "play_together" &&
          other.state !== "play_together" &&
          Math.random() < 0.008
        ) {
          k.state = "play_together";
          other.state = "play_together";
          k.stateTimer = 1.6;
          other.stateTimer = 1.6;
          k.facing = other.x > k.x ? 1 : -1;
          other.facing = -k.facing;
          hop(k, -64);
          speak(k, "<3", 1.3);
          speak(other, "mew", 1.3);
        }
      }
    }
  }

  function update(dt) {
    worldTime += dt;

    // Yarn physics
    if (yarn.active) {
      yarn.vy += 260 * dt;
      yarn.x += yarn.vx * dt;
      yarn.y += yarn.vy * dt;
      yarn.angle += yarn.vx * 0.08 * dt;

      if (yarn.y >= GROUND_Y - 5) {
        yarn.y = GROUND_Y - 5;
        if (Math.abs(yarn.vy) > 28) {
          yarn.vy = -yarn.vy * 0.56;
        } else {
          yarn.vy = 0;
        }
        yarn.vx *= Math.pow(0.28, dt);
      }
      if (yarn.x < 22) {
        yarn.x = 22;
        yarn.vx = Math.abs(yarn.vx) * 0.72;
      } else if (yarn.x > W - 22) {
        yarn.x = W - 22;
        yarn.vx = -Math.abs(yarn.vx) * 0.72;
      }
      if (Math.abs(yarn.vx) < 3 && yarn.y >= GROUND_Y - 5.5) {
        yarn.restTimer += dt;
        if (yarn.restTimer > 9) {
          yarn.active = false;
        }
      }
    }

    // Update each kitten independently
    for (const k of kittens) {
      k.animPhase += dt;
      if (k.bubbleTimer > 0) {
        k.bubbleTimer -= dt;
        if (k.bubbleTimer <= 0) k.bubble = null;
      }

      // Hop gravity
      if (k.hopY < 0 || k.hopVy !== 0) {
        k.hopVy += 380 * dt;
        k.hopY += k.hopVy * dt;
        if (k.hopY >= 0) {
          k.hopY = 0;
          k.hopVy = 0;
        }
      }

      // Hover detection
      const nearCursor =
        cursor.inside &&
        Math.abs(cursor.x - k.x) < 18 &&
        cursor.y >= k.y - 26 &&
        cursor.y <= k.y + 8;
      if (nearCursor && !k.hovering) {
        k.hovering = true;
        if (k.state !== "sleep") {
          k.facing = cursor.x >= k.x ? 1 : -1;
          speak(k, "?", 0.8);
        }
      } else if (!nearCursor) {
        k.hovering = false;
      }

      k.stateTimer -= dt;

      if (k.state === "chase_yarn" && yarn.active) {
        const dx = yarn.x - k.x;
        if (Math.abs(dx) > 14) {
          k.facing = dx >= 0 ? 1 : -1;
          k.x += k.facing * k.speed * 1.48 * dt;
        } else {
          // Bat the yarn ball playfully!
          yarn.vx = k.facing * (76 + Math.random() * 25);
          yarn.vy = -85;
          yarn.restTimer = 0;
          hop(k, -70);
          speak(k, "boop!", 1.0);
          if (k.stateTimer <= 1.2) {
            pickNextState(k);
          }
        }
      } else if (k.targetX !== null && (k.state === "walk_left" || k.state === "walk_right")) {
        const dx = k.targetX - k.x;
        if (Math.abs(dx) > 6) {
          k.facing = dx >= 0 ? 1 : -1;
          k.x += k.facing * k.speed * dt;
        } else {
          k.targetX = null;
          k.state = "sit";
          k.stateTimer = 2.0;
          speak(k, "purr", 1.1);
        }
      } else if (k.state === "walk_left") {
        k.facing = -1;
        k.x -= k.speed * dt;
        if (k.x <= MIN_X) {
          k.x = MIN_X;
          k.state = "walk_right";
          k.facing = 1;
        }
      } else if (k.state === "walk_right") {
        k.facing = 1;
        k.x += k.speed * dt;
        if (k.x >= MAX_X) {
          k.x = MAX_X;
          k.state = "walk_left";
          k.facing = -1;
        }
      } else if (k.state === "look_around") {
        if (Math.floor(k.animPhase * 1.5) % 2 === 0) k.facing = 1;
        else k.facing = -1;
      }

      if (k.stateTimer <= 0 && k.targetX === null) {
        pickNextState(k);
      }

      avoidOverlap(k, dt);
      k.x = Math.max(MIN_X, Math.min(MAX_X, k.x));
    }
  }

  function drawSkyAndGround() {
    // Deep Warm Obsidian background
    ctx.fillStyle = PALETTE.obsidian;
    ctx.fillRect(0, 0, W, H);

    // Subtle distant pixel stars / quiet evening sky ticks
    const stars = [
      [38, 22], [96, 36], [156, 18], [218, 30], [284, 16], [352, 28], [412, 20], [454, 42],
    ];
    for (let i = 0; i < stars.length; i++) {
      const [sx, sy] = stars[i];
      const twinkle = Math.sin(worldTime * 1.4 + i * 1.7) > 0.3;
      ctx.fillStyle = twinkle ? PALETTE.paper : PALETTE.slate;
      ctx.fillRect(sx, sy, twinkle ? 2 : 1, twinkle ? 2 : 1);
    }

    // Soft floating fireflies / drifting pollen specks
    for (const f of FIREFLIES) {
      const fx = ((f.x + worldTime * f.vx) % W + W) % W;
      const fy = f.y + Math.sin(worldTime * 1.6 + f.phase) * 5;
      ctx.fillStyle = f.color;
      ctx.fillRect(Math.round(fx), Math.round(fy), 2, 2);
    }

    // Quiet low crescent moon accent (top-right, restrained Warm Paper)
    ctx.fillStyle = PALETTE.paper;
    ctx.fillRect(426, 20, 10, 10);
    ctx.fillRect(424, 22, 14, 6);
    ctx.fillStyle = PALETTE.obsidian;
    ctx.fillRect(430, 20, 8, 8);
    ctx.fillRect(432, 22, 6, 4);

    // Raised Charcoal Walnut garden soil platform
    ctx.fillStyle = PALETTE.walnut;
    ctx.fillRect(0, GROUND_Y, W, H - GROUND_Y);

    // Matcha Sage turf cap
    ctx.fillStyle = PALETTE.sage;
    ctx.fillRect(0, GROUND_Y, W, 4);
    ctx.fillStyle = PALETTE.slate;
    ctx.fillRect(0, GROUND_Y + 4, W, 2);

    // Subtle pebbles in soil
    ctx.fillStyle = PALETTE.slate;
    for (const p of PEBBLES) {
      ctx.fillRect(p.x, p.y, p.w, p.h);
    }

    // Swaying grass blades
    for (const g of GRASS_BLADES) {
      const sway = Math.round(Math.sin(worldTime * 1.8 + g.phase) * 1.2);
      ctx.fillStyle = g.tone;
      ctx.fillRect(g.x, GROUND_Y - g.h, 2, g.h);
      ctx.fillRect(g.x + sway, GROUND_Y - g.h - 2, 2, 2);
    }

    // Tiny Risograph mushrooms (Persimmon caps, Warm Paper stems)
    for (const m of MUSHROOMS) {
      const mx = m.x;
      ctx.fillStyle = PALETTE.paper;
      ctx.fillRect(mx, GROUND_Y - 5, 3, 5);
      ctx.fillStyle = PALETTE.persimmon;
      ctx.fillRect(mx - 3, GROUND_Y - 9, 9, 4);
      ctx.fillRect(mx - 2, GROUND_Y - 10, 7, 1);
      ctx.fillStyle = PALETTE.paper;
      ctx.fillRect(mx - 1, GROUND_Y - 8, 2, 2);
    }

    // Gently bobbing flowers
    for (const fl of FLOWERS) {
      const sway = Math.round(Math.sin(worldTime * 1.3 + fl.phase) * 1.0);
      ctx.fillStyle = PALETTE.sage;
      ctx.fillRect(fl.x, fl.y - fl.stem, 2, fl.stem);
      const fx = fl.x + sway;
      const fy = fl.y - fl.stem;
      ctx.fillStyle = fl.color;
      ctx.fillRect(fx - 2, fy - 2, 2, 2);
      ctx.fillRect(fx + 2, fy - 2, 2, 2);
      ctx.fillRect(fx, fy - 4, 2, 2);
      ctx.fillRect(fx, fy, 2, 2);
      ctx.fillStyle = fl.center;
      ctx.fillRect(fx, fy - 2, 2, 2);
    }

    // Subtle hairline horizon crop ticks
    ctx.fillStyle = PALETTE.persimmon;
    ctx.fillRect(8, 8, 8, 1);
    ctx.fillRect(8, 8, 1, 8);
    ctx.fillRect(W - 16, H - 9, 8, 1);
    ctx.fillRect(W - 9, H - 16, 1, 8);
  }

  function drawYarn() {
    if (!yarn.active) return;
    const x = Math.round(yarn.x);
    const y = Math.round(yarn.y);
    ctx.fillStyle = PALETTE.obsidian;
    ctx.fillRect(x - 5, y - 5, 10, 10);
    ctx.fillStyle = PALETTE.persimmon;
    ctx.fillRect(x - 4, y - 5, 8, 10);
    ctx.fillRect(x - 5, y - 4, 10, 8);
    // Twine lines
    ctx.fillStyle = PALETTE.paper;
    if (Math.floor(yarn.angle * 2) % 2 === 0) {
      ctx.fillRect(x - 2, y - 2, 4, 1);
      ctx.fillRect(x - 1, y + 1, 3, 1);
    } else {
      ctx.fillRect(x - 2, y, 4, 1);
      ctx.fillRect(x, y - 3, 1, 4);
    }
    // Loose trailing thread
    ctx.fillStyle = PALETTE.persimmon;
    ctx.fillRect(x - 8, y + 3, 3, 1);
    ctx.fillRect(x - 10, y + 2, 2, 1);
  }

  function drawBubble(x, y, text) {
    ctx.font = "bold 9px ui-monospace, monospace";
    const tw = Math.ceil(ctx.measureText(text).width);
    const bw = tw + 10;
    const bh = 14;
    const bx = Math.round(Math.max(6, Math.min(W - bw - 6, x - bw / 2)));
    const by = Math.round(y - 36);
    ctx.fillStyle = PALETTE.paper;
    ctx.fillRect(bx, by, bw, bh);
    ctx.strokeStyle = PALETTE.obsidian;
    ctx.lineWidth = 1;
    ctx.strokeRect(bx + 0.5, by + 0.5, bw - 1, bh - 1);
    ctx.fillStyle = PALETTE.obsidian;
    ctx.fillText(text, bx + 5, by + 10);
  }

  function drawKitten(k) {
    let sprite = SPRITE_SIT;
    if (k.state === "sleep") sprite = SPRITE_SLEEP;
    else if (k.state === "groom") sprite = SPRITE_GROOM;
    else if (k.state === "walk_left" || k.state === "walk_right" || k.state === "chase_yarn") {
      sprite = Math.floor(k.animPhase * 6) % 2 === 0 ? SPRITE_WALK_A : SPRITE_WALK_B;
    }

    const sw = sprite[0].length * PIX;
    const sh = sprite.length * PIX;
    const drawX = Math.round(k.x - sw / 2);
    const drawY = Math.round(k.y - sh + k.hopY);

    // Subtle ground contact shadow
    ctx.fillStyle = PALETTE.obsidian;
    ctx.fillRect(Math.round(k.x - 10), k.y + 1, 20, 2);

    ctx.save();
    if (k.facing === -1) {
      ctx.translate(Math.round(k.x * 2), 0);
      ctx.scale(-1, 1);
    }

    for (let r = 0; r < sprite.length; r++) {
      const row = sprite[r];
      for (let c = 0; c < row.length; c++) {
        const ch = row[c];
        if (ch === ".") continue;
        ctx.fillStyle = k.colors[ch] || PALETTE.paper;
        ctx.fillRect(drawX + c * PIX, drawY + r * PIX, PIX, PIX);
      }
    }
    ctx.restore();

    // Floating pixel Zzz when sleeping
    if (k.state === "sleep") {
      const drift = Math.sin(worldTime * 2 + k.animPhase) * 3;
      ctx.font = "bold 8px ui-monospace, monospace";
      ctx.fillStyle = PALETTE.stone;
      ctx.fillText("z", Math.round(k.x + 8), Math.round(drawY - 2 + drift));
      ctx.fillStyle = PALETTE.paper;
      ctx.fillText("Z", Math.round(k.x + 14), Math.round(drawY - 8 - drift));
    }

    if (k.bubble) {
      drawBubble(k.x, drawY + 12, k.bubble);
    }
  }

  function drawPreviewOverlay() {
    if (!PREVIEW_MODE) return;
    // Clean Risograph editorial title bar at top
    ctx.fillStyle = PALETTE.paper;
    ctx.font = "bold 10px ui-monospace, monospace";
    ctx.fillText("THE LITTLE GARDEN", 22, 24);
    ctx.fillStyle = PALETTE.stone;
    ctx.font = "9px ui-monospace, monospace";
    ctx.fillText("·  A QUIET PLACE TO PAUSE", 136, 24);

    // Subtle Persimmon CTA pill (bottom-right on dark soil strip)
    const label = "PLAY WITH THE KITTENS ↗";
    ctx.font = "bold 9px ui-monospace, monospace";
    const lw = Math.ceil(ctx.measureText(label).width);
    const pw = lw + 18;
    const ph = 18;
    const px = W - pw - 16;
    const py = H - ph - 12;
    ctx.fillStyle = PALETTE.persimmon;
    ctx.fillRect(px, py, pw, ph);
    ctx.fillStyle = PALETTE.obsidian;
    ctx.fillText(label, px + 9, py + 12);
  }

  function render() {
    drawSkyAndGround();
    drawYarn();
    // Draw kittens sorted back-to-front deterministically
    for (const k of kittens) {
      drawKitten(k);
    }
    drawPreviewOverlay();
  }

  function frame(now) {
    const dt = Math.min(0.05, Math.max(0.001, (now - lastTime) / 1000));
    lastTime = now;
    if (!userPaused && !reducedMotion && isVisible) {
      update(dt);
    }
    render();
    requestAnimationFrame(frame);
  }

  // --- Pointer / visitor interactions ---
  function getCanvasPos(ev) {
    const rect = canvas.getBoundingClientRect();
    return {
      x: ((ev.clientX - rect.left) / rect.width) * W,
      y: ((ev.clientY - rect.top) / rect.height) * H,
    };
  }

  canvas.addEventListener("pointermove", (ev) => {
    const pos = getCanvasPos(ev);
    cursor.x = pos.x;
    cursor.y = pos.y;
    cursor.inside = true;
  });

  canvas.addEventListener("pointerleave", () => {
    cursor.inside = false;
  });

  canvas.addEventListener("click", (ev) => {
    const pos = getCanvasPos(ev);
    // Check kitten hit first
    const hit = kittens.find(
      (k) => Math.abs(pos.x - k.x) <= 20 && pos.y >= k.y - 28 && pos.y <= k.y + 8
    );
    if (hit) {
      if (hit.state === "sleep") {
        hit.state = "idle";
        hit.stateTimer = 2.6;
        hop(hit, -76);
        speak(hit, "yawn...", 1.8);
        setStatus(`${hit.name} woke up and stretched.`);
      } else {
        hit.state = "react";
        hit.stateTimer = 1.6;
        hop(hit, -96);
        const phrase = hit.phrases[Math.floor(Math.random() * hit.phrases.length)];
        speak(hit, phrase, 1.8);
        setStatus(`You petted ${hit.name} (${hit.trait}).`);
      }
      render();
      return;
    }

    // Otherwise call the nearest awake kitten toward clicked spot
    const targetX = Math.max(MIN_X, Math.min(MAX_X, pos.x));
    const awake = kittens
      .filter((k) => k.state !== "sleep")
      .sort((a, b) => Math.abs(a.x - targetX) - Math.abs(b.x - targetX));
    const chosen = awake[0] || kittens[0];
    chosen.state = targetX >= chosen.x ? "walk_right" : "walk_left";
    chosen.facing = targetX >= chosen.x ? 1 : -1;
    chosen.targetX = targetX;
    chosen.stateTimer = 6.0;
    speak(chosen, "!", 0.8);
    setStatus(`${chosen.name} is wandering over.`);
    render();
  });

  if (btnYarn) btnYarn.addEventListener("click", () => throwYarn());
  if (btnWake) btnWake.addEventListener("click", wakeAll);
  if (btnMotion) {
    btnMotion.addEventListener("click", () => {
      userPaused = !userPaused;
      btnMotion.textContent = userPaused ? "Resume" : "Pause";
      btnMotion.setAttribute("aria-pressed", String(userPaused));
      setStatus(userPaused ? "Garden paused." : "Garden resumed.");
    });
  }

  window.addEventListener("keydown", (ev) => {
    if (ev.key === "y" || ev.key === "Y") throwYarn();
  });

  document.addEventListener("visibilitychange", () => {
    isVisible = !document.hidden;
    lastTime = performance.now();
  });

  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver((entries) => {
      isVisible = entries[0] ? entries[0].isIntersecting : true;
    });
    observer.observe(canvas);
  }

  motionQuery.addEventListener("change", (ev) => {
    reducedMotion = ev.matches && !PREVIEW_MODE;
  });

  // Preview mode poses the three kittens cleanly with a tiny yarn ball in view
  if (PREVIEW_MODE) {
    kittens[0].x = 118; kittens[0].state = "walk_right"; kittens[0].facing = 1; kittens[0].bubble = "mrrp!"; kittens[0].bubbleTimer = 99;
    kittens[1].x = 248; kittens[1].state = "sit"; kittens[1].facing = -1;
    kittens[2].x = 372; kittens[2].state = "sleep"; kittens[2].facing = -1;
    yarn.active = true; yarn.x = 178; yarn.y = GROUND_Y - 5; yarn.vx = 0; yarn.vy = 0;
  }

  render();
  if (!PREVIEW_MODE) {
    requestAnimationFrame(frame);
  }
})();
