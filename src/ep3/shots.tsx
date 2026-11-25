// Episode 3 (Eksperimen Milgram) shot list: one entry per voice line (episodes/ep3/shots.json).
import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import type { CamKeys, Look } from "../engine/Stage";
import { Toon3D as Toon } from "../engine/Char3D";
import { Sign } from "../engine/kit";
import { Lab, Crowd, labLook } from "./sets";
import { C } from "./cast";

export type Shot = { look: Look; cam: CamKeys; focus: number; Body: React.FC<{ dur: number }> };
const useT = () => { const f = useCurrentFrame(); const { fps } = useVideoConfig(); return f / fps; };
// fn gets t and dur in SECONDS (Stage passes dur in frames)
const B = (fn: (t: number, dur: number) => React.ReactNode): React.FC<{ dur: number }> => ({ dur }) => { const t = useT(); const { fps } = useVideoConfig(); return <>{fn(t, dur / fps)}</>; };
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

const lab = labLook(1);
const dark = labLook(0.3);
const T: [number, number, number] = [0.2, 0.1, 0.8];   // teacher (in front of the window, clear of the desk)
const E: [number, number, number] = [1.0, 0, -0.6];    // experimenter

export const SHOTS: Record<number, Shot> = {
  1: { look: dark, focus: 4.6, cam: { from: [-2.4, 1.9, 5.2], to: [-2.4, 1.65, 3.8], lookFrom: [-2.4, 1.4, -0.6], fov: 44 },
    Body: B((t) => <Lab dim={0.45} level={0} lever={interpolate(t, [1, 2.5], [0, 0.35], cl)} />) },
  2: { look: lab, focus: 3.4, cam: { from: [1.0, 0.7, 2.8], to: [1.0, 0.9, 2.1], lookFrom: [1.0, 1.6, -0.6], fov: 46 },
    Body: B(() => <Lab><Toon spec={C.peneliti} pose={{ eyes: "half", mouth: "flat", armL: "cross", armR: "cross" }} pos={E} /></Lab>) },
  3: { look: lab, focus: 2.8, cam: { from: [0.2, 1.4, 3.0], to: [0.2, 1.4, 2.2], lookFrom: [0.2, 1.25, 0.8], fov: 34 },
    Body: B(() => <Lab><Toon spec={C.peserta} pose={{ eyes: "wide", mouth: "o", look: 1 }} pos={T} /></Lab>) },
  4: { look: lab, focus: 5.6, cam: { from: [0.2, 1.9, 4.6], to: [0.2, 1.9, 3.6], lookFrom: [0.2, 2.3, -2.4], fov: 46 },
    Body: B(() => (
      <Lab>
        <Sign lines={["STANLEY", "MILGRAM", "1961"]} pos={[0.2, 3.6, -2.4]} w={2.8} h={1.7} bg="#1f2a33" fg="#e8e2cc" />
        <Toon spec={C.psikolog} pose={{ eyes: "dot", mouth: "smile", armR: "hold" }} pos={[0.2, 0, -0.6]} />
      </Lab>
    )) },
  5: { look: lab, focus: 5.6, cam: { from: [0.2, 1.9, 4.8], to: [0.2, 1.8, 3.9], lookFrom: [0.2, 2.2, -2.4], fov: 46 },
    Body: B(() => (
      <Lab>
        <Sign lines={["PEMBELAJARAN", "& MEMORI"]} pos={[0.2, 3.5, -2.4]} w={3.2} h={1.4} bg="#2a3a2c" fg="#e8e2cc" />
        <Toon spec={C.orang1} pose={{ eyes: "dot", mouth: "smile" }} pos={[-0.7, 0, -0.2]} seed={1} />
        <Toon spec={C.peserta} pose={{ eyes: "dot", mouth: "flat" }} pos={[0.3, 0, -0.1]} seed={2} />
        <Toon spec={C.orang3} pose={{ eyes: "dot", mouth: "smile" }} pos={[1.3, 0, -0.2]} seed={3} />
      </Lab>
    )) },
  6: { look: lab, focus: 5, cam: { from: [0.0, 1.5, 5.2], to: [0.2, 1.5, 4.4], lookFrom: [0.2, 1.2, -3], fov: 44 },
    Body: B(() => (
      <Lab>
        <Toon spec={C.aktor} pose={{ sit: true, eyes: "dot", mouth: "flat" }} pos={[0.4, 0.14, -4.2]} />
        <Toon spec={C.peserta} pose={{ eyes: "dot", mouth: "flat", armR: "hold" }} pos={[-0.6, 0.1, 0.8]} />
      </Lab>
    )) },
  7: { look: lab, focus: 6.4, cam: { from: [0.4, 1.35, 2.4], to: [0.4, 1.35, 1.6], lookFrom: [0.4, 1.3, -4.2], fov: 34 },
    Body: B(() => (
      <Lab>
        <Sign lines={["AKTOR"]} pos={[0.4, 2.3, -6.2]} w={1.8} h={0.7} bg="#3a2a1c" fg="#f1e3b0" />
        <Toon spec={C.aktor} pose={{ sit: true, eyes: "happy", mouth: "grin", armR: "wave" }} pos={[0.4, 0.14, -4.2]} />
      </Lab>
    )) },
  8: { look: lab, focus: 4.8, cam: { from: [-2.4, 1.7, 4.8], to: [-2.4, 1.6, 4.0], lookFrom: [-2.4, 1.4, -0.6], fov: 44 },
    Body: B((t) => <Lab level={Math.round(interpolate(t, [0, 3], [2, 9], cl))} lever={interpolate(t, [0.5, 1.2, 1.6], [0, 0.8, 0], cl)} />) },
  9: { look: lab, focus: 4.2, cam: { from: [-3.0, 1.6, 4.2], to: [-2.8, 1.55, 3.6], lookFrom: [-3.0, 1.4, -0.6], fov: 44 },
    Body: B((t) => <Lab level={Math.round(interpolate(t, [0, 1.1], [1, 3], cl))}><Sign lines={["15 VOLT"]} pos={[-3.0, 2.7, -0.2]} w={1.6} h={0.5} bg="#1f3a26" fg="#d8f0c8" /></Lab>) },
  10: { look: lab, focus: 4.4, cam: { from: [-1.8, 1.6, 4.4], to: [-2.2, 1.55, 3.8], lookFrom: [-2.4, 1.4, -0.6], fov: 44 },
    Body: B((t) => <Lab level={Math.round(interpolate(t, [0, 2.2], [3, 30], cl))}><Sign lines={["450 VOLT"]} pos={[-2.4, 2.7, -0.2]} w={1.7} h={0.5} bg="#5a1a1a" fg="#ffe0d0" /></Lab>) },
  11: { look: lab, focus: 6.6, cam: { from: [0.4, 1.35, 2.4], to: [0.4, 1.35, 1.6], lookFrom: [0.4, 1.3, -4.2], fov: 34 },
    Body: B((t) => <Lab level={24}><Toon spec={C.aktor} pose={{ sit: true, eyes: "sad", mouth: "open", armL: "up", armR: "up", shiver: true }} pos={[0.4 + Math.sin(t * 40) * 0.02, 0.14, -4.2]} /></Lab>) },
  12: { look: lab, focus: 6.6, cam: { from: [0.4, 1.35, 2.2], to: [0.4, 1.35, 1.5], lookFrom: [0.4, 1.3, -4.2], fov: 34 },
    Body: B(() => <Lab level={26}><Toon spec={C.aktor} pose={{ sit: true, eyes: "sad", mouth: "o", armR: "wave", armL: "up" }} pos={[0.4, 0.14, -4.2]} /></Lab>) },
  13: { look: lab, focus: 6.6, cam: { from: [0.4, 1.35, 2.2], to: [0.4, 1.35, 1.5], lookFrom: [0.4, 1.3, -4.2], fov: 34 },
    Body: B(() => (
      <Lab level={27}>
        <Sign lines={["MASALAH", "JANTUNG"]} pos={[-1.6, 3.2, -6.2]} w={2.0} h={0.9} bg="#4a1c1c" fg="#f5dcd0" />
        <Toon spec={C.aktor} pose={{ sit: true, eyes: "sad", mouth: "wavy", armL: "hold", armR: "up" }} pos={[0.4, 0.14, -4.2]} />
      </Lab>
    )) },
  14: { look: lab, focus: 3.6, cam: { from: [0.6, 1.6, 3.8], to: [0.6, 1.6, 3.0], lookFrom: [0.6, 1.3, -0.2], fov: 42 },
    Body: B(() => <Lab level={27}><Toon spec={C.peneliti} pose={{ eyes: "half", mouth: "flat", armL: "cross", armR: "cross" }} pos={[1.1, 0, -0.6]} /><Toon spec={C.peserta} pose={{ eyes: "wide", mouth: "o", look: 1 }} pos={[0.3, 0.1, 0.5]} /></Lab>) },
  15: { look: lab, focus: 3, cam: { from: [1.0, 1.5, 2.0], to: [1.0, 1.55, 1.3], lookFrom: [1.0, 1.4, -0.6], fov: 32 },
    Body: B(() => <Lab level={27}><Toon spec={C.peneliti} pose={{ eyes: "half", talk: true, armL: "cross", armR: "cross" }} pos={E} /></Lab>) },
  16: { look: dark, focus: 3.4, cam: { from: [-2.4, 1.5, 3.4], to: [-2.4, 1.5, 2.6], lookFrom: [-2.4, 1.4, -0.6], fov: 40 },
    Body: B((t) => <Lab dim={0.5} level={28} lever={interpolate(t, [0.4, 1.6], [0, 0.9], cl)} />) },
  17: { look: lab, focus: 9, cam: { from: [-0.7, 5.2, 7.4], to: [-0.7, 4.4, 6.2], lookFrom: [-0.7, 2.2, 0.0], fov: 50 },
    Body: B((t) => (
      <Lab chair={false} gen={false}>
        <Sign lines={["65%", "450 VOLT"]} pos={[-0.7, 3.6, -2.4]} w={3.2} h={1.6} bg="#4a1c1c" fg="#ffe6d6" />
        <group position={[0, 0, 1.6]}><Crowd t={t} hi={13} /></group>
      </Lab>
    )) },
  18: { look: lab, focus: 2.4, cam: { from: [0.2, 1.4, 2.8], to: [0.2, 1.35, 2.1], lookFrom: [0.2, 1.25, 0.8], fov: 32 },
    Body: B(() => <Lab><Toon spec={C.peserta} pose={{ eyes: "dot", mouth: "smile" }} pos={T} /></Lab>) },
  19: { look: lab, focus: 5, cam: { from: [-2.0, 1.4, 4.8], to: [1.2, 1.4, 4.8], lookFrom: [-1.8, 1.1, 1.0], lookTo: [1.4, 1.1, 1.0], fov: 46, ease: "linear" },
    Body: B(() => (
      <Lab chair={false}>
        <Toon spec={C.orang1} pose={{ eyes: "dot", mouth: "smile" }} pos={[-2.4, 0, 1.0]} seed={1} />
        <Toon spec={C.orang2} pose={{ eyes: "dot", mouth: "flat" }} pos={[-1.0, 0, 1.0]} seed={2} />
        <Toon spec={C.orang3} pose={{ eyes: "happy", mouth: "smile" }} pos={[0.4, 0, 1.0]} seed={3} />
        <Toon spec={C.peserta} pose={{ eyes: "dot", mouth: "flat" }} pos={[1.8, 0, 1.0]} seed={4} />
      </Lab>
    )) },
  20: { look: lab, focus: 2.8, cam: { from: [0.2, 1.3, 3.0], to: [0.2, 1.3, 2.4], lookFrom: [0.2, 1.25, 0.8], fov: 34 },
    Body: B(() => <Lab><Toon spec={C.peserta} pose={{ eyes: "wide", mouth: "wavy", shiver: true, armL: "up", armR: "up" }} pos={T} /></Lab>) },
  21: { look: lab, focus: 3, cam: { from: [0.5, 0.9, 4.0], to: [0.5, 1.1, 3.4], lookFrom: [0.6, 1.5, 1.4], fov: 44 },
    Body: B(() => (
      <Lab>
        <Toon spec={C.peserta} pose={{ eyes: "sad", mouth: "flat" }} pos={[-0.1, 0.1, -1.0]} h={1.4} />
        <Toon spec={C.peneliti} pose={{ eyes: "half", mouth: "flat", armL: "cross", armR: "cross" }} pos={[0.9, 0, 1.4]} />
      </Lab>
    )) },
  22: { look: lab, focus: 3.6, cam: { from: [0.5, 1.5, 5.2], to: [0.5, 1.5, 4.4], lookFrom: [0.5, 1.3, 0.5], fov: 44 },
    Body: B(() => (
      <Lab level={29}>
        <Toon spec={C.peneliti} pose={{ eyes: "half", mouth: "flat", armR: "point", armL: "cross" }} pos={[0.0, 0, 0.3]} />
        <Toon spec={C.peserta} pose={{ eyes: "sad", mouth: "o", armL: "shrug", armR: "shrug" }} pos={[1.0, 0.1, 0.8]} />
      </Lab>
    )) },
  23: { look: dark, focus: 3.0, cam: { from: [-1.3, 1.6, 3.8], to: [-1.3, 1.55, 3.1], lookFrom: [-1.3, 1.3, 0.0], fov: 46 },
    Body: B((t) => <Lab dim={0.6} level={30} lever={interpolate(t, [1, 3.5], [0, 0.5], cl)}><Toon spec={C.peserta} pose={{ eyes: "sad", mouth: "frown", armR: "hold" }} pos={[-1.1, 0.1, 0.9]} /></Lab>) },
  24: { look: dark, focus: 6, cam: { from: [-2.4, 2.2, 6.0], to: [-2.4, 1.8, 4.4], lookFrom: [-2.4, 1.2, -0.6], fov: 44 },
    Body: B(() => <Lab dim={0.4} level={30} />) },
  25: { look: dark, focus: 2.8, cam: { from: [-2.4, 1.5, 2.6], to: [-2.4, 1.5, 2.3], lookFrom: [-2.4, 1.4, -0.6], fov: 40 },
    Body: B(() => <Lab dim={0.3} level={30} lever={0.9} />) },
  26: { look: dark, focus: 3.2, cam: { from: [0.2, 1.4, 3.0], to: [0.2, 1.7, 5.4], lookFrom: [0.2, 1.2, 0.8], fov: 40 },
    Body: B((t, dur) => <Lab dim={interpolate(t, [0, dur], [0.7, 0.12], cl)}><Toon spec={C.peserta} pose={{ eyes: "sad", mouth: "flat" }} pos={T} light={0.25} /></Lab>) },
};
