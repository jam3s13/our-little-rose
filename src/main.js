import * as THREE from 'three';
import './style.css';

const canvas = document.querySelector('#rose-canvas');
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 100);
camera.position.set(0, 0.6, 8.5);
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.7));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;

const group = new THREE.Group();
scene.add(group);
let particleSystem;
let revealValues;
let startTime = performance.now();
const formationDuration = 5.8;

async function loadRose() {
  const response = await fetch(`${import.meta.env.BASE_URL}rose-particles.json`);
  if (!response.ok) throw new Error('No se pudo cargar rose-particles.json');
  const data = await response.json();
  const count = data.positions.length;
  const positions = new Float32Array(count * 3);
  const colors = new Float32Array(count * 3);
  const scales = new Float32Array(count);
  revealValues = new Float32Array(data.reveal);

  for (let i = 0; i < count; i++) {
    positions.set(data.positions[i], i * 3);
    colors.set(data.colors[i], i * 3);
    scales[i] = data.sizes[i];
  }

  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  geometry.setAttribute('aSize', new THREE.BufferAttribute(scales, 1));

  // Los puntos se revelan gradualmente usando el atributo personalizado aProgress.
  const material = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    uniforms: { uTime: { value: 0 }, uPixelRatio: { value: renderer.getPixelRatio() }, uDuration: { value: formationDuration } },
    vertexShader: `
      attribute float aSize;
      attribute float aProgress;
      uniform float uTime;
      uniform float uPixelRatio;
      uniform float uDuration;
      varying vec3 vColor;
      varying float vAlpha;
      void main() {
        vColor = color;
        float reveal = smoothstep(aProgress * uDuration, aProgress * uDuration + 0.55, uTime);
        vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
        gl_PointSize = aSize * uPixelRatio * (700.0 / -mvPosition.z) * reveal;
        gl_Position = projectionMatrix * mvPosition;
        vAlpha = reveal;
      }
    `,
    fragmentShader: `
      varying vec3 vColor;
      varying float vAlpha;
      void main() {
        float d = length(gl_PointCoord - vec2(0.5));
        if (d > 0.5) discard;
        float glow = exp(-d * 11.0) * (1.0 - smoothstep(0.08, 0.5, d));
        gl_FragColor = vec4(vColor * (1.0 + glow * 1.4), vAlpha * glow);
      }
    `,
    vertexColors: true
  });

  // BufferGeometry recibe el progreso como atributo independiente.
  geometry.setAttribute('aProgress', new THREE.BufferAttribute(revealValues, 1));
  particleSystem = new THREE.Points(geometry, material);
  group.add(particleSystem);
}

function restartBloom() {
  startTime = performance.now();
}

document.querySelector('#replay').addEventListener('click', restartBloom);

let dragging = false;
let userHasRotated = false;
let previousX = 0;
let previousY = 0;
canvas.addEventListener('pointerdown', (event) => { dragging = true; previousX = event.clientX; previousY = event.clientY; canvas.setPointerCapture(event.pointerId); });
canvas.addEventListener('pointerup', () => { dragging = false; });

canvas.addEventListener('pointermove', (event) => {
  if (!dragging) return;

  const deltaX = event.clientX - previousX;
  const deltaY = event.clientY - previousY;

  group.rotation.y += deltaX * 0.006;
  group.rotation.x += deltaY * 0.004;

  // Recordamos que el usuario ya modificó la orientación.
  userHasRotated = true;

  previousX = event.clientX;
  previousY = event.clientY;
});

canvas.addEventListener('wheel', (event) => {
  camera.position.z = THREE.MathUtils.clamp(camera.position.z + event.deltaY * 0.004, 4.5, 12);
}, { passive: true });

function animate(now) {
  requestAnimationFrame(animate);
  const elapsed = (now - startTime) / 1000;
  if (particleSystem) {
    particleSystem.material.uniforms.uTime.value = elapsed;
    if (!userHasRotated && !dragging) {
          group.rotation.y = Math.sin(now * 0.00018) * 0.12;
        }
    const pulse = 1 + Math.sin(now * 0.0017) * 0.006;
    group.scale.setScalar(pulse);
  }
  renderer.render(scene, camera);
}

function resize() {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.7));
  renderer.setSize(window.innerWidth, window.innerHeight);
}
window.addEventListener('resize', resize);

loadRose().catch((error) => {
  console.error(error);
  document.querySelector('.subtitle').textContent = 'No se pudo cargar la rosa. Revisa la consola del navegador.';
});
requestAnimationFrame(animate);
