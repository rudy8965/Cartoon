// Episode 2 sets: a Javanese village at night, the old barn "Kandang Bubrah", dawn on the road.
import React from "react";
import { Box, Cyl, Ground, Roof, Window, Lamp, Sign } from "../engine/kit";
import { painted, planks, sky } from "../engine/tex";
import { useCurrentFrame } from "remotion";
import { LAYER_FX } from "../engine/Stage";
import type { Look, V3 } from "../engine/Stage";

export const nightLook = (): Look => ({
  sky: sky("#04061a", "#0f1840", "#2a3a78", "#1a2450", true),
  fog: "#1a2350", fogNear: 14, fogFar: 70,
  sun: { pos: [-14, 22, 10], color: "#9db4ff", intensity: 1.35, shadow: 22 },
  hemi: { sky: "#5668c8", ground: "#2a1a4a", intensity: 0.6 },
  ambient: 0.1, exposure: 1.15, aperture: 0.45, warm: "#ff9a4a", cool: "#3a3ac8", vignette: 0.7, saturation: 1.1,
});
export const dawnLook = (): Look => ({
  sky: sky("#5a6aa8", "#e89a8a", "#ffd7a0", "#ffe6c8"),
  fog: "#e8b89a", fogNear: 20, fogFar: 90,
  sun: { pos: [18, 8, -6], color: "#ffb47a", intensity: 2.6, shadow: 24 },
  hemi: { sky: "#9ab0ff", ground: "#7a4a6a", intensity: 0.9 },
  ambient: 0.1, exposure: 1.05, aperture: 0.4, warm: "#ffb070", cool: "#5a3fc8", vignette: 0.5, saturation: 1.15,
});

const Tree: React.FC<{ pos: V3; s?: number; leaf?: string }> = ({ pos, s = 1, leaf = "#1f4a34" }) => (
  <group position={pos} scale={s}>
    <Cyl r={0.22} r2={0.3} h={2.6} pos={[0, 1.3, 0]} color="#3a2a22" />
    <mesh position={[0, 3.3, 0]} castShadow><sphereGeometry args={[1.5, 14, 10]} /><meshStandardMaterial color={leaf} roughness={1} /></mesh>
    <mesh position={[0.9, 2.8, 0.3]} castShadow><sphereGeometry args={[1.0, 12, 9]} /><meshStandardMaterial color={leaf} roughness={1} /></mesh>
  </group>
);

const Bamboo: React.FC<{ pos: V3 }> = ({ pos }) => (
  <group position={pos}>
    {[0, 0.35, -0.3, 0.6].map((dx, i) => <Cyl key={i} r={0.07} h={5 + i * 0.6} pos={[dx, 2.5 + i * 0.3, i * 0.2]} rot={[0, 0, (i - 1.5) * 0.05]} color="#5a7a3a" seg={8} />)}
  </group>
);

// small village house: plank walls, tiled roof, one lit window
const Hut: React.FC<{ pos: V3; lit?: boolean; rotY?: number }> = ({ pos, lit = true, rotY = 0 }) => (
  <group position={pos} rotation={[0, rotY, 0]}>
    <Box size={[4.4, 2.6, 3.4]} pos={[0, 1.3, 0]} map={planks("#6a4a32", [2, 1])} />
    <Roof w={4.4} d={3.4} h={1.5} pos={[0, 2.6, 0]} color="#7a3a2a" over={0.4} />
    <Window w={0.8} h={0.7} pos={[0.9, 1.5, 1.72]} lit={lit} />
    <Box size={[0.9, 1.7, 0.1]} pos={[-0.9, 0.85, 1.72]} color="#3a2416" />
  </group>
);

export const Moon: React.FC<{ pos?: V3 }> = ({ pos = [-26, 24, -36] }) => (
  <mesh position={pos} layers={LAYER_FX}>
    <sphereGeometry args={[3.2, 24, 18]} />
    <meshBasicMaterial color="#f3f1e0" fog={false} />
  </mesh>
);

// a simple cow made of boxes (white with black patches)
export const Cow: React.FC<{ pos: V3; rotY?: number; scale?: number; color?: string }> = ({ pos, rotY = 0, scale = 1, color = "#e9e6dc" }) => (
  <group position={pos} rotation={[0, rotY, 0]} scale={scale}>
    <Box size={[1.7, 0.95, 0.75]} pos={[0, 1.15, 0]} color={color} />
    <Box size={[0.55, 0.3, 0.77]} pos={[-0.2, 1.3, 0]} color="#2a2420" />
    <Box size={[0.5, 0.5, 0.45]} pos={[1.05, 1.35, 0]} color={color} />
    <Box size={[0.2, 0.18, 0.4]} pos={[1.35, 1.2, 0]} color="#c9a090" />
    <Box size={[0.08, 0.22, 0.08]} pos={[1.0, 1.75, 0.22]} color="#d8d0b8" />
    <Box size={[0.08, 0.22, 0.08]} pos={[1.0, 1.75, -0.22]} color="#d8d0b8" />
    {[[-0.65, 0.3], [-0.65, -0.3], [0.65, 0.3], [0.65, -0.3]].map(([x, z], i) => <Cyl key={i} r={0.09} h={0.8} pos={[x, 0.4, z]} color="#d8d4c8" seg={8} />)}
    <Cyl r={0.04} h={0.8} pos={[-0.95, 1.2, 0]} rot={[0, 0, 0.2]} color="#2a2420" seg={6} />
  </group>
);

// the old barn: open doorway at the front (+z), leaning planks, a sign, a sickly glow inside
export const Kandang: React.FC<{ glow?: number; door?: number; sign?: boolean; cow?: boolean }> = ({ glow = 0, door = 0.4, sign = true, cow = false }) => {
  const f = useCurrentFrame();
  const flick = glow * (0.85 + Math.sin(f * 0.7) * 0.1 + Math.sin(f * 1.9) * 0.05);
  const wall = planks("#3f3128", [3, 1]);
  return (
    <group position={[4, 0, -3]}>
      {/* side + back walls */}
      <Box size={[0.25, 3, 5]} pos={[-3.1, 1.5, 0]} map={wall} />
      <Box size={[0.25, 3, 5]} pos={[3.1, 1.5, 0]} map={wall} />
      <Box size={[6.4, 3, 0.25]} pos={[0, 1.5, -2.5]} map={wall} />
      {/* front wall with doorway (width 2.2, height 2.5) */}
      <Box size={[2.1, 3, 0.25]} pos={[-2.05, 1.5, 2.5]} map={wall} />
      <Box size={[2.1, 3, 0.25]} pos={[2.05, 1.5, 2.5]} map={wall} />
      <Box size={[2.2, 0.55, 0.25]} pos={[0, 2.72, 2.5]} map={wall} />
      {/* door leaves, ajar */}
      <Box size={[1.05, 2.5, 0.12]} pos={[-1.6 - door * 0.2, 1.25, 2.5 + door * 0.5]} rot={[0, -door, 0]} color="#4a3626" />
      <Box size={[1.05, 2.5, 0.12]} pos={[1.6 + door * 0.2, 1.25, 2.5 + door * 0.5]} rot={[0, door * 0.8, 0]} color="#4a3626" />
      {/* sagging roof */}
      <Roof w={6.8} d={5.6} h={2.0} pos={[0, 3, 0]} color="#5a3a2a" over={0.5} />
      <Box size={[1.6, 0.12, 0.5]} pos={[-1.8, 3.1, 2.9]} rot={[0.3, 0, 0.1]} color="#3a2a22" />
      {/* missing/tilted planks, hay, posts */}
      <Box size={[0.2, 1.8, 0.08]} pos={[-3.0, 1.0, 2.7]} rot={[0, 0, 0.35]} color="#4a3a2c" />
      <Box size={[0.9, 0.5, 0.8]} pos={[2.3, 0.25, 1.4]} color="#b89a4a" />
      <Box size={[0.2, 1.6, 0.2]} pos={[-4.4, 0.8, 3.4]} color="#3a2a22" />
      <Box size={[0.2, 1.4, 0.2]} pos={[5.2, 0.7, 3.6]} color="#3a2a22" />
      <Box size={[9.8, 0.1, 0.1]} pos={[0.4, 1.2, 3.5]} color="#3a2a22" />
      {sign ? <Sign lines={["KANDANG", "BUBRAH"]} pos={[-1.6, 2.2, 2.8]} w={1.7} h={0.8} rotY={0.1} bg="#3a2a1c" fg="#c9b98a" /> : null}
      {cow ? <Cow pos={[0, 0, -0.6]} rotY={Math.PI / 2 + 0.2} scale={1.15} color="#bdb8ae" /> : null}
      {/* sickly glow from inside */}
      {glow > 0 ? <pointLight position={[0, 1.6, 0.8]} intensity={26 * flick} distance={9} decay={1.6} color="#8fe0b0" /> : null}
      {glow > 0 ? <pointLight position={[0, 1.2, -1.2]} intensity={14 * flick} distance={7} decay={1.6} color="#d85a4a" /> : null}
      {glow > 0 ? (
        <mesh position={[0, 1.25, 2.4]} layers={LAYER_FX}>
          <planeGeometry args={[2.0, 2.4]} />
          <meshBasicMaterial color="#9fe8c0" transparent opacity={0.13 * flick} depthWrite={false} fog={false} />
        </mesh>
      ) : null}
    </group>
  );
};

// the village: dirt road along x at z=3, kandang at (4,0,-3), huts, trees, bamboo, one lamp
export const Village: React.FC<{ glow?: number; door?: number; cow?: boolean; moon?: boolean; children?: React.ReactNode; day?: boolean }> = ({ glow = 0, door = 0.4, cow = false, moon = true, children, day = false }) => (
  <group>
    <Ground map={painted(day ? "#4a5a2a" : "#27361f", [28, 28], 1200)} size={240} />
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, 3.4]} receiveShadow>
      <planeGeometry args={[240, 4.6]} />
      <meshStandardMaterial map={painted("#6b5a43", [60, 1], 700)} roughness={1} />
    </mesh>
    {moon && !day ? <Moon /> : null}
    <Kandang glow={glow} door={door} cow={cow} />
    <Hut pos={[-14, 0, -8]} lit rotY={0.2} />
    <Hut pos={[-24, 0, -14]} lit={false} rotY={-0.1} />
    <Hut pos={[18, 0, -9]} lit={false} rotY={-0.3} />
    <Hut pos={[28, 0, -16]} lit rotY={0.15} />
    <Tree pos={[-6, 0, -9]} s={1.2} />
    <Tree pos={[11, 0, -8]} s={1.4} leaf="#173a2a" />
    <Tree pos={[-20, 0, 1]} s={1.5} leaf="#173a2a" />
    <Tree pos={[24, 0, 0]} s={1.3} />
    <Bamboo pos={[9, 0, -2]} />
    <Bamboo pos={[-3.5, 0, -6]} />
    <Bamboo pos={[16, 0, 4]} />
    {!day ? <Lamp pos={[-8, 0, 5.4]} light={30} dist={13} /> : null}
    {children}
  </group>
);
