// Episode 3 sets: a 1961 psychology lab. Front room (teacher, shock generator, experimenter), a wall with a window, and the learner's room behind it.
import React from "react";
import { realistic } from "../engine/mode";
import { Box, Cyl, Ground, Sign } from "../engine/kit";
import { painted, planks } from "../engine/tex";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import type { Look, V3 } from "../engine/Stage";

export const labLook = (k = 1): Look => realistic({
  fog: "#10161a", fogNear: 14, fogFar: 50,
  sun: { pos: [2, 11, 8], color: "#e8f0f4", intensity: 0.9 * k + 0.15, shadow: 12 },
  hemi: { sky: "#cfe0e8", ground: "#3a3a44", intensity: 0.95 * k + 0.12 },
  ambient: 0.08, exposure: 1.2, aperture: 0.45, warm: "#ffd9a0", cool: "#4a5aa8", vignette: 0.7, saturation: 0.95,
});

// shock generator on a desk: 30 switches (15 V ... 450 V). level = how many are lit (green -> red). lever = 0..1
export const Generator: React.FC<{ pos?: V3; level?: number; lever?: number }> = ({ pos = [-2.4, 0, -1.0], level = 0, lever = 0 }) => {
  const sw = [];
  for (let i = 0; i < 30; i++) {
    const row = i < 15 ? 0 : 1, col = i % 15;
    const on = i < level;
    const hue = 120 - (i / 29) * 120;
    sw.push(<Box key={i} size={[0.1, 0.1, 0.08]} pos={[-1.05 + col * 0.15, 1.52 - row * 0.2, 0.44]} color={on ? `hsl(${hue},85%,55%)` : "#2a2e34"} emissive={on ? `hsl(${hue},90%,50%)` : undefined} emissiveIntensity={on ? 1.4 : 0} shadow={false} />);
  }
  return (
    <group position={pos}>
      <Box size={[3.4, 0.9, 1.3]} pos={[0, 0.45, 0.2]} map={planks("#8a6a44", [2, 1])} />
      <Box size={[2.4, 0.9, 0.8]} pos={[0, 1.35, 0]} color="#59626a" />
      <Box size={[2.3, 0.7, 0.05]} pos={[0, 1.4, 0.42]} color="#1c2024" shadow={false} />
      {sw}
      <Sign lines={["15 V", "450 V"]} pos={[0, 1.88, 0.2]} w={1.0} h={0.34} bg="#1c2024" fg="#e8e2cc" />
      <Cyl r={0.04} h={0.5} pos={[1.0 + 0.0, 1.0, 0.45]} rot={[0.6 - lever * 1.3, 0, 0]} color="#c8c8cc" seg={8} />
      <mesh position={[1.0, 1.0 + (0.25 * Math.cos(0.6 - lever * 1.3)), 0.45 + 0.25 * Math.sin(0.6 - lever * 1.3)]} castShadow><sphereGeometry args={[0.09, 12, 10]} /><meshStandardMaterial color="#b02a2a" roughness={0.5} /></mesh>
    </group>
  );
};

const Chair: React.FC<{ pos: V3; rotY?: number }> = ({ pos, rotY = 0 }) => (
  <group position={pos} rotation={[0, rotY, 0]}>
    <Box size={[0.8, 0.1, 0.8]} pos={[0, 0.42, 0]} color="#6a4a2e" />
    <Box size={[0.8, 0.8, 0.08]} pos={[0, 0.85, -0.38]} color="#6a4a2e" />
    {[[-0.35, -0.35], [0.35, -0.35], [-0.35, 0.35], [0.35, 0.35]].map(([x, z], i) => <Box key={i} size={[0.07, 0.42, 0.07]} pos={[x, 0.21, z]} color="#4a3220" shadow={false} />)}
  </group>
);

// a simple person made of primitives (for the 65% crowd)
const Pawn: React.FC<{ pos: V3; color: string; s?: number }> = ({ pos, color, s = 1 }) => (
  <group position={pos} scale={s}>
    <Cyl r={0.2} r2={0.26} h={0.95} pos={[0, 0.48, 0]} color={color} seg={12} />
    <mesh position={[0, 1.22, 0]} castShadow><sphereGeometry args={[0.22, 14, 12]} /><meshStandardMaterial color={color} roughness={0.8} /></mesh>
  </group>
);

export const Crowd: React.FC<{ t: number; hi?: number }> = ({ t, hi = 13 }) => {
  const out = [];
  for (let i = 0; i < 20; i++) {
    const c = i % 5, r = Math.floor(i / 5);
    const k = interpolate(t, [0.3 + i * 0.07, 0.6 + i * 0.07], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const lit = i < hi && t > 3.2 + i * 0.3;
    out.push(<Pawn key={i} pos={[-2.2 + c * 0.75, 0, -1.2 + r * 0.8]} color={lit ? "#e8553a" : "#8d96a8"} s={Math.max(0.001, k)} />);
  }
  return <group>{out}</group>;
};

// The lab. Partition wall at z = -2.6 with a window (x -1.2..1.6, y 1.2..2.7). Learner's chair behind the window at (0.4, 0, -4.2).
export const Lab: React.FC<{ level?: number; lever?: number; dim?: number; chair?: boolean; gen?: boolean; children?: React.ReactNode }> = ({ level = 0, lever = 0, dim = 1, chair = true, gen = true, children }) => {
  const wall = painted("#6a7f7a", [6, 2], 600);
  const wall2 = painted("#7a7a68", [6, 2], 600);
  return (
    <group>
      <Ground map={painted("#6a6254", [24, 24], 900)} size={60} />
      {/* partition wall with window */}
      <Box size={[6.2, 5, 0.25]} pos={[-4.7, 2.5, -2.6]} map={wall} />
      <Box size={[6.2, 5, 0.25]} pos={[4.7, 2.5, -2.6]} map={wall} />
      <Box size={[2.8, 0.7, 0.25]} pos={[0.2, 0.35, -2.6]} map={wall} />
      <Box size={[2.8, 2.5, 0.25]} pos={[0.2, 3.75, -2.6]} map={wall} />
      <mesh position={[0.2, 1.6, -2.62]}><planeGeometry args={[2.8, 1.8]} /><meshStandardMaterial color="#bcd4e0" transparent opacity={0.12} roughness={0.1} depthWrite={false} /></mesh>
      <Box size={[0.08, 1.8, 0.12]} pos={[-1.2, 1.6, -2.5]} color="#2a2a2e" />
      <Box size={[0.08, 1.8, 0.12]} pos={[1.6, 1.6, -2.5]} color="#2a2a2e" />
      <Box size={[2.9, 0.1, 0.2]} pos={[0.2, 0.72, -2.5]} color="#2a2a2e" />
      {/* learner room */}
      <Box size={[16, 5, 0.25]} pos={[0, 2.5, -6.4]} map={wall2} />
      <Box size={[0.25, 5, 4]} pos={[-5.2, 2.5, -4.4]} map={wall2} />
      <Box size={[0.25, 5, 4]} pos={[5.2, 2.5, -4.4]} map={wall2} />
      {chair ? <Chair pos={[0.4, 0, -4.2]} /> : null}
      {/* front room desk + generator */}
      {gen ? <Generator level={level} lever={lever} /> : null}
      {/* lamp */}
      <Box size={[1.6, 0.1, 0.5]} pos={[-1, 4.6, 0]} color="#f4f0e0" emissive="#fff6dc" emissiveIntensity={1.4 * dim} shadow={false} />
      <pointLight position={[-1.2, 4.2, 0.6]} intensity={40 * dim} distance={16} decay={1.6} color="#f0ecdc" />
      <pointLight position={[0.4, 3.6, -4.8]} intensity={14 * dim} distance={9} decay={1.6} color="#e6ecd8" />
      {children}
    </group>
  );
};
