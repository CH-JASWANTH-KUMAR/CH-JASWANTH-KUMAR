/* Autonomous Pet Behaviour Controller - adapted from Webmeji (Unlicense, public domain)
 * Reference: https://github.com/lars-rooij/webmeji (Creature state, shuffled action bag,
 * randomized durations, follow-up flow rules, boundary flips).
 * Secondary behavioural reference: VS Code Pets (MIT) social/play concepts.
 * Zero code or assets copied from GPL-3.0 web-mascot or vscode-pets artwork.
 */

export const SUPPORTED_ANIMATIONS = [
  "idle",
  "walk",
  "run",
  "meow",
  "sitting",
  "sleeping1",
  "licking_1",
  "stretching",
  "itch",
];

// Each behaviour maps strictly to an existing LuizMelo CC0 animation file.
export const BEHAVIOUR_DEFS = {
  wander:      { anim: "walk",       moving: true,  speedMult: 1.0,  min: 2.4, max: 5.2, cooldown: 0 },
  explore:     { anim: "walk",       moving: true,  speedMult: 1.08, min: 3.0, max: 6.0, cooldown: 4 },
  investigate: { anim: "walk",       moving: true,  speedMult: 0.95, min: 2.6, max: 5.0, cooldown: 8 },
  run:         { anim: "run",        moving: true,  speedMult: 1.72, min: 1.1, max: 2.2, cooldown: 10 },
  observe:     { anim: "idle",       moving: false, speedMult: 0,    min: 1.8, max: 3.6, cooldown: 2 },
  sit:         { anim: "sitting",    moving: false, speedMult: 0,    min: 2.6, max: 5.8, cooldown: 3 },
  sleep:       { anim: "sleeping1",  moving: false, speedMult: 0,    min: 4.5, max: 9.0, cooldown: 14 },
  groom:       { anim: "licking_1",  moving: false, speedMult: 0,    min: 2.2, max: 4.0, cooldown: 6 },
  stretch:     { anim: "stretching", moving: false, speedMult: 0,    min: 1.3, max: 2.0, cooldown: 7 },
  scratch:     { anim: "itch",       moving: false, speedMult: 0,    min: 1.4, max: 2.4, cooldown: 8 },
  social:      { anim: "meow",       moving: false, speedMult: 0,    min: 1.1, max: 1.8, cooldown: 12 },
};

// Personality profiles shape the weighted shuffled action bag (Webmeji ORIGINAL_ACTIONS pattern).
export const PERSONALITIES = {
  curious: {
    label: "curious",
    bag: [
      "wander", "wander", "wander", "explore", "explore", "investigate",
      "run", "run", "observe", "observe", "sit", "scratch", "stretch",
    ],
    sleepMult: 0.65,
    pauseMult: 0.85,
    socialChance: 0.28,
    minTravelDist: 56,
  },
  relaxed: {
    label: "relaxed",
    bag: [
      "wander", "wander", "explore", "observe", "observe",
      "sit", "sit", "sit", "sleep", "sleep", "groom", "groom", "stretch",
    ],
    sleepMult: 1.25,
    pauseMult: 1.25,
    socialChance: 0.22,
    minTravelDist: 42,
  },
  playful: {
    label: "playful",
    bag: [
      "wander", "wander", "explore", "investigate", "investigate",
      "run", "run", "observe", "sit", "groom", "scratch", "stretch",
    ],
    sleepMult: 0.75,
    pauseMult: 0.9,
    socialChance: 0.42,
    minTravelDist: 52,
  },
};

// Interesting landmarks across the 384px forest stage for `investigate` behaviour
const FOREST_LANDMARKS = [66, 128, 192, 268, 326];

function randRange(min, max) {
  return min + Math.random() * (max - min);
}

// Fisher-Yates shuffle (Webmeji Creature.shuffle)
function shuffle(list) {
  const arr = list.slice();
  for (let i = arr.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [arr[i], arr[j]] = [arr[j], arr[i]];
  }
  return arr;
}

export class PetBrain {
  constructor(spec, bounds) {
    this.id = spec.id;
    this.trait = spec.trait;
    this.profile = PERSONALITIES[spec.trait] || PERSONALITIES.curious;
    this.bounds = bounds; // { minX, maxX, midX }
    this.shelterX = spec.shelterX;

    this.bag = shuffle(this.profile.bag);
    this.bagIndex = 0;

    this.behaviour = "observe";
    this.anim = "idle";
    this.timer = randRange(0.4, 1.4); // Desynchronized start timers
    this.elapsed = 0;
    this.targetX = null;

    // Follow-up state rules (Webmeji forceWalkAfter / forceThinkAfter)
    this.forceWalkAfter = false;
    this.forceObserveAfter = false;
    this.overrideActive = false;

    // Per-behaviour cooldowns in seconds
    this.cooldowns = {};
    this.lastBehaviour = null;
    this.history = [];
  }

  tickCooldowns(dt) {
    for (const key of Object.keys(this.cooldowns)) {
      if (this.cooldowns[key] > 0) {
        this.cooldowns[key] = Math.max(0, this.cooldowns[key] - dt);
      }
    }
  }

  _record(name) {
    this.lastBehaviour = this.behaviour;
    this.behaviour = name;
    this.history.push(name);
    if (this.history.length > 16) this.history.shift();
  }

  _pickDestination(mode, currentX) {
    const { minX, maxX, midX } = this.bounds;
    const minDist = this.profile.minTravelDist;

    if (mode === "explore") {
      // Head into the opposite half of the forest
      const goRight = currentX < midX;
      const lo = goRight ? Math.max(minX, midX) : minX;
      const hi = goRight ? maxX : Math.min(maxX, midX);
      return Math.round(randRange(lo, hi));
    }

    if (mode === "investigate") {
      const far = FOREST_LANDMARKS.filter((lx) => Math.abs(lx - currentX) >= 36);
      const pool = far.length ? far : FOREST_LANDMARKS;
      const chosen = pool[Math.floor(Math.random() * pool.length)];
      return Math.max(minX, Math.min(maxX, chosen + Math.round(randRange(-12, 12))));
    }

    // Standard wander: try up to 6 times to pick a point meaningfully away from currentX
    for (let i = 0; i < 6; i++) {
      const candidate = Math.round(randRange(minX, maxX));
      if (Math.abs(candidate - currentX) >= minDist) return candidate;
    }
    return currentX < midX ? maxX - 16 : minX + 16;
  }

  _drawFromBag(weather) {
    const attempts = this.bag.length;
    for (let i = 0; i < attempts; i++) {
      if (this.bagIndex >= this.bag.length) {
        this.bag = shuffle(this.profile.bag);
        this.bagIndex = 0;
      }
      const candidate = this.bag[this.bagIndex++];
      if (candidate === this.lastBehaviour && candidate !== "wander") continue;
      if ((this.cooldowns[candidate] || 0) > 0) continue;
      if (weather === "rain" && candidate === "sleep" && Math.random() < 0.7) continue;
      return candidate;
    }
    return "wander";
  }

  startBehaviour(name, currentX, options = {}) {
    const def = BEHAVIOUR_DEFS[name] || BEHAVIOUR_DEFS.observe;
    this._record(name);
    this.anim = def.anim;
    this.elapsed = 0;
    this.overrideActive = Boolean(options.override);

    const durScale = name === "sleep"
      ? this.profile.sleepMult
      : (!def.moving ? this.profile.pauseMult : 1);

    const minD = options.minDuration ?? def.min * durScale;
    const maxD = options.maxDuration ?? def.max * durScale;
    this.timer = randRange(minD, maxD);

    if (options.targetX !== undefined) {
      this.targetX = Math.max(this.bounds.minX, Math.min(this.bounds.maxX, options.targetX));
    } else if (def.moving) {
      this.targetX = this._pickDestination(name, currentX);
    } else {
      this.targetX = null;
    }

    if (def.cooldown > 0) {
      this.cooldowns[name] = def.cooldown + randRange(0, 4);
    }

    // Webmeji-inspired flow control transitions
    if (name === "sleep") {
      this.forceWalkAfter = false;
      this.forceObserveAfter = false;
    } else if (name === "sit" || name === "groom") {
      this.forceWalkAfter = Math.random() < 0.65;
    } else if (name === "run") {
      this.forceObserveAfter = Math.random() < 0.55;
    }

    return def;
  }

  chooseNext(currentX, context) {
    const { weather, yarn, otherCats } = context;

    // 1. Follow-up rules (Webmeji forceWalkAfter / forceObserveAfter)
    if (this.behaviour === "sleep") {
      // Always stretch when waking up from a nap
      return this.startBehaviour("stretch", currentX);
    }
    if (this.behaviour === "stretch") {
      this.forceWalkAfter = true;
    }
    if (this.forceWalkAfter) {
      this.forceWalkAfter = false;
      return this.startBehaviour("wander", currentX);
    }
    if (this.forceObserveAfter) {
      this.forceObserveAfter = false;
      return this.startBehaviour("observe", currentX);
    }

    // 2. Context-aware weather bias (still probabilistic, never rigid)
    if (weather === "rain" && Math.random() < 0.28 && Math.abs(currentX - this.shelterX) > 22) {
      return this.startBehaviour("investigate", currentX, { targetX: this.shelterX });
    }
    if (weather === "night" && Math.random() < 0.25 && (this.cooldowns.sleep || 0) <= 0) {
      return this.startBehaviour("sleep", currentX);
    }

    // 3. Investigate resting yarn ball occasionally
    if (yarn && yarn.active && this.trait !== "relaxed" && (this.cooldowns.investigate || 0) <= 0 && Math.random() < 0.45) {
      return this.startBehaviour("investigate", currentX, { targetX: yarn.x });
    }

    // 4. Optional playful greeting if another cat is nearby
    if (
      otherCats &&
      (this.cooldowns.social || 0) <= 0 &&
      Math.random() < this.profile.socialChance
    ) {
      const neighbor = otherCats.find(
        (o) => Math.abs(o.x - currentX) < 76 && o.behaviour !== "sleep"
      );
      if (neighbor) {
        return this.startBehaviour("social", currentX);
      }
    }

    // 5. Shuffled weighted action bag (independent per cat)
    const next = this._drawFromBag(weather);
    return this.startBehaviour(next, currentX);
  }

  // Triggered when user clicks ground, throws yarn, pets, wakes, or drags
  interrupt(behaviour, currentX, options = {}) {
    this.forceWalkAfter = false;
    this.forceObserveAfter = false;
    return this.startBehaviour(behaviour, currentX, { ...options, override: true });
  }

  isMoving() {
    const def = BEHAVIOUR_DEFS[this.behaviour];
    return Boolean(def && def.moving) || this.targetX !== null;
  }

  isSleeping() {
    return this.behaviour === "sleep";
  }

  getSpeedMultiplier() {
    const def = BEHAVIOUR_DEFS[this.behaviour];
    return def ? def.speedMult : 0;
  }
}
