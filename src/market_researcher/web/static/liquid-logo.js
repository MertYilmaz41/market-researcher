// The logo mark on the home hero, as slowly flowing liquid metal. The shader is adapted from
// collidingScopes/liquid-logo (https://github.com/collidingScopes/liquid-logo, fragment-shader.glsl:
// simplex noise, edge detection, the flow loop and its tanh tone curve, the edge highlight),
// Copyright (c) 2025 Alan Ang, MIT License: see liquid-logo.LICENSE.txt beside this file.
// Changed here: the mark (logo/mark.svg) is drawn into the texture by this module (alpha = the tile, red = the
// chart line and dots), the flow is mapped onto the violet tokens in style.css, no GUI, presets or export.
// One still frame with prefers-reduced-motion. Without WebGL the canvas stays hidden and the SVG mark under it shows.
import { cssVar } from "/static/palette.js";

const VERTEX = `attribute vec2 p; void main() { gl_Position = vec4(p, 0.0, 1.0); }`;
const FRAGMENT = `
#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
uniform vec2 res;
uniform float t;
uniform sampler2D logo;
uniform vec3 deep, base, light, shine;

// 3D simplex noise (from the source, which has it from Ashima Arts / Stefan Gustavson)
vec3 mod289(vec3 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
vec4 mod289(vec4 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
vec4 permute(vec4 x) { return mod289(((x * 34.0) + 1.0) * x); }
vec4 taylorInvSqrt(vec4 r) { return 1.79284291400159 - 0.85373472095314 * r; }
float snoise(vec3 v) {
  const vec2 C = vec2(1.0 / 6.0, 1.0 / 3.0);
  const vec4 D = vec4(0.0, 0.5, 1.0, 2.0);
  vec3 i = floor(v + dot(v, C.yyy));
  vec3 x0 = v - i + dot(i, C.xxx);
  vec3 g = step(x0.yzx, x0.xyz);
  vec3 l = 1.0 - g;
  vec3 i1 = min(g.xyz, l.zxy);
  vec3 i2 = max(g.xyz, l.zxy);
  vec3 x1 = x0 - i1 + C.xxx;
  vec3 x2 = x0 - i2 + C.yyy;
  vec3 x3 = x0 - D.yyy;
  i = mod289(i);
  vec4 p = permute(permute(permute(i.z + vec4(0.0, i1.z, i2.z, 1.0)) + i.y + vec4(0.0, i1.y, i2.y, 1.0)) + i.x + vec4(0.0, i1.x, i2.x, 1.0));
  float n_ = 0.142857142857;
  vec3 ns = n_ * D.wyz - D.xzx;
  vec4 j = p - 49.0 * floor(p * ns.z * ns.z);
  vec4 x_ = floor(j * ns.z);
  vec4 y_ = floor(j - 7.0 * x_);
  vec4 x = x_ * ns.x + ns.yyyy;
  vec4 y = y_ * ns.x + ns.yyyy;
  vec4 h = 1.0 - abs(x) - abs(y);
  vec4 b0 = vec4(x.xy, y.xy);
  vec4 b1 = vec4(x.zw, y.zw);
  vec4 s0 = floor(b0) * 2.0 + 1.0;
  vec4 s1 = floor(b1) * 2.0 + 1.0;
  vec4 sh = -step(h, vec4(0.0));
  vec4 a0 = b0.xzyw + s0.xzyw * sh.xxyy;
  vec4 a1 = b1.xzyw + s1.xzyw * sh.zzww;
  vec3 p0 = vec3(a0.xy, h.x);
  vec3 p1 = vec3(a0.zw, h.y);
  vec3 p2 = vec3(a1.xy, h.z);
  vec3 p3 = vec3(a1.zw, h.w);
  vec4 norm = taylorInvSqrt(vec4(dot(p0, p0), dot(p1, p1), dot(p2, p2), dot(p3, p3)));
  p0 *= norm.x; p1 *= norm.y; p2 *= norm.z; p3 *= norm.w;
  vec4 m = max(0.6 - vec4(dot(x0, x0), dot(x1, x1), dot(x2, x2), dot(x3, x3)), 0.0);
  m = m * m;
  return 42.0 * dot(m * m, vec4(dot(p0, x0), dot(p1, x1), dot(p2, x2), dot(p3, x3)));
}

// The source's edge detection, on the chart line and dots only (the red channel)
float edges(vec2 uv) {
  vec2 d = 1.0 / res;
  float c = texture2D(logo, uv).r;
  float diff = abs(c - texture2D(logo, uv - vec2(d.x, 0.0)).r) + abs(c - texture2D(logo, uv + vec2(d.x, 0.0)).r)
             + abs(c - texture2D(logo, uv - vec2(0.0, d.y)).r) + abs(c - texture2D(logo, uv + vec2(0.0, d.y)).r);
  return smoothstep(0.0, 0.2, diff);
}

void main() {
  vec2 uv = gl_FragCoord.xy / res;
  uv.y = 1.0 - uv.y;
  vec4 mark = texture2D(logo, uv);
  if (mark.a < 0.004) discard;
  float edge = edges(uv) * 0.5;

  // The source's flow field (its "Glow" preset, slowed down)
  vec2 p = (gl_FragCoord.xy * 2.0 - res) / res.y;
  float l = abs(0.66 - dot(p, p)) * 0.36;
  vec2 v = p * (1.0 - l) / 3.11;
  v += vec2(sin(edge * 10.0), cos(edge * 8.0)) * edge * 4.0;
  float n = snoise(vec3(p * 2.0, t * 0.15)) * 0.5;
  v += vec2(n, n * 0.7);
  vec4 o = vec4(0.0);
  for (float i = 1.0; i <= 15.0; i++) {
    vec2 off = cos(v.yx * i + vec2(0.0, i) + t) / i + 6.0;
    if (edge > 0.1) off *= 1.0 + edge * 4.0;
    v += off;
    o += (sin(vec4(v.x, v.y, v.y, v.x)) + 1.0) * abs(v.x - v.y) * 0.1;
  }
  // tanh, written so a division by zero gives 1 instead of NaN
  vec4 r = exp(p.y * vec4(0.2, 0.0, -0.2, 0.0)) * exp(-1.8 * l) / o;
  o = 1.0 - 2.0 / (exp(2.0 * r) + 1.0);
  float k = clamp(dot(o.rgb, vec3(0.333)), 0.0, 1.0);

  vec3 col = mix(mix(deep, base, k), mix(light, shine, k), mark.r);
  col += pow(edge * 1.2, 4.0) * shine * 0.6; // the source's metallic highlight along the edges
  gl_FragColor = vec4(clamp(col, 0.0, 1.0) * mark.a, mark.a);
}`;

const rgb = (hex) => {
  const n = parseInt(hex.replace("#", ""), 16);
  return [(n >> 16) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
};

// logo/mark.svg as a mask: alpha is the tile, red the chart line and dots (their opacity as the amount).
function markTexture(size) {
  const c = document.createElement("canvas");
  c.width = c.height = size;
  const g = c.getContext("2d");
  g.scale(size / 64, size / 64);
  g.fillStyle = "#000";
  g.beginPath();
  g.roundRect(0, 0, 64, 64, 15);
  g.fill();
  g.strokeStyle = "#F00";
  g.lineWidth = 5;
  g.lineCap = g.lineJoin = "round";
  g.stroke(new Path2D("M16 15v33h33"));
  for (const [x, y, r, a] of [[25, 39, 2.6, 0.45], [32, 32, 3.2, 0.7], [43, 21, 6.5, 1]]) {
    g.fillStyle = `rgb(${Math.round(255 * a)}, 0, 0)`;
    g.beginPath();
    g.arc(x, y, r, 0, 2 * Math.PI);
    g.fill();
  }
  return c;
}

export function liquidLogo(canvas) {
  const gl = canvas.getContext("webgl", { antialias: false, premultipliedAlpha: true });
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

  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, markTexture(512));
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  gl.uniform1i(u("logo"), 0);
  gl.clearColor(0, 0, 0, 0);

  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const t0 = performance.now();
  let raf = 0;
  let running = false;

  function recolor() {
    const tokens = { deep: "--violet-900", base: "--logo-bg", light: "--violet-100", shine: "--logo-fg" };
    for (const [name, token] of Object.entries(tokens)) gl.uniform3f(u(name), ...rgb(cssVar(token)));
    if (running) draw(performance.now());
  }

  function draw(now) {
    if (!canvas.clientWidth) return; // hidden (narrow screens)
    // Full resolution, unlike the gradient: the mark has sharp edges.
    const size = Math.round(canvas.clientWidth * Math.min(devicePixelRatio || 1, 2));
    if (canvas.width !== size) {
      canvas.width = canvas.height = size;
      gl.viewport(0, 0, size, size);
    }
    gl.uniform2f(u("res"), size, size);
    gl.uniform1f(u("t"), still.matches ? 8 : 8 + (now - t0) / 4000); // slow: a quarter of the source's pace
    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    canvas.classList.add("on");
  }

  addEventListener("resize", () => running && draw(performance.now()));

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
