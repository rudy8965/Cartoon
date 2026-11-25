// Episode 2 (Kandang Bubrah) shot list: one entry per voice line (episodes/ep2/shots.json).
import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import type { CamKeys, Look } from "../engine/Stage";
import { Toon3D as Toon } from "../engine/Char3D";
import { Village, nightLook, dawnLook } from "./sets";
import { C } from "./cast";

export type Shot = { look: Look; cam: CamKeys; focus: number; Body: React.FC<{ dur: number }> };
const useT = () => { const f = useCurrentFrame(); const { fps } = useVideoConfig(); return f / fps; };
// fn gets t and dur in SECONDS (Stage passes dur in frames)
const B = (fn: (t: number, dur: number) => React.ReactNode): React.FC<{ dur: number }> => ({ dur }) => { const t = useT(); const { fps } = useVideoConfig(); return <>{fn(t, dur / fps)}</>; };
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

const night = nightLook();
const dawn = dawnLook();
const J: [number, number, number] = [-1, 0, 3.5];

export const SHOTS: Record<number, Shot> = {
  // 1 establishing: the village at night, drifting toward the old barn
  1: { look: night, focus: 14, cam: { from: [-16, 6.5, 15], to: [-8, 3.4, 11], lookFrom: [2, 2, -3], lookTo: [4, 1.6, -3], fov: 52 },
    Body: B(() => <Village glow={0.0} />) },
  // 2 the barn is empty
  2: { look: night, focus: 7, cam: { from: [1.5, 1.4, 8.5], to: [3.0, 1.5, 6.4], lookFrom: [4, 1.5, -2], fov: 50 },
    Body: B(() => <Village glow={0} door={0.5} />) },
  // 3 Jaka walks by
  3: { look: night, focus: 9, cam: { from: [-5.6, 1.5, 8.6], to: [0.9, 1.5, 8.6], lookFrom: [-6, 1.2, 3.5], lookTo: [0.5, 1.2, 3.5], fov: 48, ease: "linear" },
    Body: B((t, dur) => <Village glow={0}><Toon spec={C.jaka} pose={{ walk: 1, eyes: "dot", mouth: "flat" }} pos={[0, 0, 3.5]} path={{ from: [-6, 0, 3.5], to: [0.5, 0, 3.5], start: 0, end: dur }} /></Village>) },
  // 4 he hears something
  4: { look: night, focus: 4.5, cam: { from: [-2.6, 1.4, 7.5], to: [-1.6, 1.55, 6.2], lookFrom: [-1, 1.4, 3.5], fov: 44 },
    Body: B((t) => <Village glow={interpolate(t, [2.5, 4.2], [0, 0.6], clamp)}><Toon spec={C.jaka} pose={{ eyes: "wide", mouth: "o", armL: "up", look: 1 }} pos={J} /></Village>) },
  // 5 the voice: "Jaka... bukakan pintu, Nak..."
  5: { look: night, focus: 4, cam: { from: [4, 1.5, 4.6], to: [4, 1.5, 2.6], lookFrom: [4, 1.4, -2], fov: 46 },
    Body: B((t) => <Village glow={1.0} door={0.5 + 0.12 * Math.sin(t * 5)} />) },
  // 6 Jaka sees a figure in the doorway (over the shoulder)
  6: { look: night, focus: 7, cam: { from: [-1, 1.9, 6.8], to: [0.8, 1.8, 5.8], lookFrom: [3.6, 1.4, -0.8], fov: 46 },
    Body: B((t) => (
      <Village glow={0.9}>
        <Toon spec={C.jaka} pose={{ eyes: "wide", mouth: "o", armL: "up", armR: "up" }} pos={[1.3, 0, 3.7]} />
        <Toon spec={C.ayah} pose={{ eyes: "dot", mouth: "flat", armL: "down", armR: "down" }} pos={[4, 0, -1.2]} light={0.12} />
      </Village>
    )) },
  // 7 the figure turns around
  7: { look: night, focus: 4.4, cam: { from: [3.5, 1.5, 3.6], to: [3.9, 1.55, 2.6], lookFrom: [4, 1.55, -1.2], fov: 46 },
    Body: B((t) => (
      <Village glow={1.0}>
        <Toon spec={t > 1.5 ? C.ayahHantu : C.ayah} pose={{ eyes: "dot", mouth: "flat" }} pos={[4, 0, -1.2]} yaw={interpolate(t, [0.1, 1.4], [1.5, 0], clamp)} light={0.2} />
      </Village>
    )) },
  // 8 the face: black, empty eyes, too-wide smile
  8: { look: night, focus: 1.8, cam: { from: [4, 1.36, 1.2], to: [4, 1.34, 0.6], lookFrom: [4, 1.3, -1.2], fov: 30 },
    Body: B(() => (
      <Village glow={1.2}>
        <Toon spec={C.ayahHantu} pose={{ eyes: "dot", mouth: "grin" }} pos={[4, 0, -1.2]} light={0.25} />
      </Village>
    )) },
  // 9 Jaka runs
  9: { look: night, focus: 7, cam: { from: [2.4, 1.4, 8.6], to: [-5.6, 1.4, 8.6], lookFrom: [2, 1.2, 3.5], lookTo: [-6, 1.2, 3.5], fov: 50, ease: "linear" },
    Body: B((t, dur) => (
      <Village glow={0.9}>
        <Toon spec={C.jaka} pose={{ walk: 2.4, eyes: "wide", mouth: "o", armL: "up", armR: "up" }} pos={[0, 0, 3.5]} path={{ from: [2, 0, 3.5], to: [-6, 0, 3.5], start: 0, end: dur }} />
      </Village>
    )) },
  // 10 the voice keeps following
  10: { look: night, focus: 9, cam: { from: [-3.6, 1.4, 6.4], to: [-2.8, 1.5, 6.0], lookFrom: [4, 1.3, -0.5], fov: 48 },
    Body: B((t, dur) => (
      <Village glow={1.1} door={0.9}>
        <Toon spec={C.ayahHantu} pose={{ eyes: "dot", mouth: "grin" }} pos={[4, 0, -1.2]} path={{ from: [4, 0, -1.2], to: [2.2, 0, 1.8], start: 0, end: dur }} light={0.2} />
        <Toon spec={C.jaka} pose={{ walk: 2.4, eyes: "wide", mouth: "o", armL: "up", armR: "up" }} pos={[0, 0, 4.4]} path={{ from: [-1, 0, 4.4], to: [-9, 0, 4.4], start: 0, end: dur }} />
      </Village>
    )) },
  // 11 "Jaka... saiki giliranmu manggon kene..."
  11: { look: night, focus: 2.6, cam: { from: [4, 0.9, 1.6], to: [4, 1.05, 0.9], lookFrom: [4, 1.35, -1.6], fov: 40 },
    Body: B(() => (
      <Village glow={1.5} door={1.0}>
        <Toon spec={C.ayahHantu} pose={{ eyes: "dot", mouth: "grin" }} pos={[4, 0, -1.6]} light={0.22} />
      </Village>
    )) },
  // 12 dawn: Jaka found unconscious
  12: { look: dawn, focus: 6, cam: { from: [-4, 1.6, 8], to: [-1.2, 1.5, 7], lookFrom: [0.5, 0.9, 3.6], fov: 46 },
    Body: B(() => (
      <Village day glow={0}>
        <Toon spec={C.jaka} pose={{ sit: true, eyes: "closed", mouth: "flat" }} pos={[0.5, 0, 3.7]} />
        <Toon spec={C.warga1} pose={{ eyes: "wide", mouth: "o", armL: "hips", armR: "hips" }} pos={[-1.2, 0, 4.7]} seed={2} />
        <Toon spec={C.warga2} pose={{ eyes: "sad", mouth: "frown", armL: "cross", armR: "cross" }} pos={[2.2, 0, 4.5]} seed={4} />
      </Village>
    )) },
  // 13 ever since, every Friday night
  13: { look: night, focus: 14, cam: { from: [-12, 3.2, 13], to: [-6.5, 2.7, 9.5], lookFrom: [4, 1.8, -3], fov: 50 },
    Body: B((t) => <Village glow={interpolate(t, [0, 2.4], [0.2, 0.8], clamp)} />) },
  // 14 the cow sound from the barn
  14: { look: night, focus: 6, cam: { from: [4, 1.4, 5.2], to: [4, 1.35, 3.4], lookFrom: [4, 1.2, -1.2], fov: 46 },
    Body: B(() => <Village glow={1.0} door={0.7} cow />) },
  // 15 "Dan kini..."
  15: { look: night, focus: 5, cam: { from: [4, 1.5, 4.2], to: [4, 1.5, 3.0], lookFrom: [4, 1.5, -1.5], fov: 46 },
    Body: B((t) => <Village glow={interpolate(t, [0, 0.8], [0.6, 1.3], clamp)} door={0.8} />) },
  // 16 two voices calling from inside
  16: { look: night, focus: 4.6, cam: { from: [4, 1.55, 4.2], to: [4, 1.55, 2.9], lookFrom: [4, 1.5, -1.2], fov: 44 },
    Body: B((t) => (
      <Village glow={1.4} door={1.0}>
        <Toon spec={C.ayahHantu} pose={{ eyes: "dot", mouth: "grin" }} pos={[3.4, 0, -1.0]} light={0.22} />
        <Toon spec={C.jakaHantu} pose={{ eyes: "dot", mouth: "grin" }} pos={[4.6, 0, -1.2]} seed={3} light={0.22} />
      </Village>
    )) },
};
