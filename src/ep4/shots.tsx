// Episode 4 (Gravitasi hilang 5 detik) shot list: one entry per voice line (episodes/ep4/shots.json).
import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import type { CamKeys, Look } from "../engine/Stage";
import { Toon3D as Toon } from "../engine/Char3D";
import { Sign, Cyl } from "../engine/kit";
import { Street, Bath, Fly, Car, Bird, Earth, Groceries, Flipflop, Blob, R, drop, cl, dayLook, spaceLook } from "./sets";
import { C, FOLK } from "./cast";

export type Shot = { look: Look; cam: CamKeys; focus: number; Body: React.FC<{ dur: number }> };
const useT = () => { const f = useCurrentFrame(); const { fps } = useVideoConfig(); return f / fps; };
// fn gets t and dur in SECONDS (Stage passes dur in frames)
const B = (fn: (t: number, dur: number) => React.ReactNode): React.FC<{ dur: number }> => ({ dur }) => { const t = useT(); const { fps } = useVideoConfig(); return <>{fn(t, dur / fps)}</>; };

const day = dayLook();
const space = spaceLook();
const scream = { eyes: "wide", mouth: "open", armL: "up", armR: "up" } as const;

type FolkProps = { t: number; mode: "stand" | "float" | "fall"; t0?: number; n?: number; z?: number; x0?: number; sx?: number; y0?: number; yBase?: number };
const Folk: React.FC<FolkProps> = ({ t, mode, t0 = 0, n = 5, z = 2.2, x0 = -2.2, sx = 1.1, y0 = 5, yBase = 0 }) => (
  <>{Array.from({ length: n }).map((_, i) => {
    const x = x0 + i * sx, spec = FOLK[i % 5];
    let y = yBase, roll = 0; let pose: any = { eyes: "dot", mouth: "smile" };
    if (mode === "float") {
      const s = Math.max(0, t - t0), k = Math.min(1, s);
      y = yBase + s * (0.8 + R(i) * 1.4) + Math.sin(t * 3 + i) * 0.1 * k;
      roll = (Math.sin(t * 2.2 + i * 2) * 0.6 + s * 0.35 * (i % 2 ? 1 : -1)) * k;
      if (s > 0) pose = scream;
    }
    if (mode === "fall") {
      y = drop(y0 + R(i) * 3, t, t0, 14);
      const air = y > 0.05; pose = air ? scream : { eyes: "closed", mouth: "o" };
      roll = air ? Math.sin(t * 6 + i) * 0.5 : 0;
    }
    return <Fly key={i} spec={spec} p={[x + (mode === "float" ? Math.sin(t * 1.5 + i) * 0.3 : 0), y, z + (R(i + 5) - 0.5) * 1.2]} roll={roll} pose={pose} seed={i} />;
  })}</>
);

export const SHOTS: Record<number, Shot> = {
  1: { look: space, focus: 10, cam: { from: [0, 0.4, 10], to: [0, 0.2, 8], lookFrom: [0, -0.4, 0], fov: 50 },
    Body: B((t) => <group><Earth t={t} /><Sign lines={["GRAVITASI", "HILANG 5 DETIK"]} pos={[0, -2.6, 3]} w={3.4} h={1.2} bg="#16213f" fg="#fff4d8" /></group>) },
  2: { look: day, focus: 6, cam: { from: [-0.8, 1.5, 7.5], to: [-0.3, 1.6, 6.2], lookFrom: [0, 1.4, 3], fov: 40 },
    Body: B(() => <Street><Toon spec={C.kamu} pose={{ eyes: "happy", mouth: "grin", armL: "up", armR: "up" }} pos={[0, 0, 3]} /></Street>) },
  3: { look: day, focus: 4.6, cam: { from: [0, 1.5, 6.6], to: [0, 1.5, 5.6], lookFrom: [0, 1.5, 3], fov: 32 },
    Body: B(() => <Street><Toon spec={C.kamu} pose={{ eyes: "wide", mouth: "flat", look: 1 }} pos={[0, 0, 3]} /></Street>) },
  4: { look: day, focus: 5, cam: { from: [0.5, 1.5, 5.5], to: [0.3, 1.4, 4.2], lookFrom: [0, 1.0, -1.5], fov: 44 },
    Body: B((t) => {
      const s = Math.max(0, t - 3.0);
      return <Bath><Fly spec={C.kamu} p={[0, 0.12 + s * s * 0.5, -1.25]} roll={s * 0.2} pose={{ sit: true, eyes: s > 0 ? "wide" : "dot", mouth: s > 0 ? "o" : "flat", armL: s > 0 ? "up" : "down", armR: s > 0 ? "up" : "down" }} /></Bath>;
    }) },
  5: { look: day, focus: 5.5, cam: { from: [-2, 1.8, 5.5], to: [2, 1.8, 5.5], lookFrom: [-0.5, 1.6, -1], lookTo: [0.5, 1.6, -1], fov: 46, ease: "linear" },
    Body: B((t) => {
      const s = Math.max(0, t - 0.15), k = Math.min(1, s);
      const blobs = Array.from({ length: 14 }).map((_, i) => <Blob key={i} p={[-0.6 + R(i) * 1.2 + Math.sin(t * 2 + i) * 0.2 * k, 0.6 + s * (0.5 + R(i + 3) * 0.9), -1.4 + R(i + 6) * 1.2]} r={0.1 + R(i + 2) * 0.08} />);
      return (
        <Bath toilet={[0, Math.min(2.2, s * 0.8), -1.6]} toiletRoll={s * 0.5}>
          <Fly spec={C.kamu} p={[0.2 + Math.sin(t * 2) * 0.2, Math.min(2.3, 0.4 + s * 1.0), -1.0]} roll={Math.sin(t * 2.4) * 0.7 * k} pose={{ ...scream }} />
          <Flipflop p={[-1.2 + s * 0.2, 0.05 + Math.min(2.6, s * 0.9), 0.3]} roll={s * 2} />
          <Flipflop p={[-0.5, 0.05 + Math.min(2.8, s * 1.1), 0.6]} roll={s * -2.3} color="#3a6aa8" />
          {blobs}
        </Bath>
      );
    }) },
  6: { look: day, focus: 3.4, cam: { from: [0, 1.7, 3.8], to: [0, 1.8, 3.0], lookFrom: [0, 1.7, -1], fov: 38 },
    Body: B((t) => (
      <Bath toilet={[1.8, 2.0, -1.8]} toiletRoll={0.9}>
        <Fly spec={C.kamu} p={[0, 1.3 + Math.sin(t * 2) * 0.15, -1.0]} roll={Math.sin(t * 1.6) * 0.5} pose={{ eyes: "sad", mouth: "wavy", shiver: true, armL: "hold", armR: "hold" }} />
        {Array.from({ length: 6 }).map((_, i) => <Blob key={i} p={[Math.cos(t * 1.3 + i) * 1.3, 1.5 + Math.sin(t * 1.7 + i * 2) * 0.7, -1.0 + Math.sin(t * 1.3 + i) * 0.6]} r={0.13} color={["#f4e8a0", "#f4f4f6", "#c8923a"][i % 3]} />)}
      </Bath>
    )) },
  7: { look: day, focus: 11, cam: { from: [0, 1.6, 11], to: [0, 2.0, 10], lookFrom: [0, 1.5, 2], fov: 50 },
    Body: B((t) => <Street><Folk t={t} mode="float" t0={0.2} /></Street>) },
  8: { look: day, focus: 10, cam: { from: [-1, 0.9, 10], to: [0, 1.4, 9], lookFrom: [0, 1.5, -1.5], fov: 50 },
    Body: B((t) => { const s = Math.max(0, t - 0.2); return <Street><Car p={[-1.2, s * 1.2, -1.6]} roll={s * 0.4} pitch={s * 0.12} /><Car p={[2.6, s * 1.5, -2.2]} color="#3a6aa8" roll={-s * 0.5} /></Street>; }) },
  9: { look: day, focus: 9, cam: { from: [0.5, 3.0, 10.5], to: [1.0, 3.5, 9.5], lookFrom: [1.2, 3.2, 2.2], fov: 52 },
    Body: B((t) => (
      <Street pole>
        {[1.0, 2.2, 3.4, 4.6].map((h, i) => <Fly key={i} spec={FOLK[i]} p={[1.0 - 0.1, h, 2.2]} roll={-1.25 + Math.sin(t * 5 + i * 1.3) * 0.25} pose={scream} seed={i} />)}
      </Street>
    )) },
  10: { look: day, focus: 8, cam: { from: [0, 3.0, 9], to: [0, 3.1, 8], lookFrom: [0.3, 3.1, 3], fov: 40 },
    Body: B((t) => (
      <Street>
        <Bird p={[-0.9, 3.0 + Math.sin(t * 5) * 0.08, 3]} t={t} face={1} seed={1} /><Sign lines={["?"]} pos={[-0.9, 3.9, 3]} w={0.55} h={0.55} bg="#fff4d8" fg="#3a2a1c" />
        <Bird p={[0.6, 3.6 + Math.sin(t * 5 + 1) * 0.08, 2.5]} t={t} face={-1} seed={2} /><Sign lines={["?"]} pos={[0.6, 4.5, 2.5]} w={0.55} h={0.55} bg="#fff4d8" fg="#3a2a1c" />
        <Bird p={[1.6, 2.7 + Math.sin(t * 5 + 2) * 0.08, 3.4]} t={t} face={-1} seed={3} /><Sign lines={["?"]} pos={[1.6, 3.6, 3.4]} w={0.55} h={0.55} bg="#fff4d8" fg="#3a2a1c" />
      </Street>
    )) },
  11: { look: day, focus: 9, cam: { from: [0, 1.5, 9], to: [0.5, 2.2, 8], lookFrom: [0.5, 3.4, 2], fov: 52 },
    Body: B((t) => (
      <Street>
        <Bird p={[-1.4, 2.4 + Math.sin(t * 5) * 0.08, 5.5]} t={t} face={1} seed={1} />
        <Sign lines={["?"]} pos={[-1.4, 3.2, 5.5]} w={0.5} h={0.5} bg="#fff4d8" fg="#3a2a1c" />
        <Folk t={t} mode="float" t0={-2} n={3} x0={-1.2} sx={1.4} yBase={1.2} z={2} />
      </Street>
    )) },
  12: { look: day, focus: 9, cam: { from: [0, 3.2, 9], to: [0.4, 3.6, 8.2], lookFrom: [0, 3.6, 2.5], fov: 46 },
    Body: B((t) => {
      const flap = Math.sin(t * 14) > 0;
      return (
        <Street>
          <Fly spec={C.kamu} p={[Math.sin(t * 1.4) * 0.5, 3.2 + Math.sin(t * 3) * 0.3, 2.5]} roll={t * 2.2} pose={{ eyes: "wide", mouth: "open", armL: flap ? "up" : "down", armR: flap ? "down" : "up" }} />
          <Bird p={[1.3, 3.4 + Math.sin(t * 5) * 0.1, 3]} t={t} face={-1} seed={3} />
          <Sign lines={["?"]} pos={[1.3, 4.2, 3]} w={0.5} h={0.5} bg="#fff4d8" fg="#3a2a1c" />
        </Street>
      );
    }) },
  13: { look: day, focus: 6, cam: { from: [0, 3, 10], to: [0, 3.2, 9], lookFrom: [0, 3.2, 3], fov: 50 },
    Body: B((t) => (
      <Street>
        <Folk t={t + 3} mode="float" t0={0} n={5} yBase={2.5} z={1.5} />
        <Sign lines={[String(Math.max(1, 5 - Math.floor(t / 0.4)))]} pos={[0, 4.8, 5]} w={1.5} h={1.5} bg="#1f2a44" fg="#fff4d8" />
      </Street>
    )) },
  14: { look: day, focus: 6, cam: { from: [0, 3, 10], to: [0, 3, 8.8], lookFrom: [0, 3.2, 3], fov: 50 },
    Body: B((t) => (
      <Street>
        {t < 1.2 ? <Folk t={t + 4} mode="float" t0={0} n={5} yBase={2.5} z={1.5} /> : <Folk t={t} mode="fall" t0={1.2} y0={5} n={5} z={1.5} />}
        <Sign lines={["GRAVITASI", "KEMBALI!"]} pos={[0, 3.6, 5]} w={3.4} h={1.6} bg="#b02a2a" fg="#fff4d8" />
      </Street>
    )) },
  15: { look: day, focus: 10, cam: { from: [0, 3.5, 10], to: [0, 2.0, 9], lookFrom: [0, 4, 2], lookTo: [0, 1, 2], fov: 50 },
    Body: B((t) => (
      <Street>
        <Folk t={t} mode="fall" t0={0} y0={4} n={5} z={2} />
        <Car p={[-1.8, drop(4, t, 0, 14), -1.8]} roll={t < 0.9 ? t * 0.5 : 0} />
      </Street>
    )) },
  16: { look: day, focus: 8, cam: { from: [-3, 0.8, 8], to: [-2.5, 0.9, 7.2], lookFrom: [0, 0.9, -1.5], fov: 46 },
    Body: B((t) => {
      const y = drop(3.5, t, 0.1, 14); const hit = Math.max(0, t - 0.1 - Math.sqrt(2 * 3.5 / 14));
      return (
        <Street>
          <Car p={[0, y, -1.6]} roll={y > 0.05 ? 0.15 : 0} pitch={y > 0.05 ? 0.1 : 0} />
          {hit > 0 ? [0, 1, 2, 3, 4, 5].map((i) => <mesh key={i} position={[-1.6 + i * 0.65, 0.3 + hit * 0.6, -1.6 + (i % 2) * 0.8]} scale={0.3 + hit * 1.6}><sphereGeometry args={[0.4, 10, 8]} /><meshStandardMaterial color="#c8c0b0" transparent opacity={Math.max(0, 0.6 - hit * 0.7)} depthWrite={false} /></mesh>) : null}
        </Street>
      );
    }) },
  17: { look: day, focus: 11, cam: { from: [0, 2.2, 10.5], to: [0, 2.0, 9.8], lookFrom: [0, 2.2, 2], fov: 50 },
    Body: B((t) => <Street><Folk t={t} mode="fall" t0={0} y0={6} n={5} z={2} /></Street>) },
  18: { look: day, focus: 8, cam: { from: [0, 1.2, 8], to: [0, 1.4, 7.2], lookFrom: [0, 4, 2], fov: 52 },
    Body: B((t) => <Street><Groceries t={t} top={8} /><Toon spec={C.kamu} pose={{ eyes: "wide", mouth: "o", armL: "up", armR: "up" }} pos={[0, 0, 4]} /></Street>) },
  19: { look: day, focus: 18, cam: { from: [3, 2, 12], to: [2.5, 22, 15], lookFrom: [1.5, 4, -6], lookTo: [1.1, 26, -6], fov: 55 },
    Body: B((t) => (
      <Street tower>
        <Sign lines={["LANTAI 10"]} pos={[1.1, 31.0, -5.9]} w={1.8} h={0.5} bg="#1f2a44" fg="#fff4d8" />
        <Toon spec={C.kamu} pose={{ eyes: "wide", mouth: "open", armL: "up", armR: "up", shiver: true }} pos={[1.1 + Math.sin(t * 9) * 0.03, 27.4, -5.7]} />
      </Street>
    )) },
  20: { look: space, focus: 12, cam: { from: [3, 1, 14], to: [0, 0.5, 10], lookFrom: [0, -0.3, 0], fov: 50 },
    Body: B((t) => <group><Earth t={t} /><Sign lines={["MASALAH", "SEBENARNYA"]} pos={[0, -2.6, 3]} w={3.4} h={1.2} bg="#16213f" fg="#fff4d8" /></group>) },
  21: { look: space, focus: 12, cam: { from: [-2.5, 1, 11], to: [2.5, 1, 11], lookFrom: [0, 0, 0], fov: 50, ease: "linear" },
    Body: B((t) => (
      <group>
        <Earth t={t} atmos={interpolate(t, [0, 8], [1, 0.15], cl)} spread={interpolate(t, [1, 8], [0, 3], cl)} />
        <Sign lines={[t < 4 ? "ATMOSFER" : "LAUTAN"]} pos={[0, -2.8, 3]} w={3} h={0.9} bg="#16213f" fg="#fff4d8" />
      </group>
    )) },
  22: { look: day, focus: 5, cam: { from: [0.6, 1.5, 7], to: [0.2, 1.6, 5.6], lookFrom: [0, 1.4, 3], fov: 40 },
    Body: B(() => <Street><Toon spec={C.kamu} pose={{ eyes: "happy", mouth: "grin", armR: "wave" }} pos={[0, 0, 3]} /></Street>) },
  23: { look: day, focus: 3.6, cam: { from: [0, 1.5, 6.6], to: [0, 1.55, 5.5], lookFrom: [0, 1.5, 3], fov: 32 },
    Body: B(() => <Street><Toon spec={C.kamu} pose={{ eyes: "wide", mouth: "o", shiver: true }} pos={[0, 0, 3]} /></Street>) },
  24: { look: space, focus: 10, cam: { from: [0, 0.4, 10], to: [0, 0.2, 8.4], lookFrom: [0, -0.4, 0], fov: 50 },
    Body: B((t) => <group><Earth t={t} /><Sign lines={["TIKET TERBANG", "GRATIS"]} pos={[0, -2.6, 3]} w={3.4} h={1.2} bg="#2a6a3a" fg="#fff4d8" /></group>) },
  25: { look: day, focus: 8, cam: { from: [0, 1.8, 8], to: [0, 1.8, 7], lookFrom: [0, 1.8, 3], fov: 48 },
    Body: B(() => (
      <Street>
        <Sign lines={["BIAYA", "PENDARATAN", "???"]} pos={[0, 2.6, 3]} w={2.4} h={2.0} bg="#f4ecd0" fg="#3a2a1c" />
        <Toon spec={C.kamu} pose={{ sit: true, eyes: "closed", mouth: "o" }} pos={[0, 0.12, 3.6]} />
      </Street>
    )) },
  26: { look: day, focus: 8, cam: { from: [0, 1.9, 8.5], to: [0, 2.1, 10.5], lookFrom: [0, 1.9, 3], fov: 48 },
    Body: B(() => (
      <Street>
        <Sign lines={["TIDAK", "DITANGGUNG", "ASURANSI"]} pos={[0, 3.0, 3]} w={2.8} h={2.0} bg="#8a1a1a" fg="#ffe8e0" />
        <Toon spec={C.kamu} pose={{ eyes: "sad", mouth: "flat", armL: "shrug", armR: "shrug" }} pos={[0, 0, 3.6]} />
      </Street>
    )) },
};
