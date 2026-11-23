import type { ToonSpec } from "../engine/draw";
export const C: Record<string, ToonSpec> = {
  peserta: { hat: "none", coat: "#6a7a8a", vest: "#e9e4d8", scarf: "#8a2a2a", hair: "#3a2a1e", height: 0.95 },
  peneliti: { hat: "none", coat: "#b3b8bf", vest: "#e9e9ee", hair: "#24242a", glasses: true, height: 1.0 },
  aktor: { hat: "none", coat: "#7a3a2c", vest: "#d9c26a", hair: "#5a3a26", moustache: true, height: 0.92 },
  psikolog: { hat: "none", coat: "#4a4a5a", vest: "#c9c4b8", hair: "#3a2a1e", glasses: true, beard: true, height: 0.98 },
  orang1: { hat: "flatcap", hatColor: "#5a4a3a", coat: "#7a3a2c", vest: "#2f3b5c", hair: "#3a2a1e", moustache: true },
  orang2: { hat: "none", coat: "#3d6b4f", vest: "#c88a3a", hair: "#2a1e16", beard: true, wide: 1.1 },
  orang3: { hat: "none", coat: "#8a5a7a", vest: "#e9e4d8", scarf: "#3a6a8a", hair: "#a06a3a", height: 0.9 },
};
