// The home screen's background: a slow violet gradient drawn by a small WebGL shader (the idea of
// ruucm/shadergradient, written from scratch: no dependency). Its four colors are --hero-1..4 in style.css,
// so it follows the theme; every pixel is a mix of them, so text over it keeps the contrast checked there.
// Elements marked data-glass in the hero are liquid glass (the idea of dashersw/liquid-glass-js, written from
// scratch: that library refracts a one-time html2canvas snapshot, in which this canvas would be blank): the
// shader bends the gradient under them toward their edges and lights their rim, live.
// One still frame with prefers-reduced-motion. Without WebGL the canvas stays transparent and the CSS
// gradient under it shows.
import { cssVar } from "/static/palette.js";

const VERTEX = `attribute vec2 p; void main() { gl_Position = vec4(p, 0.0, 1.0); }`;
const FRAGMENT = `
precision mediump float;
uniform vec2 res;
uniform float t;
uniform vec3 c0, c1, c2, c3;
uniform vec4 glass[2]; // x, y (bottom left), width, height in canvas pixels
uniform float radius[2];
uniform int panes;
float grain(vec2 q) { return fract(sin(dot(q, vec2(12.9898, 78.233))) * 43758.5453); }
float box(vec2 q, vec2 size, float r) { // signed distance to a rounded rectangle: < 0 inside
  vec2 d = abs(q) - size + r;
  return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0) - r;
}
vec3 gradient(vec2 at) {
  vec2 p = at / res;
  p.x *= res.x / res.y;
  p += 0.15 * vec2(sin(p.y * 2.0 + t * 0.21), cos(p.x * 1.6 - t * 0.17));
  float a = 0.5 + 0.5 * sin(p.x * 1.7 + t * 0.13 + sin(p.y * 2.3 - t * 0.11) * 1.4);
  float b = 0.5 + 0.5 * cos(p.y * 2.2 - t * 0.09 + cos(p.x * 1.1 + t * 0.15) * 1.7);
  vec3 col = mix(c0, c1, smoothstep(0.1, 0.9, a));
  col = mix(col, c2, smoothstep(0.35, 1.0, b) * 0.8);
  return mix(col, c3, smoothstep(0.55, 1.0, a * b) * 0.9);
}
void main() {
  vec2 at = gl_FragCoord.xy;
  vec3 col = gradient(at);
  for (int i = 0; i < 2; i++) {
    if (i >= panes) break;
    vec2 size = glass[i].zw * 0.5;
    vec2 q = at - glass[i].xy - size;
    float r = radius[i];
    float d = box(q, size, r);
    if (d < 0.0) {
      vec2 e = vec2(0.5, 0.0);
      vec2 n = normalize(vec2(box(q + e, size, r) - box(q - e, size, r), box(q + e.yx, size, r) - box(q - e.yx, size, r)));
      float band = min(6.0, min(size.x, size.y)); // the curved rim, in canvas pixels
      float rim = 1.0 - clamp(-d / band, 0.0, 1.0); // 1 at the edge, 0 inside the flat middle
      col = gradient(at + n * rim * rim * band * 2.5); // near the edge it shows what lies further out
      col = mix(col, vec3(1.0), 0.06 + 0.22 * pow(rim, 4.0) * (0.5 + 0.5 * dot(n, vec2(-0.6, 0.8)))); // light from the top left
    }
  }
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

  // The glass panes, measured on every frame: few, and they move when the hero's text wraps.
  function panes(w, h) {
    const area = canvas.getBoundingClientRect();
    if (!area.width || !area.height) return 0;
    const sx = w / area.width, sy = h / area.height;
    const boxes = [], radii = [];
    for (const el of canvas.parentElement.querySelectorAll("[data-glass]")) {
      const r = el.getBoundingClientRect();
      if (!r.width || boxes.length === 8) continue;
      boxes.push((r.left - area.left) * sx, (area.bottom - r.bottom) * sy, r.width * sx, r.height * sy);
      radii.push(Math.min(parseFloat(getComputedStyle(el).borderTopLeftRadius) || 0, r.height / 2) * sx);
    }
    const count = radii.length;
    while (boxes.length < 8) boxes.push(0);
    while (radii.length < 2) radii.push(0);
    gl.uniform4fv(u("glass"), boxes);
    gl.uniform1fv(u("radius"), radii);
    gl.uniform1i(u("panes"), count);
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
    panes(w, h);
    gl.uniform1f(u("t"), still.matches ? 20 : 20 + (now - t0) / 1000);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    canvas.classList.add("on");
  }

  addEventListener("resize", () => running && draw(performance.now())); // a still frame must follow the size too
  // ... and the glass panes, which move when the hero's content loads or rewraps (a language switch)
  const watch = new ResizeObserver(() => running && draw(performance.now()));
  [canvas.parentElement, ...canvas.parentElement.querySelectorAll("[data-glass]")].forEach((el) => watch.observe(el));
  document.fonts?.ready.then(() => running && draw(performance.now()));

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
