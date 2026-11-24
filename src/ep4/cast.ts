import type { ToonSpec } from "../engine/draw";
export const C: Record<string, ToonSpec> = {
  kamu: { hat: "none", coat: "#e8a23a", vest: "#3a6aa8", scarf: "#d8483a", hair: "#2a1e16", height: 1.0 },
  a: { hat: "flatcap", hatColor: "#5a4a3a", coat: "#7a3a2c", vest: "#2f3b5c", hair: "#3a2a1e", moustache: true },
  b: { hat: "none", coat: "#3d6b4f", vest: "#c88a3a", hair: "#2a1e16", beard: true, wide: 1.1 },
  c: { hat: "none", coat: "#8a5a7a", vest: "#e9e4d8", scarf: "#3a6a8a", hair: "#a06a3a", height: 0.9 },
  d: { hat: "none", coat: "#3a6aa8", vest: "#e9e4d8", hair: "#1a1410", glasses: true },
  e: { hat: "flatcap", hatColor: "#2f6a4a", coat: "#c8a03a", vest: "#4a4a58", hair: "#c9c4b8", moustache: true, height: 0.95 },
};
export const FOLK = [C.a, C.b, C.c, C.d, C.e];
