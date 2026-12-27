// The cinematic look: procedural surfaces (world-space noise bump, roughness and albedo), subsurface scattering,
// golden-hour sky reflections, and one post pass for ambient occlusion, volumetric height fog with sun scattering,
// god rays and camera motion blur. Bloom and ACES tone mapping follow in the composer.
import * as THREE from 'three';
import { Pass, FullScreenQuad } from 'three/addons/postprocessing/Pass.js';

export const TIME = { value: 0 };

const NOISE = /* glsl */`
float lkHash(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float lkNoise(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f);
  return mix(mix(mix(lkHash(i), lkHash(i + vec3(1,0,0)), f.x), mix(lkHash(i + vec3(0,1,0)), lkHash(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(lkHash(i + vec3(0,0,1)), lkHash(i + vec3(1,0,1)), f.x), mix(lkHash(i + vec3(0,1,1)), lkHash(i + vec3(1,1,1)), f.x), f.y), f.z); }
float lkFbm(vec3 p){ return lkNoise(p) * .55 + lkNoise(p * 2.07 + 3.1) * .3 + lkNoise(p * 4.21 + 7.7) * .15; }
`;

// ---------- procedural surfaces ----------
// kind: 'surface' (weathered paint, stone, wood), 'metal' (fine brushed), 'water' (moving ripples), sss: a scatter colour
export function procSurface(m, o = {}) {
  if (m.userData.lk) return; m.userData.lk = true;
  const water = !!o.water, sss = o.sss != null;
  const P = new THREE.Vector4(o.bump ?? (water ? .35 : m.metalness > .5 ? .04 : .045), o.freq ?? (water ? 1 : 5), o.rough ?? (water ? .3 : .3), o.albedo ?? (water ? 0 : .12));
  const S = new THREE.Vector4(...(sss ? new THREE.Color(o.sss).toArray() : [0, 0, 0]), o.sssI ?? .9);
  m.customProgramCacheKey = () => 'lk' + (water ? 'w' : '') + (sss ? 's' : '');
  m.onBeforeCompile = (sh) => {
    sh.uniforms.lkTime = TIME; sh.uniforms.lkP = { value: P }; sh.uniforms.lkS = { value: S };
    sh.vertexShader = 'varying vec3 vLkW;\n' + sh.vertexShader.replace('#include <worldpos_vertex>', `#include <worldpos_vertex>
      vec4 lkW = vec4(transformed, 1.0);
      #ifdef USE_INSTANCING
        lkW = instanceMatrix * lkW;
      #endif
      vLkW = (modelMatrix * lkW).xyz;`);
    sh.fragmentShader = (water ? '#define LK_WATER\n' : '') + (sss ? '#define LK_SSS\n' : '') + 'varying vec3 vLkW;\nuniform float lkTime;\nuniform vec4 lkP;\nuniform vec4 lkS;\n' + NOISE + `
      vec3 lkPerturb(vec3 sp, vec3 sn, vec2 dh, float fd){ vec3 sx = dFdx(sp), sy = dFdy(sp), r1 = cross(sy, sn), r2 = cross(sn, sx); float det = dot(sx, r1) * fd; vec3 g = sign(det) * (dh.x * r1 + dh.y * r2); return normalize(abs(det) * sn - g); }
      float lkWater(vec3 w, float t){ return lkNoise(vec3(w.xz * 1.6 + vec2(t * .35, t * .12), t * .3)) + lkNoise(vec3(w.xz * 3.7 - vec2(t * .2, -t * .4), t * .5)) * .5 + lkNoise(vec3(w.xz * 9. + t * .6, 1.)) * .2; }
    ` + sh.fragmentShader
      .replace('#include <color_fragment>', `#include <color_fragment>
        // fine detail fades out once it gets smaller than a pixel, so distant surfaces don't glitter
        float lkAA = 1. - smoothstep(.25, .9, length(fwidth(vLkW * lkP.y))), lkAA2 = 1. - smoothstep(.25, .9, length(fwidth(vLkW * lkP.y * .17)));
        float lkN = mix(.5, lkFbm(vLkW * lkP.y), lkAA), lkN2 = mix(.5, lkNoise(vLkW * lkP.y * .17 + 11.), lkAA2);
        diffuseColor.rgb *= 1. + (lkN2 - .5) * lkP.w * 1.4 + (lkN - .5) * lkP.w * .6;`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
        #ifdef LK_WATER
          roughnessFactor = clamp(roughnessFactor * (1. + (lkN2 - .5) * lkP.z * 2.), .05, 1.);
        #else
          roughnessFactor = clamp(roughnessFactor * (1. + (lkN2 - .5) * lkP.z * 2. + (lkN - .5) * lkP.z), max(.2, roughness * .6), 1.);
        #endif`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        #ifdef LK_WATER
          float lkH = lkWater(vLkW, lkTime) * (1. - smoothstep(.2, 1.2, length(fwidth(vLkW.xz * 4.))) * .85);
        #else
          float lkH = lkN * .7 + lkN2 * .3;
        #endif
        normal = lkPerturb(-vViewPosition, normal, vec2(dFdx(lkH), dFdy(lkH)) * lkP.x, faceDirection);`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        #if defined(LK_SSS) && NUM_DIR_LIGHTS > 0
          for (int i = 0; i < NUM_DIR_LIGHTS; i++) { vec3 L = directionalLights[i].direction; float nl = dot(normal, L);
            float back = pow(saturate(dot(geometryViewDir, -normalize(L + normal * .4))), 3.), wrap = saturate((nl + .6) / 1.6) - saturate(nl);
            reflectedLight.directDiffuse += lkS.rgb * directionalLights[i].color * (back * 1.1 + wrap * .7) * lkS.a * diffuseColor.rgb; }
        #endif`);
  };
  m.needsUpdate = true;
}

// ---------- golden-hour sky environment for reflections ----------
const envCache = {};
export function skyEnv(renderer, top, mid, bottom, sunDir, sunCol = 0xffa050, sunI = 14) {
  const key = [top, mid, bottom, sunDir.toArray().map(v => v.toFixed(2)), sunCol].join('|'); if (envCache[key]) return envCache[key];
  const sc = new THREE.Scene(), mat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false,
    uniforms: { top: { value: new THREE.Color(top) }, mid: { value: new THREE.Color(mid) }, bot: { value: new THREE.Color(bottom) }, sd: { value: sunDir.clone().normalize() }, sc: { value: new THREE.Color(sunCol).multiplyScalar(sunI) } },
    vertexShader: 'varying vec3 d; void main(){ d = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `uniform vec3 top, mid, bot, sd, sc; varying vec3 d;
      void main(){ float y = d.y; vec3 c = y > 0. ? mix(mid, top, pow(y, .6)) : mix(mid, bot, pow(-y, .5)); float s = max(dot(normalize(d), sd), 0.);
        c += sc * (pow(s, 400.) + pow(s, 24.) * .06 + pow(s, 4.) * .02); gl_FragColor = vec4(c, 1.); }` });
  sc.add(new THREE.Mesh(new THREE.SphereGeometry(50, 48, 24), mat));
  const pm = new THREE.PMREMGenerator(renderer), tex = pm.fromScene(sc, 0, .1, 100).texture; pm.dispose(); mat.dispose();
  return envCache[key] = tex;
}

// ---------- the post pass ----------
const UBER = {
  uniforms: { tDiffuse: { value: null }, tDepth: { value: null }, res: { value: new THREE.Vector2() }, projInv: { value: new THREE.Matrix4() }, camWorld: { value: new THREE.Matrix4() },
    prevVP: { value: new THREE.Matrix4() }, camPos: { value: new THREE.Vector3() }, sunDir: { value: new THREE.Vector3(0, .2, -1) }, sunUV: { value: new THREE.Vector2(.5, .5) },
    sunCol: { value: new THREE.Color(0xffa050) }, fogCol: { value: new THREE.Color(0x202030) }, sunVis: { value: 0 }, fogDen: { value: 0 }, fogH: { value: 2.5 }, fogBase: { value: 0 },
    fogFar: { value: 60 }, scatter: { value: 1 }, rays: { value: 0 }, halo: { value: 0 }, aoI: { value: 1 }, aoR: { value: .7 }, projScale: { value: 1 }, mb: { value: 1 }, time: TIME },
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }',
  fragmentShader: `uniform sampler2D tDiffuse, tDepth; uniform vec2 res, sunUV; uniform mat4 projInv, camWorld, prevVP; uniform vec3 camPos, sunDir, sunCol, fogCol;
    uniform float sunVis, fogDen, fogH, fogBase, fogFar, scatter, rays, halo, aoI, aoR, projScale, mb, time; varying vec2 vUv;
    ${NOISE}
    vec3 vpos(vec2 uv, float d){ vec4 v = projInv * vec4(uv * 2. - 1., d * 2. - 1., 1.); return v.xyz / v.w; }
    void main(){
      float d = texture2D(tDepth, vUv).x; bool sky = d > .99999; vec3 vp = vpos(vUv, d); vec3 wp = (camWorld * vec4(vp, 1.)).xyz;
      vec3 rd = normalize(wp - camPos); float jit = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453);
      // camera motion blur: reproject this pixel with last half-frame's camera and smear along the motion
      vec4 pc = prevVP * vec4(sky ? camPos + rd * 500. : wp, 1.); vec2 vel = (vUv - (pc.xy / pc.w * .5 + .5)) * mb; float vl = length(vel); if (vl > .04) vel *= .04 / vl;
      vec3 col;
      if (vl * res.x < .75) col = texture2D(tDiffuse, vUv).rgb;
      else { col = vec3(0.); for (int i = 0; i < 8; i++) col += texture2D(tDiffuse, vUv + vel * ((float(i) + jit) / 8. - .5)).rgb; col /= 8.; }
      // ambient occlusion from depth (spiral of samples, scaled by distance)
      if (!sky && aoI > 0.) { vec3 n = normalize(cross(dFdx(vp), dFdy(vp))); float r = aoR * projScale / max(-vp.z, .2), occ = 0.;
        for (int i = 0; i < 10; i++) { float a = (float(i) + jit) * 2.399963, rr = r * (float(i) + .5 + jit * .5) / 10.; vec2 o = vec2(cos(a) * res.y / res.x, sin(a)) * rr;
          vec2 su = vUv + o; float sd = texture2D(tDepth, su).x; vec3 v = vpos(su, sd) - vp; float vv = dot(v, v);
          occ += max(0., dot(n, v) - .015 * -vp.z) / (vv + .02) * (1. - smoothstep(aoR * aoR, aoR * aoR * 4., vv)); }
        col *= clamp(1. - occ * aoI * .9 / 10., .15, 1.); }
      // volumetric height fog: march the view ray through drifting noise, light it with an anisotropic sun
      if (fogDen > 0.) { float dist = sky ? fogFar : min(length(wp - camPos), fogFar * 1.5), st = dist / 7., tau = 0.;
        for (int i = 0; i < 7; i++) { vec3 p = camPos + rd * st * (float(i) + jit); float h = exp(-max(p.y - fogBase, 0.) / fogH);
          tau += fogDen * h * (.45 + 1.1 * lkNoise(p * .22 + vec3(time * .07, -time * .02, time * .04))) * st; }
        float T = exp(-tau), mu = dot(rd, sunDir), g = .6, hg = (1. - g * g) / pow(1. + g * g - 2. * g * mu, 1.5) * .08;
        col = col * T + (fogCol + sunCol * hg * scatter) * (1. - T); }
      // the sun in the sky: a hot disc and a wide glow
      if (sky && halo > 0.) { float s = max(dot(rd, sunDir), 0.); col += sunCol * halo * (pow(s, 900.) * 6. + pow(s, 30.) * .25 + pow(s, 5.) * .08); }
      // god rays: march toward the sun on screen, counting open sky
      if (rays > 0. && sunVis > 0.) { vec2 dl = (vUv - sunUV) / 24.; vec2 uv = vUv - dl * jit; float il = 0., dc = 1.;
        for (int i = 0; i < 24; i++) { uv -= dl; float m = texture2D(tDepth, clamp(uv, 0., 1.)).x > .99999 ? 1. : 0.; il += m * dc; dc *= .955; }
        float fall = 1. - smoothstep(0., 1.1, distance(vUv * vec2(res.x / res.y, 1.), sunUV * vec2(res.x / res.y, 1.)));
        col += sunCol * il / 24. * rays * sunVis * fall; }
      gl_FragColor = vec4(col, 1.);
    }`,
};

export class LookPass extends Pass {
  constructor() { super(); this.mat = new THREE.ShaderMaterial({ ...UBER, uniforms: THREE.UniformsUtils.clone(UBER.uniforms), depthTest: false, depthWrite: false }); this.mat.uniforms.time = TIME; this.q = new FullScreenQuad(this.mat); this.cam = null; }
  render(renderer, writeBuffer, readBuffer) {
    const u = this.mat.uniforms; u.tDiffuse.value = readBuffer.texture; u.tDepth.value = readBuffer.depthTexture; u.res.value.set(readBuffer.width, readBuffer.height);
    renderer.setRenderTarget(this.renderToScreen ? null : writeBuffer); this.q.render(renderer);
  }
  // per frame: camera matrices, the sun on screen, and this shot's look
  setFrame(cam, prevVP, look) {
    const u = this.mat.uniforms; cam.updateMatrixWorld(); u.projInv.value.copy(cam.projectionMatrixInverse); u.camWorld.value.copy(cam.matrixWorld); u.camPos.value.setFromMatrixPosition(cam.matrixWorld);
    u.prevVP.value.copy(prevVP || new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); u.projScale.value = cam.projectionMatrix.elements[5] * .5;
    const sd = (look.sunDir || new THREE.Vector3(0, .2, -1)).clone().normalize(); u.sunDir.value.copy(sd);
    const sp = u.camPos.value.clone().addScaledVector(sd, 400).project(cam); u.sunUV.value.set(sp.x * .5 + .5, sp.y * .5 + .5);
    const fwd = new THREE.Vector3(0, 0, -1).applyQuaternion(cam.quaternion); u.sunVis.value = THREE.MathUtils.smoothstep(fwd.dot(sd), .05, .45) * (sp.z < 1 ? 1 : 0);
    u.sunCol.value.set(look.sunCol ?? 0xffa050).multiplyScalar(look.sunI ?? 1); u.fogCol.value.set(look.fogCol ?? 0x202030).multiplyScalar(look.fogGain ?? 1);
    u.fogDen.value = look.fog ?? 0; u.fogH.value = look.fogH ?? 2.5; u.fogBase.value = look.fogBase ?? 0; u.fogFar.value = look.fogFar ?? 60; u.scatter.value = look.scatter ?? 1;
    u.rays.value = look.rays ?? 0; u.halo.value = look.halo ?? 0; u.aoI.value = look.ao ?? 1; u.aoR.value = look.aoR ?? .7; u.mb.value = look.mb ?? 1;
  }
}
