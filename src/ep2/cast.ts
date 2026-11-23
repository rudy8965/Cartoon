import type { ToonSpec } from "../engine/draw";
export const C: Record<string, ToonSpec> = {
  jaka: { hat: "none", coat: "#6f7f9a", vest: "#2f3b5c", scarf: "#c9a64a", hair: "#1a1410", height: 0.88 },
  ayah: { hat: "flatcap", hatColor: "#3a3030", coat: "#4a4a58", vest: "#8a7a5a", hair: "#c9c4b8", moustache: true, height: 1.0 },
  ayahHantu: { hat: "flatcap", hatColor: "#3a3030", coat: "#4a4a58", vest: "#8a7a5a", hair: "#c9c4b8", moustache: true, height: 1.0, ghost: true },
  jakaHantu: { hat: "none", coat: "#6f7f9a", vest: "#2f3b5c", scarf: "#c9a64a", hair: "#1a1410", height: 0.88, ghost: true },
  warga1: { hat: "flatcap", hatColor: "#5a4a3a", coat: "#7a3a2c", vest: "#2f3b5c", hair: "#3a2a1e", moustache: true },
  warga2: { hat: "none", coat: "#3d6b4f", vest: "#c88a3a", hair: "#2a1e16", beard: true, wide: 1.1 },
};
