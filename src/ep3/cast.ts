import type { ToonSpec } from "../engine/draw";
import { MAIN, SKIN, adapt } from "../engine/mainChar";
export const C: Record<string, ToonSpec> = {
  peserta: MAIN,
  peneliti: adapt({ hat: "none", coat: "#b3b8bf", vest: "#e9e9ee", hair: "#24242a", hairTop: true, glasses: true, height: 1.0, variant: 4 }, SKIN.c),
  aktor: adapt({ hat: "none", coat: "#7a3a2c", vest: "#d9c26a", hair: "#5a3a26", hairTop: true, moustache: true, height: 0.92, variant: 2 }, SKIN.b),
  psikolog: adapt({ hat: "none", coat: "#4a4a5a", vest: "#c9c4b8", hair: "#3a2a1e", hairTop: true, glasses: true, beard: true, height: 0.98, variant: 1 }, SKIN.e),
  orang1: adapt({ hat: "flatcap", hatColor: "#5a4a3a", coat: "#7a3a2c", vest: "#2f3b5c", hair: "#3a2a1e", moustache: true, variant: 5 }, SKIN.d),
  orang2: adapt({ hat: "none", coat: "#3d6b4f", vest: "#c88a3a", hair: "#2a1e16", hairTop: true, beard: true, wide: 1.1, variant: 3 }, SKIN.a),
  orang3: adapt({ hat: "none", coat: "#8a5a7a", vest: "#e9e4d8", scarf: "#3a6a8a", hair: "#a06a3a", hairTop: true, height: 0.9, variant: 2 }, SKIN.e),
};
