/* Le grand panier : les 126 diapositives en volume (WebGL2, une seule géométrie instanciée, une seule planche d'images).
   Trois rangements : le panier rond d'un projecteur, les décennies empilées, la ressemblance mesurée. Une image n'est dessinée que si quelque chose bouge. Repli : une rangée d'affiches. */
(function () {
"use strict";
var D = document, S = window.SITE, E = window.EFFETS || {}, z = D.getElementById("panier"); if (!z || !S || !(window.MODULES || {}).panier) return;
var T = S.tous, N = T.length, TAU = 6.2831853, et = E.etat || { bandes: new Float32Array(16), niveau: 0, couleurs: function () { return ["#f0a800", "#c8371b", "#4a3a9c"]; } };
var RANGS = [["panier", "Le panier"], ["decennies", "Par décennies"], ["proches", "Par ressemblance"]], DECS = [1970, 1980, 1990, 2000, 2010, 0];
var api = E.panier = { mode: "attente", rangement: "panier", images: 0, choisi: function () { return ordre[sel]; }, ranger: rien, aller: rien, plein: rien, viser: function () { return -1; } };
function rien() {}
function mod(a, n) { return ((a % n) + n) % n; }

/* Les trois ordres : du dossier, des années, de proche en proche */
var ORDRES = { panier: T.map(function (s) { return s.i; }) }, sel = 0, ordre = ORDRES.panier, rangees = DECS.map(function (d) { return T.filter(function (s) { return s.dec === d; }).sort(function (a, b) { return (a.an || a.dec + 5) - (b.an || b.dec + 5) || a.i - b.i; }).map(function (s) { return s.i; }); });
ORDRES.decennies = [].concat.apply([], rangees);
ORDRES.proches = (function () { var reste = T.slice(1), l = [0], c = T[0], k; function d(s) { return Math.pow(s.x - c.x, 2) + Math.pow(s.y - c.y, 2); } while (reste.length) { for (var j = k = 0; j < reste.length; j++) if (d(reste[j]) < d(reste[k])) k = j; c = reste.splice(k, 1)[0]; l.push(c.i); } return l; })();

function repli(raison) {
  api.mode = "grille"; api.raison = raison; z.classList.add("repli"); z.classList.remove("plein");
  z.innerHTML = '<div class="pn-grille" tabindex="0" role="region" aria-label="Les 126 diapositives, à faire défiler">' + T.map(function (s) { return '<a href="' + S.esc(S.lien(s)) + '" data-i="' + s.i + '"><img src="' + S.esc(S.affiche(s)) + '" alt="' + S.esc(s.titre) + '" loading="lazy" decoding="async" width="432" height="768"></a>'; }).join("") + "</div>";
}
function mq(q) { return !!(window.matchMedia && matchMedia(q).matches); }
if (mq("(forced-colors: active)") || (window.CAPACITES && !CAPACITES.webgl2)) return repli("WebGL2 absent ou couleurs forcées");

z.innerHTML = '<canvas tabindex="0" role="application" aria-label="Le grand panier. Flèches gauche et droite : tourner. Entrée : ouvrir le souvenir levé." aria-describedby="pn-dit"></canvas><div class="pn-haut" role="group" aria-label="Rangement">' +
  RANGS.map(function (r, k) { return '<button type="button" class="filtre" data-r="' + r[0] + '" aria-pressed="' + !k + '">' + r[1] + "</button>"; }).join("") + "</div>" +
  '<div class="pn-bas"><button type="button" class="mini" data-pas="-1" aria-label="Diapositive précédente">←</button><div class="pn-fiche"><b></b><span class="tampon"></span><span class="pn-age"></span><a class="bouton">Ouvrir</a></div><button type="button" class="mini" data-pas="1" aria-label="Diapositive suivante">→</button></div><p id="pn-dit" class="visuellement-cache" aria-live="polite"></p><div class="pn-heure" aria-hidden="true"></div>';
var cv = z.querySelector("canvas"), fiche = z.querySelector(".pn-fiche"), lien = fiche.querySelector("a"), dit = z.querySelector("#pn-dit"), heure = z.querySelector(".pn-heure"), gl = null;
try { gl = cv.getContext("webgl2", { alpha: false, antialias: true, powerPreference: "low-power" }); } catch (e) { gl = null; }
if (!gl || !E.lumiere) return repli("contexte WebGL2 refusé");

var L = "#version 300 es\nprecision highp float;";
var VS = L + "layout(location=0) in vec3 p;layout(location=1) in vec3 n;layout(location=2) in vec4 A;layout(location=3) in vec4 B;uniform mat4 vp;out vec2 uv;out vec3 nm,mo;flat out float id;flat out float vif;flat out float face;" +
  "void main(){float cy=cos(A.w),sy=sin(A.w),cx=cos(B.x),sx=sin(B.x);mat3 R=mat3(cy,0.,-sy,0.,1.,0.,sy,0.,cy)*mat3(1.,0.,0.,0.,cx,sx,0.,-sx,cx);vec3 w=R*(p*B.y)+A.xyz;uv=p.xy;nm=R*n;mo=w;id=B.z;vif=B.w;face=n.z;gl_Position=vp*vec4(w,1.);}";
var FS = L + "in vec2 uv;in vec3 nm,mo;flat in float id;flat in float vif;flat in float face;uniform sampler2D pl;uniform vec3 oeil,c1,c2;uniform float niveau;out vec4 o;" +
  "void main(){vec3 n=normalize(nm),v=normalize(oeil-mo),lampe=vec3(0.,5.5,2.);vec3 l=normalize(lampe-mo);float d=max(dot(n,l),0.),sp=pow(max(dot(reflect(-l,n),v),0.),26.);" +
  "vec3 carton=vec3(1.,.957,.851),c=carton*mix(vec3(.44,.36,.31)+vec3(.62,.54,.44)*d,vec3(1.),vif);if(abs(face)>.5){vec2 q=vec2(uv.x/.74+.5,uv.y/1.3156+.5);vec2 b=abs(q-.5)*2.;if(max(b.x,b.y)<1.){vec2 t=vec2(face>0.?q.x:1.-q.x,1.-q.y);t=clamp(t,.012,.988);vec2 k=vec2(mod(id,14.),floor(id/14.));vec3 im=texture(pl,(k+t)/vec2(14.,9.)).rgb;float eclat=face>0.?mix(.80+.35*d,1.,vif):.5;c=im*(eclat+.22*niveau)+c1*sp*.18;}" +
  "else if(max(b.x/1.05,b.y/1.03)<1.)c*=.45;}else c*=.62;float loin=smoothstep(9.,26.,length(oeil-mo));c=mix(c,vec3(.11,.051,.078)+c1*.05,loin*.5*(1.-vif));o=vec4(c,1.);}";
// la table : le rond du papier peint en très grand, seize anneaux pour seize bandes
var VT = L + "uniform mat4 vp;uniform float sol;out vec2 q;void main(){vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;q=c*24.;gl_Position=vp*vec4(q.x,sol,q.y,1.);}";
var FT = L + "in vec2 q;uniform vec3 c1,c2,c3;uniform float bandes[16],niveau,ray;out vec4 o;void main(){float r=length(q),k=r/1.15,f=fract(k),w=fwidth(k);int i=int(min(k,15.));float b=bandes[i],a=smoothstep(.0,w*1.5,f)*smoothstep(.36+.5*b+w,.36+.5*b,f);vec3 t=i%3==0?c1:i%3==1?c2:c3,n=vec3(.11,.051,.078);" +
  "float lum=exp(-r*.13)*(.46+.5*b);o=vec4(n+t*a*lum+c1*.34*exp(-r*r*.03)*(.6+niveau),1.);o.rgb=mix(n,o.rgb,smoothstep(23.,11.,r));}";
var P, Q, vao, vide, tampon, tex = null, inst = new Float32Array(N * 8);
function monter() {
  P = E.lumiere.programme(gl, VS, FS); Q = E.lumiere.programme(gl, VT, FT);
  var h = [0.5, 0.775, 0.028], f = [], ax, sg, i; // un pavé : 6 faces, 2 triangles chacune
  for (ax = 0; ax < 3; ax++) for (sg = -1; sg < 2; sg += 2) for (i = 0; i < 6; i++) { var c = [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]][i], p = [0, 0, 0], n = [0, 0, 0]; n[ax] = sg; p[ax] = sg * h[ax]; p[(ax + 1) % 3] = c[0] * h[(ax + 1) % 3]; p[(ax + 2) % 3] = c[1] * h[(ax + 2) % 3]; f.push(p[0], p[1], p[2], n[0], n[1], n[2]); }
  vide = gl.createVertexArray(); vao = gl.createVertexArray(); gl.bindVertexArray(vao);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(f), gl.STATIC_DRAW); [0, 1].forEach(function (k) { gl.enableVertexAttribArray(k); gl.vertexAttribPointer(k, 3, gl.FLOAT, false, 24, k * 12); });
  tampon = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, tampon); gl.bufferData(gl.ARRAY_BUFFER, inst.byteLength, gl.DYNAMIC_DRAW); [2, 3].forEach(function (k) { gl.enableVertexAttribArray(k); gl.vertexAttribPointer(k, 4, gl.FLOAT, false, 32, (k - 2) * 16); gl.vertexAttribDivisor(k, 1); });
  gl.bindVertexArray(null); gl.enable(gl.DEPTH_TEST);
  tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([43, 20, 32, 255])); if (planche) deposer();
}
var planche = null;
function deposer() { gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, planche); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); var a = gl.getExtension("EXT_texture_filter_anisotropic"); if (a) gl.texParameterf(gl.TEXTURE_2D, a.TEXTURE_MAX_ANISOTROPY_EXT, 4); }
try { monter(); } catch (e) { console.warn("panier.js : shader refusé", e.message); return repli("shader refusé"); }
api.mode = "webgl2";

/* Une diapositive = position, lacet, tangage, échelle ; elle glisse vers sa place, chacune à son allure */
var pos = T.map(function (s) { var a = s.i * 2.4; return [Math.cos(a) * 14, 6 + (s.i % 7), Math.sin(a) * 14, a, 0, 0.6]; }), but = [0, 0, 0, 0, 0, 1], rot = 0, rotV = 0, tour = DECS.map(function () { return 0.5; });
var cam = [0, 3.4, 14, 0, 0.6, 0], vp = new Float32Array(16), souris = [0, 0], tenue = null, plein = false, raf = 0, avant = 0, vue = false, agite = 0, W = 0, H = 0;
function place(k, rang) { // but de la diapositive k ; rang : sa place dans l'ordre
  var s = T[k], leve = k === ordre[sel], a, r, b = et.bandes[k % 16] * (S.reduit() ? 0 : 1);
  if (api.rangement === "panier") {
    a = mod(rang - rot + N / 2, N) - N / 2; a = a / N * TAU; r = 5.6; but[0] = Math.sin(a) * r; but[1] = b * 0.9; but[2] = Math.cos(a) * r; but[3] = a + 0.8; but[4] = 0; but[5] = 1;
    if (leve) { but[0] = 0; but[1] = 2.05 + b * 0.2; but[2] = 7.1; but[3] = 0; but[5] = 1.95; }
  } else if (api.rangement === "decennies") {
    var d = DECS.indexOf(s.dec), l = rangees[d], j = l.indexOf(k); r = Math.max(2.3, l.length * 0.66 / TAU); a = (j - (l.length - 1) * tour[d]) * 0.66 / r;
    if (Math.abs(a) > Math.PI) a = Math.PI; but[0] = Math.sin(a) * r; but[1] = 3.6 - d * 1.16 + b * 0.25; but[2] = Math.cos(a) * r - 1; but[3] = a; but[4] = 0; but[5] = 0.6;
    if (leve) { but[0] = 0; but[1] = Math.min(but[1], 1.7); but[2] = r + 2.6; but[3] = 0; but[5] = 1.25; }
  } else {
    but[0] = s.x * 7.4; but[1] = 0.7 + s.y * 3.5 + b * 0.3; but[2] = ((k * 0.618) % 1) * 2.4 - 1.2; but[3] = -s.x * 0.35; but[4] = 0; but[5] = 0.62;
    if (leve) { but[2] = 4.6; but[0] *= 0.72; but[1] = 0.7 + s.y * 2.2; but[3] = 0; but[5] = 1.3; }
  }
}
function matrice() { // perspective × regard
  var asp = W / Math.max(1, H), f = 1 / Math.tan(0.3), ex = cam[0], ey = cam[1], ez = cam[2], zx = ex - cam[3], zy = ey - cam[4], zz = ez - cam[5], l = Math.hypot(zx, zy, zz); zx /= l; zy /= l; zz /= l;
  var xx = zz, xz = -zx, m = Math.hypot(xx, xz); xx /= m; xz /= m; var yx = zy * xz, yy = zz * xx - zx * xz, yz = -zy * xx, n = 0.5, F = 80, A = -(F + n) / (F - n), B = -2 * F * n / (F - n), tx = -(xx * ex + xz * ez), ty = -(yx * ex + yy * ey + yz * ez), tz = -(zx * ex + zy * ey + zz * ez);
  vp.set([xx * f / asp, yx * f, zx * A, -zx, 0, yy * f, zy * A, -zy, xz * f / asp, yz * f, zz * A, -zz, tx * f / asp, ty * f, tz * A + B, -tz]);
}
function ecran(x, y, w) { var q = vp[3] * x + vp[7] * y + vp[11] * w + vp[15]; return [(vp[0] * x + vp[4] * y + vp[8] * w + vp[12]) / q * 0.5 + 0.5, 0.5 - (vp[1] * x + vp[5] * y + vp[9] * w + vp[13]) / q * 0.5, q]; }
function viser(cx, cy) { // la diapositive sous le point : ses quatre coins projetés, la plus proche gagne
  var r = cv.getBoundingClientRect(), x = (cx - r.left) / r.width, y = (cy - r.top) / r.height, best = -1, bd = 1e9;
  for (var k = 0; k < N; k++) {
    var p = pos[k], c = Math.cos(p[3]) * 0.5 * p[5], s = Math.sin(p[3]) * 0.5 * p[5], h = 0.775 * p[5], q = [ecran(p[0] - c, p[1] - h, p[2] + s), ecran(p[0] + c, p[1] - h, p[2] - s), ecran(p[0] + c, p[1] + h, p[2] - s), ecran(p[0] - c, p[1] + h, p[2] + s)], plus = 0, moins = 0, prof = 0;
    for (var j = 0; j < 4; j++) { var a = q[j], b = q[(j + 1) % 4], v = (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]); if (v > 0) plus++; else moins++; prof += a[2]; }
    if ((plus === 4 || moins === 4) && prof < bd) { bd = prof; best = k; }
  }
  return best;
}
api.viser = viser; api.centre = function (k) { var r = cv.getBoundingClientRect(), p = pos[k], e = ecran(p[0], p[1], p[2]); return [r.left + e[0] * r.width, r.top + e[1] * r.height]; };
function rgb(h) { return S.hexRgb(h).map(function (v) { return v / 255; }); }
function taille() { var d = Math.min(window.devicePixelRatio || 1, (E.palier || 0) >= 1 ? 1 : 1.5), w = Math.round(cv.clientWidth * d), h = Math.round(cv.clientHeight * d); if (w !== W || h !== H) { cv.width = W = w; cv.height = H = h; } }
function peindre(now) {
  var dt = Math.min(0.05, (now - avant) / 1000) || 0.016, net = S.reduit(), k, j, reste = 0, etroit = Math.max(1, 0.98 / (cv.clientWidth / Math.max(1, cv.clientHeight))); avant = now;
  if (plein && !net) { rot += dt * 0.32; choisir(mod(Math.round(rot), N), true); }
  else if (!tenue) { rot += rotV * dt; rotV *= Math.exp(-dt * 4); if (Math.abs(rotV) < 2) { rotV = 0; var e = Math.round(rot) - rot; rot += e * (net ? 1 : Math.min(1, dt * 9)); reste += Math.abs(e); } if (mod(Math.round(rot), N) !== sel) choisir(mod(Math.round(rot), N), true); }
  var d = DECS.indexOf(T[ordre[sel]].dec), lr = rangees[d]; tour[d] += (lr.indexOf(ordre[sel]) / Math.max(1, lr.length - 1) - tour[d]) * (net ? 1 : Math.min(1, dt * 6));
  ordre.forEach(function (i, rang) {
    var p = pos[i], v = net ? 1 : 1 - Math.exp(-dt * (tenue || rotV ? 14 : 5 + (i * 7 % 10) * 0.5)); place(i, rang);
    for (j = 0; j < 6; j++) { var q = but[j] - p[j]; if (j === 3) q = mod(q + Math.PI, TAU) - Math.PI; p[j] += q * v; reste += Math.abs(q); }
    var o = i * 8; inst[o] = p[0]; inst[o + 1] = p[1]; inst[o + 2] = p[2]; inst[o + 3] = p[3]; inst[o + 4] = p[4]; inst[o + 5] = p[5]; inst[o + 6] = i; inst[o + 7] = i === ordre[sel] ? 1 : 0;
  });
  var haut = { panier: [5, 14.2, 0.55], decennies: [2.6, 15.6, 0.45], proches: [1.4, 13.6, 0.6] }[api.rangement], va = [souris[0] * 1.6, haut[0] - souris[1] * 1.1, haut[1] * etroit, 0, haut[2], 0];
  for (j = 0; j < 6; j++) { var g = va[j] - cam[j]; cam[j] += g * (net ? 1 : Math.min(1, dt * 3.5)); reste += Math.abs(g); }
  taille(); matrice(); var cs = et.couleurs().map(rgb), s = T[ordre[sel]];
  gl.viewport(0, 0, W, H); gl.clearColor(0.11, 0.051, 0.078, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  gl.useProgram(Q.pg); gl.bindVertexArray(vide); gl.depthMask(false); gl.uniformMatrix4fv(gl.getUniformLocation(Q.pg, "vp"), false, vp); Q.poser({ sol: [api.rangement === "panier" ? -0.8 : -3.9], c1: rgb(S.lumineux(s.c1)), c2: cs[0], c3: cs[1], bandes: et.bandes, niveau: [et.niveau || 0] }); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.depthMask(true);
  gl.useProgram(P.pg); gl.bindVertexArray(vao); gl.bindTexture(gl.TEXTURE_2D, tex); gl.bindBuffer(gl.ARRAY_BUFFER, tampon); gl.bufferSubData(gl.ARRAY_BUFFER, 0, inst); gl.uniformMatrix4fv(gl.getUniformLocation(P.pg, "vp"), false, vp); P.poser({ oeil: cam.slice(0, 3), c1: cs[0], c2: cs[1], niveau: [et.niveau || 0] });
  gl.drawArraysInstanced(gl.TRIANGLES, 0, 36, N); gl.bindVertexArray(null); api.images++; return reste;
}
function boucle(now) { raf = 0; if (!vue || D.hidden || api.mode !== "webgl2") return; var r = peindre(now); if (r > 0.02) agite = now; if (plein || tenue || et.niveau || now - agite < 200) raf = requestAnimationFrame(boucle); }
function lancer() { agite = performance.now(); if (!raf && vue && api.mode === "webgl2") { avant = agite; raf = requestAnimationFrame(boucle); } }
api.tourne = function () { return !!raf; };

function choisir(n, glisse) {
  sel = mod(n, N); var s = T[ordre[sel]], age = S.age(s); if (!glisse) { var e = mod(sel - rot + N / 2, N) - N / 2; rot += e; rotV = 0; }
  fiche.querySelector("b").textContent = s.titre; fiche.querySelector(".tampon").textContent = S.quand(s); fiche.querySelector(".pn-age").textContent = [S.fiche(s), age].filter(Boolean).join(" · "); lien.href = S.lien(s); lien.setAttribute("aria-label", "Ouvrir : " + s.titre);
  clearTimeout(choisir.t); if (!plein) choisir.t = setTimeout(function () { dit.textContent = s.titre + ", " + S.quand(s); }, 500);
}
api.aller = function (n) { choisir(n); lancer(); };
api.ranger = function (r) {
  if (!ORDRES[r]) return; var k = ordre[sel]; api.rangement = r; ordre = ORDRES[r]; rot = sel = ordre.indexOf(k); choisir(sel);
  z.querySelectorAll("[data-r]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-r") === r)); }); lancer();
};
var horloge = 0;
api.plein = function (v) {
  if (api.mode !== "webgl2") return; plein = !!v; z.classList.toggle("plein", plein); clearInterval(horloge);
  function dire() { var d = new Date(); heure.textContent = d.getHours() + "\xa0h\xa0" + ("0" + d.getMinutes()).slice(-2); } if (plein) { api.ranger("panier"); dire(); horloge = setInterval(dire, 1000); vue = true; } lancer();
};
z.addEventListener("click", function (e) { var b = e.target.closest("[data-r],[data-pas]"); if (!b) return; if (b.hasAttribute("data-r")) api.ranger(b.getAttribute("data-r")); else api.aller(sel + +b.getAttribute("data-pas")); });
cv.addEventListener("keydown", function (e) {
  if (e.key === "Enter") { e.preventDefault(); S.voir(T[ordre[sel]]); return; }
  var p = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1, PageDown: 10, PageUp: -10 }[e.key]; if (e.key === "Home") p = -sel; if (e.key === "End") p = N - 1 - sel; if (p == null) return; e.preventDefault(); api.aller(sel + p);
});
/* Tirer fait tourner ; un clic lève la diapositive visée, un second l'ouvre */
cv.addEventListener("pointerdown", function (e) { if (e.button) return; tenue = { x: e.clientX, x0: e.clientX, y0: e.clientY, t: e.timeStamp }; rotV = 0; cv.setPointerCapture(e.pointerId); lancer(); });
cv.addEventListener("pointermove", function (e) {
  var r = cv.getBoundingClientRect(); souris = [(e.clientX - r.left) / r.width * 2 - 1, (e.clientY - r.top) / r.height * 2 - 1];
  if (tenue) { var dx = e.clientX - tenue.x, dt = Math.max(1, e.timeStamp - tenue.t) / 1000, pas = -dx / r.width * (api.rangement === "panier" ? 34 : 24); rot += pas; rotV = Math.max(-60, Math.min(60, rotV * 0.6 + pas / dt * 0.4)); tenue.x = e.clientX; tenue.t = e.timeStamp; }
  else { var k = viser(e.clientX, e.clientY); if (k >= 0) { cv.setAttribute("data-i", k); cv.setAttribute("data-curseur", k === ordre[sel] ? "↗ Ouvrir" : "↥ Lever"); } else { cv.removeAttribute("data-i"); cv.setAttribute("data-curseur", "↔ Tourner"); } }
  lancer();
});
function lacher(e) { if (!tenue) return; var clic = Math.hypot(e.clientX - tenue.x0, e.clientY - tenue.y0) < 6; tenue = null; if (S.reduit()) rotV = 0; if (clic && e.type === "pointerup") { rotV = 0; var k = viser(e.clientX, e.clientY); if (k >= 0) { if (k === ordre[sel]) S.voir(T[k]); else api.aller(ordre.indexOf(k)); } } lancer(); }
cv.addEventListener("pointerup", lacher); cv.addEventListener("pointercancel", lacher);
cv.addEventListener("pointerleave", function () { souris = [0, 0]; lancer(); });
["naissance", "palier", "ambiance", "visibilitychange"].forEach(function (n) { D.addEventListener(n, function () { if (n === "naissance") choisir(sel, true); lancer(); }); });
addEventListener("resize", lancer); D.addEventListener("son", lancer); addEventListener("storage", function (e) { if (e.key === "piste" || e.key === "lecture") lancer(); }); // une musique joue ailleurs : le panier suit
cv.addEventListener("webglcontextlost", function (e) { e.preventDefault(); cancelAnimationFrame(raf); raf = 0; api.mode = "perdu"; });
cv.addEventListener("webglcontextrestored", function () { try { monter(); api.mode = "webgl2"; lancer(); } catch (e) { repli("restauration impossible"); } });
new IntersectionObserver(function (es) {
  vue = es[0].isIntersecting || plein; if (!vue) return; lancer();
  if (!planche && !api.charge) { api.charge = true; S.script(S.R + "_site/atlas.js", function (ok) { if (!ok) return repli("atlas.js absent"); var im = new Image(); im.onload = function () { planche = im; api.pret = true; if (api.mode === "webgl2") { deposer(); lancer(); } }; im.src = window.ATLAS.src; window.ATLAS.src = ""; }); }
}, { rootMargin: "300px" }).observe(z);
var h = D.querySelectorAll(".projection")[1]; choisir(h ? ordre.indexOf(+h.getAttribute("data-i")) : 0); // le panier commence par l'image du milieu de l'accueil
})();
