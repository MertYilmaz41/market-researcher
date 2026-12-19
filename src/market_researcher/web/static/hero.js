// The home screen's background: a slow violet gradient drawn by a small WebGL shader (the idea of
// ruucm/shadergradient, written from scratch: no dependency). Its four colors are --hero-1..4 in style.css,
// so it follows the theme; every pixel is a mix of them, so text over it keeps the contrast checked there.
// One still frame with prefers-reduced-motion. Without WebGL the canvas stays transparent and the CSS
// gradient under it shows.
import { cssVar } from "/static/palette.js";

const VERTEX = `attribute vec2 p; void main() { gl_Position = vec4(p, 0.0, 1.0); }`;
const FRAGMENT = `
precision mediump float;
uniform vec2 res;
uniform float t;
uniform vec3 c0, c1, c2, c3;
float grain(vec2 q) { return fract(sin(dot(q, vec2(12.9898, 78.233))) * 43758.5453); }
void main() {
  vec2 p = gl_FragCoord.xy / res;
  p.x *= res.x / res.y;
  p += 0.15 * vec2(sin(p.y * 2.0 + t * 0.21), cos(p.x * 1.6 - t * 0.17));
  float a = 0.5 + 0.5 * sin(p.x * 1.7 + t * 0.13 + sin(p.y * 2.3 - t * 0.11) * 1.4);
  float b = 0.5 + 0.5 * cos(p.y * 2.2 - t * 0.09 + cos(p.x * 1.1 + t * 0.15) * 1.7);
  vec3 col = mix(c0, c1, smoothstep(0.1, 0.9, a));
  col = mix(col, c2, smoothstep(0.35, 1.0, b) * 0.8);
  col = mix(col, c3, smoothstep(0.55, 1.0, a * b) * 0.9);
  col += (grain(gl_FragCoord.xy + t) - 0.5) / 255.0; // against banding
  gl_FragColor = vec4(col, 1.0);
}`;

const rgb = (hex) => {
  const n = parseInt(hex.replace("#", ""), 16);
  return [(n >> 16) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
};

export function heroGradient(canvas) {
  const gl = canvas.getContext("webgl", { antialias: false, alpha: false });
  const idle = { start() {}, stop() {}, recolor() {} };
  if (!gl) return idle;
  const shader = (type, src) => {
    const s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    return s;
  };
  const prog = gl.createProgram();
  gl.attachShader(prog, shader(gl.VERTEX_SHADER, VERTEX));
  gl.attachShader(prog, shader(gl.FRAGMENT_SHADER, FRAGMENT));
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return idle;
  gl.useProgram(prog);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); // one triangle covers the canvas
  const loc = gl.getAttribLocation(prog, "p");
  gl.enableVertexAttribArray(loc);
  gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const u = (name) => gl.getUniformLocation(prog, name);

  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const t0 = performance.now();
  let raf = 0;
  let running = false;

  function recolor() {
    ["c0", "c1", "c2", "c3"].forEach((name, i) => gl.uniform3f(u(name), ...rgb(cssVar(`--hero-${i + 1}`))));
    if (running) draw(performance.now());
  }

  function draw(now) {
    // Half resolution: the gradient is soft, and it costs a quarter of the pixels.
    const w = Math.max(1, Math.round(canvas.clientWidth / 2));
    const h = Math.max(1, Math.round(canvas.clientHeight / 2));
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
      gl.viewport(0, 0, w, h);
    }
    gl.uniform2f(u("res"), w, h);
    gl.uniform1f(u("t"), still.matches ? 20 : 20 + (now - t0) / 1000);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    canvas.classList.add("on");
  }

  addEventListener("resize", () => running && draw(performance.now())); // a still frame must follow the size too

  function frame(now) {
    draw(now);
    if (running && !still.matches) raf = requestAnimationFrame(frame);
  }

  return {
    start() {
      if (running) return;
      running = true;
      recolor();
      raf = requestAnimationFrame(frame);
    },
    stop() {
      running = false;
      cancelAnimationFrame(raf);
    },
    recolor,
  };
}
