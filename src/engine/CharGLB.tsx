// Realistic main character: rigged GLB (assets from public/models/karakter_utama.glb), animated with simple bone rotations.
import React, { useEffect, useMemo, useRef, useState } from "react";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { clone as skClone } from "three/examples/jsm/utils/SkeletonUtils.js";
import { useFrame } from "@react-three/fiber";
import { continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import type { ToonSpec, ToonPose } from "./draw";
import type { V3 } from "./Stage";
import { LAYER_CHAR } from "./Stage";
import { Sign } from "./kit";

const MODEL_H = 1.165;
// Load model + recoloured texture variants once at import and hold the render until all are ready.
let GLB: THREE.Object3D | null = null; let GLB_ERR = ""; let READY = false;
const VARS: Record<number, THREE.Texture> = {};
const listeners = new Set<() => void>();
if (typeof window !== "undefined") {
  const gh = delayRender("karakter_utama.glb", { timeoutInMilliseconds: 180000 });
  let pending = 1 + 5;
  const done = () => { if (--pending === 0) { READY = true; listeners.forEach((f) => f()); setTimeout(() => continueRender(gh), 500); } };
  new GLTFLoader().load(staticFile("models/karakter_utama.glb"), (g) => { GLB = g.scene; done(); }, undefined,
    (e: any) => { GLB_ERR = String((e && (e.message || e.type)) || e).slice(0, 40); console.error("GLB gagal:", e); done(); });
  for (let k = 1; k <= 5; k++) new THREE.TextureLoader().load(staticFile(`models/tex/v${k}.jpg`), (t) => { t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; VARS[k] = t; done(); }, undefined, () => done());
}
const wrap = (a: number) => { while (a > Math.PI) a -= Math.PI * 2; while (a < -Math.PI) a += Math.PI * 2; return a; };
type Path = { from: V3; to: V3; start?: number; end?: number };

// arm poses: [shoulder outward, shoulder forward (negative = forward), elbow bend, elbow side]
const ARM: Record<string, (t: number) => [number, number, number, number]> = {
  down: () => [0, 0, 0, 0],
  hips: () => [0.35, 0.0, -0.2, -0.9],
  wave: (t) => [0.4, -0.5, -1.5, Math.sin(t * 9) * 0.35],
  point: () => [0.5, -0.7, -0.3, 0],
  hold: () => [0.2, -0.5, -1.4, 0],
  up: () => [0.45, -0.6, -1.7, 0],
  cross: () => [0.15, -0.45, -1.7, -0.8],
  shrug: () => [0.5, -0.1, -1.0, 0.4],
  drink: () => [0.2, -0.5, -1.4, 0],
  warm: () => [0.2, -0.5, -1.4, 0],
};

export const CharGLB: React.FC<{ spec: ToonSpec; pose?: Omit<ToonPose, "t">; pos: V3; h?: number; path?: Path; seed?: number; yaw?: number; light?: number; flip?: boolean }> = ({ spec, pose = {}, pos, h = 1.75, path, seed = 0, yaw }) => {
  const frame = useCurrentFrame(); const { fps } = useVideoConfig();
  const t = frame / fps + seed * 1.37;
  const grp = useRef<THREE.Group>(null);
  const bones = useRef<Record<string, THREE.Object3D>>({});
  const rest = useRef<Record<string, THREE.Vector3>>({});
  const target = useRef<{ rot: Record<string, [number, number, number]>; hipsDy: number; face?: number; dirX: number; dirZ: number; walking: boolean }>({ rot: {}, hipsDy: 0, dirX: 0, dirZ: 0, walking: false });
  const err = GLB_ERR;
  const [rev, setRev] = useState(READY ? 1 : 0);
  useEffect(() => { if (READY) { setRev((r) => r + 1); return; } const f = () => setRev((r) => r + 1); listeners.add(f); return () => { listeners.delete(f); }; }, []);
  const model = useMemo(() => {
    if (!GLB || !READY) return null;
    const c = skClone(GLB) as THREE.Object3D;
    const variant = spec.variant ?? 0;
    c.traverse((o: any) => {
      if (o.isBone) { bones.current[o.name] = o; rest.current[o.name] = o.position.clone(); }
      if (o.isMesh || o.isSkinnedMesh) {
        o.frustumCulled = false; o.castShadow = true; o.receiveShadow = true; o.layers.set(LAYER_CHAR);
        const m = (o.material as THREE.MeshStandardMaterial).clone();
        if (variant > 0 && VARS[variant]) m.map = VARS[variant];
        if (spec.ghost) { m.color = new THREE.Color("#0d0d12"); (m as any).map = null; m.roughness = 0.95; (m as any).normalMap = null; }
        o.material = m;
      }
    });
    const head = bones.current.Head;
    if (head) {
      const add = (o: THREE.Object3D) => { o.layers.set(LAYER_CHAR); head.add(o); return o; };
      const mat = (c: string) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.85 });
      const hairC = spec.hair ?? "#2a2a2a";
      if (spec.hat === "flatcap") {
        const hc = mat(spec.hatColor ?? "#3a3030");
        const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.066, 0.07, 0.035, 20), hc); cap.position.set(0, 0.14, -0.004); add(cap);
        const brim = new THREE.Mesh(new THREE.BoxGeometry(0.085, 0.008, 0.05), hc); brim.position.set(0, 0.125, 0.07); brim.rotation.x = 0.12; add(brim);
      }
      if (spec.moustache) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.012, 0.02), mat(hairC)); m.position.set(0, 0.027, 0.075); add(m); }
      if (spec.beard) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.05, 14, 10), mat(hairC)); b.scale.set(1.05, 0.9, 0.7); b.position.set(0, -0.012, 0.05); add(b); }
      if (spec.glasses) { for (const sx of [-1, 1]) { const g = new THREE.Mesh(new THREE.TorusGeometry(0.02, 0.003, 8, 18), mat("#1a1a20")); g.position.set(sx * 0.028, 0.062, 0.078); add(g); } const br = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.003, 0.003), mat("#1a1a20")); br.position.set(0, 0.062, 0.078); add(br); }
      if (spec.ghost) {
        const wh = new THREE.MeshBasicMaterial({ color: "#eceaf2" });
        for (const sx of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.013, 12, 10), wh); e.scale.set(0.8, 1.3, 0.4); e.position.set(sx * 0.027, 0.062, 0.078); add(e); }
        const sm = new THREE.Mesh(new THREE.TorusGeometry(0.04, 0.006, 8, 24, Math.PI), wh); sm.rotation.z = Math.PI; sm.position.set(0, 0.02, 0.078); add(sm);
      }
    }
    return c;
  }, [rev]);

  let p = pos, walking = pose.walk ?? 0, dirX = 0, dirZ = 0;
  if (path) {
    const s0 = path.start ?? 0, e0 = path.end ?? s0 + 3; const tt = frame / fps;
    const k = Math.min(1, Math.max(0, (tt - s0) / (e0 - s0)));
    p = [path.from[0] + (path.to[0] - path.from[0]) * k, path.from[1] + (path.to[1] - path.from[1]) * k, path.from[2] + (path.to[2] - path.from[2]) * k];
    walking = k > 0 && k < 1 ? walking || 1 : 0; dirX = path.to[0] - path.from[0]; dirZ = path.to[2] - path.from[2];
  }
  const sit = !!pose.sit, ph = t * 7 * (walking || 0);
  const rot: Record<string, [number, number, number]> = {};
  const armOf = (s: number, name: string | undefined) => {
    const a = (ARM[name ?? "down"] ?? ARM.down)(t);
    let sx = a[1]; if (walking && (name === undefined || name === "down")) sx = Math.sin(ph + (s > 0 ? Math.PI : 0)) * 0.45;
    return { ar: [sx, 0, s * a[0]] as [number, number, number], fr: [a[2], 0, s * a[3]] as [number, number, number] };
  };
  const R = armOf(1, pose.armR), L = armOf(-1, pose.armL);
  rot.ArmR = R.ar; rot.ForeArmR = R.fr; rot.ArmL = L.ar; rot.ForeArmL = L.fr;
  const leg = (s: number) => {
    if (sit) return { up: -1.5, kn: 1.5, ft: 0 };
    if (!walking) return { up: 0, kn: 0, ft: 0 };
    const q = Math.sin(ph + (s > 0 ? 0 : Math.PI)); return { up: q * 0.5, kn: Math.max(0, -Math.cos(ph + (s > 0 ? 0 : Math.PI))) * 0.8, ft: -q * 0.2 };
  };
  const LR = leg(1), LL = leg(-1);
  rot.UpLegR = [LR.up, 0, 0]; rot.LegR = [LR.kn, 0, 0]; rot.FootR = [LR.ft + (sit ? -0.1 : 0), 0, 0];
  rot.UpLegL = [LL.up, 0, 0]; rot.LegL = [LL.kn, 0, 0]; rot.FootL = [LL.ft + (sit ? -0.1 : 0), 0, 0];
  const talk = pose.talk ? Math.sin(t * 8) * 0.04 : 0, look = (pose.look ?? 0) * 0.4;
  rot.Head = [talk + (pose.eyes === "sad" ? 0.12 : 0), look + Math.sin(t * 0.7) * 0.04, Math.sin(t * 1.1) * 0.02];
  rot.Spine = [Math.sin(t * 1.6) * 0.012 + (pose.shiver ? Math.sin(t * 60) * 0.03 : 0), walking ? Math.sin(ph) * 0.08 : 0, 0];
  const hipsDy = (sit ? -0.255 : 0) + (walking ? Math.abs(Math.sin(ph)) * 0.015 : Math.sin(t * 2) * 0.003);
  target.current = { rot, hipsDy, dirX, dirZ, walking: !!walking };

  const H = h * (spec.height ?? 1), S = H / MODEL_H;
  useFrame(({ camera }) => {
    const T = target.current;
    for (const [name, r] of Object.entries(T.rot)) { const b = bones.current[name]; if (b) b.rotation.set(r[0], r[1], r[2]); }
    const hb = bones.current.Hips, hr = rest.current.Hips; if (hb && hr) hb.position.set(hr.x, hr.y + T.hipsDy, hr.z);
    if (!grp.current) return;
    if (yaw !== undefined) { grp.current.rotation.y = yaw; return; }
    const face = Math.atan2(camera.position.x - grp.current.position.x, camera.position.z - grp.current.position.z);
    grp.current.rotation.y = T.walking && (T.dirX || T.dirZ) ? face + 0.5 * wrap(Math.atan2(T.dirX, T.dirZ) - face) : face;
  });
  return (
    <group ref={grp} position={p} scale={[S * (spec.wide ?? 1), S, S]}>
      {model ? <primitive object={model} /> : null}
      {err ? <Sign lines={["GLB ERR", err]} pos={[0, 0.6, 0]} w={1.0} h={0.5} bg="#800" fg="#fff" /> : null}
      
    </group>
  );
};
