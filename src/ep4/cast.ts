import type { ToonSpec } from "../engine/draw";
import { MAIN, SKIN, adapt } from "../engine/mainChar";
export const C: Record<string, ToonSpec> = {
  kamu: MAIN,
  a: adapt({ hat: "flatcap", hatColor: "#5a4a3a", coat: "#7a3a2c", vest: "#2f3b5c", hair: "#3a2a1e", moustache: true, variant: 1 }, SKIN.d),
  b: adapt({ hat: "none", coat: "#3d6b4f", vest: "#c88a3a", hair: "#2a1e16", hairTop: true, beard: true, wide: 1.1, variant: 3 }, SKIN.b),
  c: adapt({ hat: "none", coat: "#8a5a7a", vest: "#e9e4d8", scarf: "#3a6a8a", hair: "#a06a3a", hairTop: true, height: 0.9, variant: 2 }, SKIN.e),
  d: adapt({ hat: "none", coat: "#3a6aa8", vest: "#e9e4d8", hair: "#1a1410", hairTop: true, glasses: true, variant: 4 }, SKIN.c),
  e: adapt({ hat: "flatcap", hatColor: "#2f6a4a", coat: "#c8a03a", vest: "#4a4a58", hair: "#c9c4b8", moustache: true, height: 0.95, variant: 5 }, SKIN.a),
};
export const FOLK = [C.a, C.b, C.c, C.d, C.e];
