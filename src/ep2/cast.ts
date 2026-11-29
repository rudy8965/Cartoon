import type { ToonSpec } from "../engine/draw";
import { MAIN, SKIN, adapt } from "../engine/mainChar";
export const C: Record<string, ToonSpec> = {
  jaka: MAIN,
  ayah: adapt({ hat: "flatcap", hatColor: "#3a3030", coat: "#4a4a58", vest: "#8a7a5a", hair: "#c9c4b8", moustache: true, height: 1.0, variant: 1 }, SKIN.b),
  ayahHantu: adapt({ hat: "flatcap", hatColor: "#3a3030", coat: "#4a4a58", vest: "#8a7a5a", hair: "#c9c4b8", moustache: true, height: 1.0, ghost: true, variant: 1 }, SKIN.b),
  jakaHantu: { ...MAIN, ghost: true },
  warga1: adapt({ hat: "flatcap", hatColor: "#5a4a3a", coat: "#7a3a2c", vest: "#2f3b5c", hair: "#3a2a1e", moustache: true, variant: 2 }, SKIN.c),
  warga2: adapt({ hat: "none", coat: "#3d6b4f", vest: "#c88a3a", hair: "#2a1e16", beard: true, wide: 1.1, variant: 3 }, SKIN.d),
};
