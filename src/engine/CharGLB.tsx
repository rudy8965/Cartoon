// Realistic main character: rigged GLB (assets from public/models/karakter_utama.glb), animated with simple bone rotations.
import React, { useEffect, useRef, useState } from "react";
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
let loading: Promise<THREE.Group> | null = null;
const loadModel = () => (loading ??= new Promise<THREE.Group>((ok, bad) => new GLTFLoader().load(staticFile("models/karakter_utama.glb"), (g) => ok(g.scene), undefined, bad)));
const wrap = (a: number) => { while (a > Math.PI) a -= Math.PI * 2; while (a < -Math.PI) a += Math.PI * 2; return a; };
type Path = { from: V3; to: V3; start?: number; end?: number };

// arm poses: [shoulder outward, shoulder forward (negative = forward), elbow bend, elbow side]
const ARM: Record<string, (t: number) => [number, number, number, number]> = {
  down: () => [0, 0, 0, 0],
  hips: () => [0.35, 0.0, -0.2, -0.9],
  wave: (t) => [2.4, 0, -0.2, Math.sin(t * 9) * 0.5],
  point: () => [1.4, 0, -0.1, 0],
  hold: () => [0.2, -0.5, -1.4, 0],
  up: () => [2.7, 0, -0.1, 0],
  cross: () => [0.15, -0.45, -1.7, -0.8],
  shrug: () => [0.6, -0.1, -1.0, 0.5],
  drink: () => [0.2, -0.5, -1.4, 0],
  warm: () => [0.2, -0.5, -1.4, 0],
};

export const CharGLB: React.FC<{ spec: ToonSpec; pose?: Omit<ToonPose, "t">; pos: V3; h?: number; path?: Path; seed?: number; yaw?: number; light?: number; flip?: boolean }> = ({ spec, pose = {}, pos, h = 1.75, path, seed = 0, yaw }) => {
  const frame = useCurrentFrame(); const { fps } = useVideoConfig();
  const t = frame / fps + seed * 1.37;
  const [handle] = useState(() => delayRender("karakter_utama.glb", { timeoutInMilliseconds: 180000 }));
  const [model, setModel] = useState<THREE.Object3D | null>(null);
  const [err, setErr] = useState<string>("");
  const grp = useRef<THREE.Group>(null);
  const bones = useRef<Record<string, THREE.Object3D>>({});
  const rest = useRef<Record<string, THREE.Vector3>>({});
  const target = useRef<{ rot: Record<string, [number, number, number]>; hipsDy: number; face?: number; dirX: number; dirZ: number; walking: boolean }>({ rot: {}, hipsDy: 0, dirX: 0, dirZ: 0, walking: false });

  useEffect(() => {
    let alive = true;
    loadModel().then((scene) => {
      if (!alive) return;
      const c = skClone(scene) as THREE.Object3D;
      c.traverse((o: any) => {
        if (o.isBone) { bones.current[o.name] = o; rest.current[o.name] = o.position.clone(); }
        if (o.isMesh || o.isSkinnedMesh) {
          o.frustumCulled = false; o.castShadow = true; o.receiveShadow = true; o.layers.set(LAYER_CHAR);
          const m = (o.material as THREE.MeshStandardMaterial).clone();
          m.side = THREE.FrontSide; if (spec.ghost) { m.color = new THREE.Color("#15151c"); (m as any).map = null; m.roughness = 0.9; }
          o.material = m;
        }
      });
      setModel(c);
    }).catch((e) => { console.error("GLB gagal:", e); setErr(String((e && (e.message || e.type)) || e).slice(0, 40)); });
    return () => { alive = false; };
  }, []);

  // lepas penahan render hanya setelah model benar-benar masuk scene (dan satu frame sempat digambar)
  useEffect(() => { if (!model && !err) return; const id = setTimeout(() => continueRender(handle), 250); return () => clearTimeout(id); }, [model, err]);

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
  rot.Spine = [Math.sin(t * 1.6) * 0.012 + (pose.shiver ? Math.sin(t * 60) * 0.01 : 0), walking ? Math.sin(ph) * 0.08 : 0, 0];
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
    <group ref={grp} position={p} scale={S}>
      {model ? <primitive object={model} /> : null}
      {err ? <Sign lines={["GLB ERR", err]} pos={[0, 0.6, 0]} w={1.0} h={0.5} bg="#800" fg="#fff" /> : null}
      {!model && !err ? <mesh position={[0, 0.6, 0]}><boxGeometry args={[0.2, 1.2, 0.2]} /><meshBasicMaterial color="#ff00ff" /></mesh> : null}
    </group>
  );
};
