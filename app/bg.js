// The background: a slow liquid surface in the slide's three colours, with silk bands and a wet highlight.
const VERT = "attribute vec2 p; void main(){ gl_Position = vec4(p, 0., 1.); }";
const FRAG = `
precision highp float;
uniform vec2 uRes; uniform float uT; uniform float uSeed;
uniform vec3 uA; uniform vec3 uB; uniform vec3 uC; uniform vec2 uPos;
float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p){
  vec2 i = floor(p), f = fract(p); f = f * f * f * (f * (f * 6. - 15.) + 10.);
  return mix(mix(hash(i), hash(i + vec2(1., 0.)), f.x), mix(hash(i + vec2(0., 1.)), hash(i + vec2(1., 1.)), f.x), f.y);
}
float fbm(vec2 p){ float v = 0., a = .5; for (int i = 0; i < 3; i++) { v += a * noise(p); p = p * 1.9 + 11.; a *= .5; } return v; }
// A slow liquid surface: noise folded through itself twice, so it pools and streams.
float surface(vec2 p){
  float t = uT * .05;
  vec2 q = vec2(fbm(p * .8 + vec2(0., t)), fbm(p * .8 + vec2(5.2, -t)));
  vec2 r = vec2(fbm(p * .7 + 2.4 * q + vec2(1.7, 9.2) + t * .7), fbm(p * .7 + 2.4 * q + vec2(8.3, 2.8) - t * .6));
  return fbm(p * .6 + 2.1 * r);
}
void main(){
  vec2 uv = (gl_FragCoord.xy - .5 * uRes) / min(uRes.x, uRes.y);
  vec2 p = uv * 1.05 + uPos * 2. + uSeed;
  float h = surface(p);
  float e = .012;
  vec3 n = normalize(vec3((surface(p - vec2(e, 0.)) - surface(p + vec2(e, 0.))) / e * .22,
                          (surface(p - vec2(0., e)) - surface(p + vec2(0., e))) / e * .22, 1.));
  // Colour pools: the first two colours trade places along the flow, the third surfaces in patches.
  float ab = smoothstep(.28, .72, h + .25 * n.y);
  float c = smoothstep(.5, .78, fbm(p * .55 - 7. + uT * .02) + .18 * n.x);
  vec3 col = mix(uA, uB, ab);
  col = mix(col, uC, c * .85);
  // Silk: wide soft bands that follow the surface, and a thin highlight where it turns to the light.
  float band = smoothstep(.1, .9, .5 + .5 * sin(h * 8.5 + n.x * 1.6));
  float spec = pow(max(dot(n, normalize(vec3(.35, .55, .76))), 0.), 30.);
  col *= mix(.84, 1.07, band);
  col += .16 * spec;
  col *= 1. - .16 * dot(uv, uv);
  gl_FragColor = vec4(col, 1.);
}`;

const rgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255);
const SPOTS = [[0.3, 0.5], [-0.4, -0.3], [-0.1, 0.7], [0.5, -0.6], [0.1, -0.2]];

/** Starts the surface on a canvas; returns set({ a, b, c, index }) to recolour and move it for a slide. */
export function background(canvas) {
  const gl = canvas.getContext("webgl", { premultipliedAlpha: true, preserveDrawingBuffer: true, antialias: false });
  if (!gl) return () => {};
  const shader = (type, source) => {
    const s = gl.createShader(type);
    gl.shaderSource(s, source);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
    return s;
  };
  const program = gl.createProgram();
  gl.attachShader(program, shader(gl.VERTEX_SHADER, VERT));
  gl.attachShader(program, shader(gl.FRAGMENT_SHADER, FRAG));
  gl.linkProgram(program);
  gl.useProgram(program);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  const at = gl.getAttribLocation(program, "p");
  gl.enableVertexAttribArray(at);
  gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
  const u = Object.fromEntries(["uRes", "uT", "uSeed", "uA", "uB", "uC", "uPos"].map((name) => [name, gl.getUniformLocation(program, name)]));

  // What's drawn eases toward the slide's target, so a new slide pours its colours in.
  const now = { a: [1, 0.3, 0.12], b: [1, 0.18, 0.58], c: [1, 0.7, 0], pos: [...SPOTS[0]], seed: 0 };
  const goal = { a: now.a, b: now.b, c: now.c, pos: now.pos, seed: 0 };
  const ease = (from, to, k) => from + (to - from) * k;
  const start = performance.now();
  const frame = (time) => {
    const scale = Math.min(window.devicePixelRatio || 1, 1.5);
    const w = Math.round(canvas.clientWidth * scale), h = Math.round(canvas.clientHeight * scale);
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    for (const key of ["a", "b", "c", "pos"]) now[key] = now[key].map((v, i) => ease(v, goal[key][i], 0.07));
    now.seed = ease(now.seed, goal.seed, 0.05);
    const t = (time - start) / 1000;
    gl.viewport(0, 0, w, h);
    gl.uniform2f(u.uRes, w, h);
    gl.uniform1f(u.uT, t);
    gl.uniform1f(u.uSeed, now.seed);
    gl.uniform3fv(u.uA, now.a);
    gl.uniform3fv(u.uB, now.b);
    gl.uniform3fv(u.uC, now.c);
    gl.uniform2f(u.uPos, now.pos[0] + 0.05 * Math.sin(t * 0.23), now.pos[1] + 0.06 * Math.cos(t * 0.19));
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
  return ({ a, b, c, index }) => {
    goal.a = rgb(a);
    goal.b = rgb(b);
    goal.c = rgb(c);
    goal.pos = SPOTS[index % SPOTS.length];
    goal.seed = index * 0.35;
  };
}
