// Episode 4 world: bathroom, street, cars, birds, tower, Earth from space, grocery rain.
import React from "react";
import { realistic } from "../engine/mode";
import * as THREE from "three";
import { Box, Cyl, Ground, Sign, Window } from "../engine/kit";
import { painted, sky } from "../engine/tex";
import { LAYER_FX } from "../engine/Stage";
import type { Look, V3 } from "../engine/Stage";
import { Toon3D as Toon } from "../engine/Char3D";
import type { ToonSpec } from "../engine/draw";

export const R = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
// fall with gravity g from y0 starting at t0, one small bounce
export const drop = (y0: number, t: number, t0: number, g = 14) => {
  const s = Math.max(0, t - t0); const y = y0 - 0.5 * g * s * s;
  if (y > 0) return y;
  const tl = Math.sqrt((2 * y0) / g); const b = s - tl; const v = Math.sqrt(2 * g * y0) * 0.22;
  return Math.max(0, v * b - 0.5 * g * b * b);
};

export const dayLook = (): Look => realistic({
  sky: sky("#4aa0f0", "#8fd0ff", "#d8f0ff", "#bfe8ff"),
  fog: "#cfe8f8", fogNear: 30, fogFar: 120,
  sun: { pos: [10, 18, 8], color: "#fff4d8", intensity: 2.6, shadow: 24 },
  hemi: { sky: "#a8d4ff", ground: "#7a8a5a", intensity: 1.0 },
  ambient: 0.15, exposure: 1.05, aperture: 0.4, warm: "#ffe0a0", cool: "#6aa0e8", vignette: 0.35, saturation: 1.15,
});
export const spaceLook = (): Look => realistic({
  sky: sky("#000004", "#04061a", "#0a0f30", "#05071a", true),
  fog: "#000008", fogNear: 60, fogFar: 200,
  sun: { pos: [14, 5, 12], color: "#ffffff", intensity: 3.2, shadow: 6 },
  hemi: { sky: "#3a5aa8", ground: "#10142a", intensity: 0.35 },
  ambient: 0.05, exposure: 1.1, aperture: 0.3, warm: "#ffe6b0", cool: "#3a4ac8", vignette: 0.55, saturation: 1.1,
},{ env: 0.25 });

// a person that can float/spin: pivot at body centre
export const Fly: React.FC<{ spec: ToonSpec; p: V3; roll?: number; pose?: any; s?: number; seed?: number }> = ({ spec, p, roll = 0, pose = {}, s = 1, seed = 0 }) => (
  <group position={[p[0], p[1] + 0.88 * s, p[2]]} rotation={[0, 0, roll]}>
    <Toon spec={spec} pose={pose} pos={[0, -0.88 * s, 0]} h={1.75 * s} seed={seed} />
  </group>
);

// ---------- street ----------
export const Car: React.FC<{ p: V3; color?: string; roll?: number; pitch?: number }> = ({ p, color = "#d8483a", roll = 0, pitch = 0 }) => (
  <group position={[p[0], p[1], p[2]]} rotation={[pitch, 0, roll]}>
    <Box size={[2.4, 0.6, 1.1]} pos={[0, 0.55, 0]} color={color} />
    <Box size={[1.2, 0.5, 1.0]} pos={[-0.1, 1.05, 0]} color={color} />
    <Box size={[1.0, 0.36, 1.02]} pos={[-0.1, 1.07, 0]} color="#bfe0f0" shadow={false} />
    {[[-0.8, 0.55], [0.8, 0.55], [-0.8, -0.55], [0.8, -0.55]].map(([x, z], i) => <Cyl key={i} r={0.27} h={0.2} pos={[x, 0.27, z]} rot={[Math.PI / 2, 0, 0]} color="#1c1c22" seg={12} />)}
  </group>
);

export const Bird: React.FC<{ p: V3; t: number; seed?: number; face?: number }> = ({ p, t, seed = 0, face = 1 }) => {
  const f = Math.sin(t * 16 + seed) * 0.7;
  return (
    <group position={p} scale={[face, 1, 1]}>
      <mesh castShadow><sphereGeometry args={[0.3, 12, 10]} /><meshStandardMaterial color="#6a7a9a" roughness={0.9} /></mesh>
      <mesh position={[0.28, 0.18, 0]} castShadow><sphereGeometry args={[0.18, 12, 10]} /><meshStandardMaterial color="#7a8aaa" roughness={0.9} /></mesh>
      <mesh position={[0.46, 0.16, 0]} rotation={[0, 0, -Math.PI / 2]}><coneGeometry args={[0.06, 0.2, 8]} /><meshStandardMaterial color="#f0b030" /></mesh>
      <mesh position={[0.36, 0.24, 0.12]}><sphereGeometry args={[0.04, 8, 8]} /><meshBasicMaterial color="#ffffff" /></mesh>
      <mesh position={[0.36, 0.24, -0.12]}><sphereGeometry args={[0.04, 8, 8]} /><meshBasicMaterial color="#ffffff" /></mesh>
      <Box size={[0.25, 0.04, 0.7]} pos={[0, 0.05, 0.4]} rot={[f, 0, 0]} color="#56668a" />
      <Box size={[0.25, 0.04, 0.7]} pos={[0, 0.05, -0.4]} rot={[-f, 0, 0]} color="#56668a" />
      <Box size={[0.35, 0.04, 0.2]} pos={[-0.38, 0.0, 0]} color="#56668a" />
    </group>
  );
};

const Tree: React.FC<{ pos: V3; s?: number }> = ({ pos, s = 1 }) => (
  <group position={pos} scale={s}>
    <Cyl r={0.22} r2={0.3} h={2.4} pos={[0, 1.2, 0]} color="#6a4a32" />
    <mesh position={[0, 3.2, 0]} castShadow><sphereGeometry args={[1.5, 14, 10]} /><meshStandardMaterial color="#3f9a4a" roughness={1} /></mesh>
  </group>
);

export const Tower: React.FC<{ pos: V3; floors?: number; cols?: number; color?: string }> = ({ pos, floors = 12, cols = 4, color = "#d8c8a8" }) => {
  const w = cols * 1.8 + 0.8, h = floors * 3;
  const wins = [];
  for (let f = 0; f < floors; f++) for (let c = 0; c < cols; c++)
    wins.push(<Window key={f + "-" + c} w={0.9} h={1.3} pos={[-w / 2 + 1.3 + c * 1.8, 1.9 + f * 3, 3.01]} lit={R(f * 7 + c) > 0.6} />);
  return (
    <group position={pos}>
      <Box size={[w, h, 6]} pos={[0, h / 2, 0]} map={painted(color, [3, 8], 500)} />
      {wins}
    </group>
  );
};

export const Street: React.FC<{ pole?: boolean; children?: React.ReactNode; tower?: boolean }> = ({ pole = false, tower = false, children }) => (
  <group>
    <Ground map={painted("#6aa84a", [26, 26], 1000)} size={300} />
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, -1]} receiveShadow><planeGeometry args={[300, 8]} /><meshStandardMaterial map={painted("#4a4a52", [60, 1], 700)} roughness={1} /></mesh>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.03, -1]}><planeGeometry args={[300, 0.15]} /><meshStandardMaterial color="#f0e6a8" roughness={1} /></mesh>
    <Box size={[300, 0.15, 3]} pos={[0, 0.07, 4.2]} color="#b8b4a8" />
    {[-30, -18, -8, 8, 18, 30].map((x, i) => <Box key={i} size={[6 + R(i) * 3, 5 + R(i + 5) * 8, 6]} pos={[x, 3 + R(i + 5) * 4, -12 - R(i + 9) * 3]} map={painted(["#d8c8a8", "#c8d4d8", "#e0b8a0"][i % 3], [3, 3], 500)} />)}
    {[-12, 12, 22, -22].map((x, i) => <Tree key={i} pos={[x, 0, 5.4]} s={1 + R(i) * 0.4} />)}
    {tower ? <Tower pos={[2, 0, -9]} floors={12} cols={4} /> : null}
    {pole ? <group>
      <Cyl r={0.12} h={6} pos={[1.5, 3, 2.2]} color="#7a7a82" seg={10} />
      <Sign lines={["WAHANA", "GRATIS"]} pos={[1.5, 6.4, 2.2]} w={1.8} h={0.8} bg="#d8483a" fg="#fff4d8" />
    </group> : null}
    {children}
  </group>
);

// ---------- bathroom ----------
export const Bath: React.FC<{ children?: React.ReactNode; toilet?: V3; toiletRoll?: number }> = ({ children, toilet = [0, 0, -1.6], toiletRoll = 0 }) => (
  <group>
    <Ground map={painted("#e8e2d0", [14, 14], 500)} size={30} />
    <Box size={[7, 3.6, 0.2]} pos={[0, 1.8, -2.5]} map={painted("#bfe0e8", [6, 3], 700)} />
    <Box size={[0.2, 3.6, 6]} pos={[-3.5, 1.8, 0.5]} map={painted("#b4d8e0", [6, 3], 700)} />
    <Box size={[0.2, 3.6, 6]} pos={[3.5, 1.8, 0.5]} map={painted("#b4d8e0", [6, 3], 700)} />
    <Box size={[7, 0.2, 7]} pos={[0, 3.7, 0.5]} color="#e8e8ec" />
    <Window w={1.2} h={1.0} pos={[-1.8, 2.3, -2.38]} lit />
    <group position={toilet} rotation={[0, 0, toiletRoll]}>
      <Cyl r={0.3} r2={0.36} h={0.45} pos={[0, 0.22, 0]} color="#f4f4f6" seg={14} />
      <Box size={[0.7, 0.08, 0.8]} pos={[0, 0.5, 0.1]} color="#f4f4f6" />
      <Box size={[0.7, 0.7, 0.25]} pos={[0, 0.8, -0.35]} color="#f4f4f6" />
    </group>
    {children}
  </group>
);
export const Flipflop: React.FC<{ p: V3; roll?: number; color?: string }> = ({ p, roll = 0, color = "#d8483a" }) => (
  <group position={p} rotation={[roll, roll * 0.7, 0]}>
    <Box size={[0.42, 0.06, 0.16]} pos={[0, 0, 0]} color={color} />
    <Box size={[0.08, 0.1, 0.14]} pos={[0.05, 0.06, 0]} color="#f4e8c8" />
  </group>
);
export const Blob: React.FC<{ p: V3; r?: number; color?: string }> = ({ p, r = 0.12, color = "#6ab8f0" }) => (
  <mesh position={p}><sphereGeometry args={[r, 12, 10]} /><meshStandardMaterial color={color} transparent opacity={0.8} roughness={0.2} /></mesh>
);

// ---------- Earth ----------
const earthTex = (() => {
  if (typeof document === "undefined") return null as any;
  const c = document.createElement("canvas"); c.width = 1024; c.height = 512;
  const g = c.getContext("2d")!;
  g.fillStyle = "#1f63c8"; g.fillRect(0, 0, 1024, 512);
  const blobs = [[200, 200, 120], [330, 320, 80], [600, 170, 140], [740, 340, 90], [880, 200, 70], [450, 110, 60]];
  g.fillStyle = "#3f9a4a";
  for (const [x, y, r] of blobs) for (let k = 0; k < 14; k++) { g.beginPath(); g.ellipse(x + (R(k + x) - 0.5) * r * 1.2, y + (R(k + y) - 0.5) * r * 0.8, r * (0.3 + R(k) * 0.5), r * (0.2 + R(k + 3) * 0.4), R(k) * 3, 0, 7); g.fill(); }
  g.fillStyle = "rgba(255,255,255,0.6)";
  for (let k = 0; k < 60; k++) { g.beginPath(); g.ellipse(R(k) * 1024, R(k + 9) * 512, 30 + R(k + 2) * 60, 8 + R(k + 4) * 14, R(k) * 3, 0, 7); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
})();

export const Earth: React.FC<{ t: number; atmos?: number; spread?: number }> = ({ t, atmos = 1, spread = 0 }) => {
  const drops = [];
  for (let i = 0; i < 26 && spread > 0; i++) {
    const a = R(i) * Math.PI * 2, b = (R(i + 4) - 0.5) * Math.PI, k = 2.2 + spread * (0.4 + R(i + 8) * 1.6);
    drops.push(<mesh key={i} position={[Math.cos(a) * Math.cos(b) * k, Math.sin(b) * k, Math.sin(a) * Math.cos(b) * k]}><sphereGeometry args={[0.09 + R(i + 2) * 0.1, 10, 8]} /><meshStandardMaterial color="#5ab0f0" roughness={0.2} /></mesh>);
  }
  return (
    <group>
      <mesh rotation={[0.3, t * 0.25, 0]} castShadow><sphereGeometry args={[2.2, 48, 32]} /><meshStandardMaterial map={earthTex} roughness={0.9} /></mesh>
      <mesh layers={LAYER_FX} scale={1 + spread * 0.12}><sphereGeometry args={[2.32, 32, 24]} /><meshBasicMaterial color="#7ab8ff" transparent opacity={0.22 * atmos} depthWrite={false} fog={false} /></mesh>
      {drops}
    </group>
  );
};

// ---------- groceries ----------
export const Groceries: React.FC<{ t: number; n?: number; spread?: number; top?: number }> = ({ t, n = 60, spread = 7, top = 14 }) => {
  const out = [];
  const cols = ["#d8483a", "#f0c030", "#4aa84a", "#f4f4f6", "#c88a3a", "#3a6aa8"];
  for (let i = 0; i < n; i++) {
    const t0 = R(i) * 1.4, y = drop(top + R(i + 3) * 3, t, t0, 16);
    const x = (R(i + 11) - 0.5) * spread, z = 1 + R(i + 17) * 3;
    const kind = i % 4, col = cols[i % cols.length];
    const rot: V3 = [t * (2 + R(i)), t * 1.5, t * (1 + R(i + 1))];
    out.push(
      <group key={i} position={[x, y, z]} rotation={rot}>
        {kind === 0 ? <mesh castShadow><sphereGeometry args={[0.18, 10, 8]} /><meshStandardMaterial color={col} roughness={0.6} /></mesh> : null}
        {kind === 1 ? <Box size={[0.4, 0.22, 0.25]} color="#c8923a" /> : null}
        {kind === 2 ? <Box size={[0.2, 0.4, 0.2]} color={col} /> : null}
        {kind === 3 ? <Cyl r={0.12} h={0.3} color={col} seg={10} /> : null}
      </group>
    );
  }
  return <group>{out}</group>;
};
