// Full 3D rigged character (head, torso, arms, hands, legs, shoes) with the same props as Toon, so scenes can swap it in.
// Stylised, not photoreal: facial features are simple shapes. Outfit follows ToonSpec (plaid shirt, skin, pants, shoe, hair, hat...).
import React, { useMemo, useRef } from "react";
import * as THREE from "three";
import { useFrame } from "@react-three/fiber";
import { useCurrentFrame, useVideoConfig } from "remotion";
import type { ToonSpec, ToonPose } from "./draw";
import type { V3 } from "./Stage";
import { CharGLB } from "./CharGLB";

type Path = { from: V3; to: V3; start?: number; end?: number };
const texCache: Record<string, THREE.Texture> = {};
const plaidTex = (base: string, a: string, b: string) => {
  const key = base + a + b;
  if (texCache[key]) return texCache[key];
  const c = document.createElement("canvas"); c.width = c.height = 256;
  const g = c.getContext("2d")!;
  g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 256; i += 64) {
    g.globalAlpha = 0.9; g.fillStyle = a; g.fillRect(i, 0, 24, 256); g.fillRect(0, i, 256, 24);
    g.globalAlpha = 0.95; g.fillStyle = b; g.fillRect(i + 34, 0, 4, 256); g.fillRect(i + 44, 0, 4, 256); g.fillRect(0, i + 34, 256, 4); g.fillRect(0, i + 44, 256, 4);
  }
  g.globalAlpha = 1;
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 2); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return (texCache[key] = t);
};

// arm poses: [shoulder outward (z), shoulder forward (x, negative = forward), elbow bend (x), elbow inward/outward (z)]
const ARM: Record<string, (t: number) => [number, number, number, number]> = {
  down: () => [0.12, 0, -0.15, 0],
  hips: () => [0.55, 0, -0.1, -1.25],
  wave: (t) => [2.5, 0, -0.2, Math.sin(t * 9) * 0.5],
  point: () => [1.45, 0, -0.1, 0],
  hold: () => [0.3, -0.55, -1.7, 0],
  up: () => [2.75, 0, -0.1, 0],
  cross: () => [0.25, -0.5, -1.9, -0.9],
  shrug: () => [0.9, -0.1, -1.25, 0.6],
  drink: () => [0.3, -0.55, -1.7, 0],
  warm: () => [0.3, -0.55, -1.7, 0],
};

const Mat: React.FC<{ c: string; map?: THREE.Texture; r?: number }> = ({ c, map, r = 0.9 }) => <meshStandardMaterial color={map ? "#ffffff" : c} map={map} roughness={r} metalness={0} />;
const S: React.FC<{ p?: V3; sc?: V3; rad: number; c: string; map?: THREE.Texture; cast?: boolean }> = ({ p = [0, 0, 0], sc = [1, 1, 1], rad, c, map, cast = true }) => (
  <mesh position={p} scale={sc} castShadow={cast}><sphereGeometry args={[rad, 20, 14]} /><Mat c={c} map={map} /></mesh>
);
const Cy: React.FC<{ p?: V3; rot?: V3; r: number; r2?: number; h: number; c: string; map?: THREE.Texture }> = ({ p = [0, 0, 0], rot = [0, 0, 0], r, r2, h, c, map }) => (
  <mesh position={p} rotation={rot} castShadow><cylinderGeometry args={[r2 ?? r, r, h, 14]} /><Mat c={c} map={map} /></mesh>
);
const Bx: React.FC<{ p?: V3; rot?: V3; s: V3; c: string; map?: THREE.Texture; cast?: boolean }> = ({ p = [0, 0, 0], rot = [0, 0, 0], s, c, map, cast = true }) => (
  <mesh position={p} rotation={rot} castShadow={cast}><boxGeometry args={s} /><Mat c={c} map={map} /></mesh>
);
const Arc: React.FC<{ p: V3; r: number; tube: number; flip?: boolean; c: string; rot?: number }> = ({ p, r, tube, flip, c, rot = 0 }) => (
  <mesh position={p} rotation={[0, 0, (flip ? Math.PI : 0) + rot]}><torusGeometry args={[r, tube, 8, 24, Math.PI]} /><meshStandardMaterial color={c} roughness={0.6} /></mesh>
);
const wrap = (a: number) => { while (a > Math.PI) a -= Math.PI * 2; while (a < -Math.PI) a += Math.PI * 2; return a; };

const ToonProc: React.FC<{
  spec: ToonSpec; pose?: Omit<ToonPose, "t">; pos: V3; h?: number; path?: Path; flip?: boolean; seed?: number; yaw?: number; light?: number;
}> = ({ spec, pose = {}, pos, h = 1.75, path, seed = 0, yaw }) => {
  const frame = useCurrentFrame(); const { fps } = useVideoConfig();
  const t = frame / fps + seed * 1.37;
  const grp = useRef<THREE.Group>(null);
  let p = pos, walking = pose.walk ?? 0, dirX = 0, dirZ = 0;
  if (path) {
    const s0 = path.start ?? 0, e0 = path.end ?? s0 + 3; const tt = frame / fps;
    const k = Math.min(1, Math.max(0, (tt - s0) / (e0 - s0)));
    p = [path.from[0] + (path.to[0] - path.from[0]) * k, path.from[1] + (path.to[1] - path.from[1]) * k, path.from[2] + (path.to[2] - path.from[2]) * k];
    walking = k > 0 && k < 1 ? walking || 1 : 0; dirX = path.to[0] - path.from[0]; dirZ = path.to[2] - path.from[2];
  }
  useFrame(({ camera }) => {
    if (!grp.current) return;
    if (yaw !== undefined) { grp.current.rotation.y = yaw; return; }
    const face = Math.atan2(camera.position.x - grp.current.position.x, camera.position.z - grp.current.position.z);
    grp.current.rotation.y = walking && (dirX || dirZ) ? face + 0.55 * wrap(Math.atan2(dirX, dirZ) - face) : face;
  });

  const H = h * (spec.height ?? 1), W = spec.wide ?? 1;
  const skin = spec.skin ?? "#d9a074", ghost = !!spec.ghost;
  const headC = ghost ? "#0c0a10" : skin;
  const coat = spec.coat, plaid = spec.plaid ? plaidTex(spec.coat, spec.plaid[0], spec.plaid[1]) : undefined;
  const pants = spec.pants ?? "#2a2a30", shoe = spec.shoe ?? "#4a3626";
  const sit = !!pose.sit, ph = t * 7 * (walking || 0);
  const shiver = pose.shiver ? Math.sin(t * 60) * 0.012 * H : 0;
  const eyes = pose.eyes ?? "dot", mouth = pose.mouth ?? "smile";
  const hipY = sit ? 0.26 * H : 0.47 * H;
  const bob = walking ? Math.abs(Math.sin(ph)) * 0.015 * H : Math.sin(t * 2) * 0.004 * H;
  const r = 0.105 * H; // head radius
  const blink = (t % 3.2) < 0.12 ? 0.1 : 1;
  const talk = pose.talk ? 0.35 + 0.65 * Math.abs(Math.sin(t * 12)) : 0;
  const look = (pose.look ?? 0) * 0.35;

  const armOf = (s: number, name: string | undefined) => {
    const a = (ARM[name ?? "down"] ?? ARM.down)(t);
    let sx = a[1], sz = a[0];
    if (walking && (name === undefined || name === "down")) sx = Math.sin(ph + (s > 0 ? Math.PI : 0)) * 0.6;
    return { sx, sz: s * sz, ex: a[2], ez: s * a[3] };
  };
  const AL = armOf(-1, pose.armL), AR = armOf(1, pose.armR);
  const leg = (s: number) => {
    if (sit) return { th: -1.5, kn: 1.5 };
    if (!walking) return { th: 0, kn: 0 };
    const q = Math.sin(ph + (s > 0 ? 0 : Math.PI));
    return { th: q * 0.7, kn: Math.max(0, -Math.cos(ph + (s > 0 ? 0 : Math.PI))) * 0.9 };
  };
  const eyeX = 0.38 * r, eyeY = 0.1 * r, eyeZ = 0.9 * r;
  const browRot = eyes === "sad" ? 0.35 : eyes === "angry" ? -0.4 : 0;

  const Arm: React.FC<{ s: number; A: ReturnType<typeof armOf> }> = ({ s, A }) => (
    <group position={[s * (0.09 * W + 0.022) * H, 0.27 * H, 0]} rotation={[A.sx, 0, A.sz]}>
      <S rad={0.036 * H} c={coat} map={plaid} />
      <Cy p={[0, -0.085 * H, 0]} r={0.027 * H} r2={0.031 * H} h={0.17 * H} c={coat} map={plaid} />
      <group position={[0, -0.17 * H, 0]} rotation={[A.ex, 0, A.ez]}>
        <S rad={0.028 * H} c={spec.plaid ? skin : coat} />
        {spec.plaid ? <Cy p={[0, -0.01 * H, 0]} r={0.036 * H} h={0.03 * H} c={coat} map={plaid} /> : null}
        <Cy p={[0, -0.075 * H, 0]} r={0.023 * H} r2={0.026 * H} h={0.15 * H} c={spec.plaid ? skin : coat} />
        <S p={[0, -0.16 * H, 0]} rad={0.033 * H} c={skin} />
      </group>
    </group>
  );
  const Leg: React.FC<{ s: number }> = ({ s }) => {
    const L = leg(s);
    return (
      <group position={[s * 0.05 * W * H, 0, 0]} rotation={[L.th, 0, 0]}>
        <Cy p={[0, -0.11 * H, 0]} r={0.043 * H} r2={0.037 * H} h={0.22 * H} c={pants} />
        <group position={[0, -0.22 * H, 0]} rotation={[L.kn, 0, 0]}>
          <S rad={0.038 * H} c={pants} />
          <Cy p={[0, -0.1 * H, 0]} r={0.035 * H} r2={0.031 * H} h={0.2 * H} c={pants} />
          <group position={[0, -0.2 * H, 0]} rotation={[sit ? -0.1 : 0, 0, 0]}>
            <Bx p={[0, -0.02 * H, 0.03 * H]} s={[0.075 * H, 0.05 * H, 0.15 * H]} c={shoe} />
            <S p={[0, -0.02 * H, 0.1 * H]} sc={[1, 0.8, 1]} rad={0.04 * H} c={shoe} />
          </group>
        </group>
      </group>
    );
  };

  return (
    <group ref={grp} position={p}>
      <group position={[shiver, hipY + bob, 0]}>
        <Leg s={-1} /><Leg s={1} />
        {/* torso */}
        <mesh position={[0, 0.15 * H, 0]} scale={[W, 1, 0.8]} castShadow><capsuleGeometry args={[0.09 * H, 0.16 * H, 8, 18]} /><Mat c={coat} map={plaid} /></mesh>
        {spec.plaid ? (
          <group>
            {[-1, 1].map((s) => <Bx key={s} p={[s * 0.045 * H * W, 0.2 * H, 0.068 * H]} s={[0.055 * H, 0.045 * H, 0.008 * H]} c={coat} map={plaid} cast={false} />)}
            <Bx p={[0, 0.14 * H, 0.0725 * H]} s={[0.016 * H, 0.24 * H, 0.006 * H]} c="#e8e4dc" cast={false} />
            {[0.25, 0.19, 0.13, 0.07].map((y, i) => <S key={i} p={[0, y * H, 0.0775 * H]} rad={0.007 * H} c="#14141a" cast={false} />)}
          </group>
        ) : null}
        {spec.vest && !spec.plaid ? <Bx p={[0, 0.14 * H, 0.069 * H]} s={[0.075 * H * W, 0.24 * H, 0.012 * H]} c={spec.vest} cast={false} /> : null}
        {spec.scarf ? <mesh position={[0, 0.29 * H, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.05 * H, 0.02 * H, 10, 20]} /><Mat c={spec.scarf} /></mesh> : null}
        <Cy p={[0, 0.3 * H, 0]} r={0.032 * H} h={0.05 * H} c={skin} />
        <Arm s={-1} A={AL} /><Arm s={1} A={AR} />
        {/* head */}
        <group position={[0, 0.3 * H + 0.015 * H + r, 0]} rotation={[0, look + Math.sin(t * 0.8) * 0.04, Math.sin(t * 1.1) * 0.02]}>
          <S rad={r} c={headC} />
          {[-1, 1].map((s) => <S key={s} p={[s * 0.98 * r, -0.02 * r, 0]} sc={[0.5, 1, 0.8]} rad={0.2 * r} c={skin} />)}
          {!ghost ? <S p={[0, -0.12 * r, 0.96 * r]} sc={[1, 1, 0.8]} rad={0.12 * r} c={skin} /> : null}
          {/* hair cap, hairline tilted back to show the forehead */}
          {spec.hair && !spec.hat?.match(/cap|top|bowler|helmet|boater|cabbie/) ? (
            <mesh rotation={[-0.55, 0, 0]} castShadow><sphereGeometry args={[r * 1.06, 24, 16, 0, Math.PI * 2, 0, Math.PI * 0.42]} /><Mat c={spec.hair} /></mesh>
          ) : null}
          {spec.hat === "flatcap" ? (
            <group>
              <Cy p={[0, 0.82 * r, 0]} r={r * 1.06} h={0.3 * r} c={spec.hatColor ?? "#3a3030"} />
              <Bx p={[0, 0.7 * r, 0.95 * r]} s={[0.9 * r, 0.07 * r, 0.55 * r]} rot={[0.1, 0, 0]} c={spec.hatColor ?? "#3a3030"} />
              {spec.hair ? <S p={[0, 0.2 * r, -0.1 * r]} sc={[1.05, 0.7, 1.0]} rad={r} c={spec.hair} /> : null}
            </group>
          ) : null}
          {/* eyebrows */}
          {[-1, 1].map((s) => <Bx key={"b" + s} p={[s * eyeX, eyeY + (eyes === "wide" ? 0.52 : 0.4) * r, eyeZ * 0.98]} rot={[0, 0, -s * browRot]} s={[0.3 * r, 0.06 * r, 0.05 * r]} c={ghost ? "#0c0a10" : (spec.hair ?? "#1a1410")} cast={false} />)}
          {/* eyes */}
          {[-1, 1].map((s) => {
            const x = s * eyeX + look * 0.05;
            if (ghost) return <S key={s} p={[x, eyeY, eyeZ]} sc={[0.8, 1.2, 0.4]} rad={0.16 * r} c="#eceaf2" cast={false} />;
            if (eyes === "closed") return <Bx key={s} p={[x, eyeY, eyeZ]} s={[0.3 * r, 0.04 * r, 0.04 * r]} c="#1a1410" cast={false} />;
            if (eyes === "happy") return <Arc key={s} p={[x, eyeY - 0.05 * r, eyeZ]} r={0.15 * r} tube={0.035 * r} c="#1a1410" />;
            if (eyes === "dot") return <S key={s} p={[x, eyeY, eyeZ + 0.02 * r]} sc={[1, blink, 0.5]} rad={0.1 * r} c="#1a1410" cast={false} />;
            const sy = (eyes === "half" ? 0.5 : 1) * blink;
            return (
              <group key={s}>
                <S p={[x, eyeY, eyeZ]} sc={[1, sy, 0.45]} rad={0.19 * r} c="#fbfaf6" cast={false} />
                <S p={[x + look * 0.06, eyeY, eyeZ + 0.06 * r]} sc={[1, sy, 0.5]} rad={0.09 * r} c="#1a1410" cast={false} />
              </group>
            );
          })}
          {/* mouth */}
          {ghost ? (
            <group position={[0, -0.12 * r, 0.9 * r]}>
              <Arc p={[0, 0, 0]} r={0.62 * r} tube={0.09 * r} flip c="#f1eee6" />
              <Arc p={[0, 0.02 * r, -0.01 * r]} r={0.62 * r} tube={0.13 * r} flip c="#0c0a10" />
              <Arc p={[0, 0, 0.012 * r]} r={0.6 * r} tube={0.06 * r} flip c="#f6f2ea" />
            </group>
          ) : talk > 0 ? (
            <S p={[0, -0.42 * r, 0.9 * r]} sc={[1, talk, 0.4]} rad={0.2 * r} c="#3a1414" cast={false} />
          ) : mouth === "smile" ? <Arc p={[0, -0.3 * r, 0.92 * r]} r={0.26 * r} tube={0.035 * r} flip c="#5a2a24" />
            : mouth === "grin" ? (
              <group position={[0, -0.3 * r, 0.9 * r]}>
                <mesh rotation={[0, 0, Math.PI]}><circleGeometry args={[0.32 * r, 20, 0, Math.PI]} /><meshStandardMaterial color="#f6f2ea" roughness={0.6} side={THREE.DoubleSide} /></mesh>
                <Arc p={[0, 0, 0.01 * r]} r={0.32 * r} tube={0.04 * r} flip c="#5a2a24" />
              </group>
            ) : mouth === "o" ? <S p={[0, -0.45 * r, 0.9 * r]} sc={[1, 1.2, 0.4]} rad={0.1 * r} c="#3a1414" cast={false} />
              : mouth === "open" ? <S p={[0, -0.45 * r, 0.9 * r]} sc={[1.2, 1.4, 0.4]} rad={0.16 * r} c="#3a1414" cast={false} />
                : mouth === "frown" ? <Arc p={[0, -0.55 * r, 0.92 * r]} r={0.22 * r} tube={0.035 * r} c="#5a2a24" />
                  : mouth === "wavy" ? <Bx p={[0, -0.45 * r, 0.93 * r]} rot={[0, 0, Math.sin(t * 8) * 0.15]} s={[0.4 * r, 0.04 * r, 0.04 * r]} c="#5a2a24" cast={false} />
                    : <Bx p={[0, -0.45 * r, 0.93 * r]} s={[0.34 * r, 0.045 * r, 0.04 * r]} c="#5a2a24" cast={false} />}
          {spec.moustache ? <Bx p={[0, -0.24 * r, 0.93 * r]} s={[0.55 * r, 0.1 * r, 0.08 * r]} c={spec.hair ?? "#2a2a2a"} cast={false} /> : null}
          {spec.beard ? <S p={[0, -0.62 * r, 0.6 * r]} sc={[1, 0.8, 0.7]} rad={0.55 * r} c={spec.hair ?? "#2a2a2a"} /> : null}
          {spec.glasses ? (
            <group>
              {[-1, 1].map((s) => <mesh key={s} position={[s * eyeX, eyeY, eyeZ + 0.03 * r]}><torusGeometry args={[0.24 * r, 0.025 * r, 8, 20]} /><meshStandardMaterial color="#1a1a20" roughness={0.5} /></mesh>)}
              <Bx p={[0, eyeY, eyeZ + 0.03 * r]} s={[0.2 * r, 0.03 * r, 0.03 * r]} c="#1a1a20" cast={false} />
            </group>
          ) : null}
        </group>
      </group>
    </group>
  );
};

type Props = React.ComponentProps<typeof ToonProc>;
// Main character (plaid spec): realistic rigged model for calm shots (standing, walking, gentle arm poses);
// extreme motion (arms up, sitting, shivering, ghost) falls back to the procedural 3D puppet in the same outfit.
const CALM = ["down", "hips", "hold", "cross", "point"];
const calm = (a?: string) => !a || CALM.includes(a);
export const Toon3D: React.FC<Props> = (props) => {
  const po = props.pose ?? {};
  const real = !!props.spec.plaid && !props.spec.ghost && !po.sit && !po.shiver && calm(po.armL) && calm(po.armR);
  return real ? <CharGLB {...props} /> : <ToonProc {...props} />;
};
