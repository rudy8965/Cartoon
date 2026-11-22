import * as THREE from 'three';

const p = new URLSearchParams(location.search);
const width = Number(p.get('w') || 1080);
const height = Number(p.get('h') || 1920);

const scene = new THREE.Scene();
scene.background = new THREE.Color('#a9d8f5');

const camera = new THREE.PerspectiveCamera(
  38, width / height, 0.1, 100
);
camera.position.set(0, 2.6, 8);
camera.lookAt(0, 1.2, 0);

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  preserveDrawingBuffer: true
});
renderer.setSize(width, height);
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true;
document.body.appendChild(renderer.domElement);

scene.add(new THREE.HemisphereLight(0xffffff, 0x7890a0, 2));

const sun = new THREE.DirectionalLight(0xffffff, 2.5);
sun.position.set(-4, 8, 5);
sun.castShadow = true;
scene.add(sun);

const floor = new THREE.Mesh(
  new THREE.PlaneGeometry(40, 40),
  new THREE.MeshStandardMaterial({ color: '#78b86b' })
);
floor.rotation.x = -Math.PI / 2;
floor.position.y = -0.05;
scene.add(floor);

const body = new THREE.Mesh(
  new THREE.SphereGeometry(0.9, 48, 32),
  new THREE.MeshStandardMaterial({ color: '#f5a623' })
);
body.position.y = 1.15;
scene.add(body);

const eyeMat = new THREE.MeshStandardMaterial({
  color: '#202030'
});

for (const x of [-0.28, 0.28]) {
  const eye = new THREE.Mesh(
    new THREE.SphereGeometry(0.09, 20, 16),
    eyeMat
  );
  eye.position.set(x, 1.42, 0.78);
  scene.add(eye);
}

window.renderFrame = (t) => {
  body.position.y = 1.15 + Math.sin(t * 3) * 0.12;
  body.rotation.y = Math.sin(t * 1.3) * 0.25;
  renderer.render(scene, camera);
};

window.renderFrame(0);
window.ready = true;
