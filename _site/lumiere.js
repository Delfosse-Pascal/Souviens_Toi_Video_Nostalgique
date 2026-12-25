/* Diachrome : la lumière du salon (WebGL2). Dans #zone-mur (accueil, fiches) : le papier peint à ronds des années 70, qui ondule sous la chaleur du faisceau et dont chaque rond gonfle avec sa bande du son ; l'image projetée (#zone-toile) l'éclaire. Ailleurs : le même mur en filigrane, 16 % au plus, et un faisceau qui vise la souris. Repli : aurore CSS. */
(function () {
"use strict";
var D = document, H = D.documentElement, E = window.EFFETS = window.EFFETS || {}, cv = D.getElementById("lumiere");
function quand(q) { return !!(window.matchMedia && matchMedia(q).matches); }
function rien() {}
var REDUIT = quand("(prefers-reduced-motion: reduce)"), api = E.lumiere = { mode: "aurore", echelle: 1, ips: 0, couleurs: [], images: 0, fige: false, figer: rien, reprendre: rien,
  BRUIT: "float h1(vec2 q){return fract(sin(dot(q,vec2(12.9898,78.233)))*43758.5453);}float bruit(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1.,0.)),f.x),mix(h1(i+vec2(0.,1.)),h1(i+1.),f.x),f.y);}",
  programme: function (gl, vs, fs) { // rend aussi poser({ uniforme: valeurs })
    var pg = gl.createProgram(), U = {}, i, a;
    [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]].forEach(function (x) { var s = gl.createShader(x[0]); gl.shaderSource(s, x[1]); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); gl.attachShader(pg, s); });
    gl.linkProgram(pg); if (!gl.getProgramParameter(pg, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(pg)); gl.useProgram(pg);
    for (i = gl.getProgramParameter(pg, gl.ACTIVE_UNIFORMS); i--;) { a = gl.getActiveUniform(pg, i); U[a.name.replace("[0]", "")] = [gl.getUniformLocation(pg, a.name), "uniform" + (a.type === gl.FLOAT ? 1 : a.type - gl.FLOAT_VEC2 + 2) + "fv"]; }
    return { pg: pg, poser: function (v) { for (var n in v) if (U[n]) gl[U[n][1]](U[n][0], v[n]); } };
  } };
var peint = false; // mur-peint : le moteur dessine le mur ; sinon site.css garde un fond de nuit sous le texte clair
function aurore(raison) { peint = false; H.classList.add("lumiere-aurore"); H.classList.remove("mur-peint"); api.mode = "aurore"; api.raison = raison; }
if (!cv || !(window.MODULES || {}).lumiere) return aurore("module absent");
if (quand("(prefers-contrast: more)") || quand("(forced-colors: active)")) return aurore("contraste renforcé");
if (window.CAPACITES && CAPACITES.webgl2 === false) return aurore("WebGL2 absent");

var VS = "#version 300 es\nvoid main(){gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.);}";
var FS = "#version 300 es\nprecision highp float;uniform vec2 res,ptr;uniform float temps,defil,niveau,haut,ech,bandes[16];uniform vec3 clic,fond,c1,c2,c3;uniform vec4 zone,toile;out vec4 o;" + api.BRUIT + [
"const vec3 NUIT=vec3(.11,.051,.078);",
"float lum(vec3 c){return dot(pow(max(c,0.),vec3(2.2)),vec3(.2126,.7152,.0722));}",
"float rect(vec2 p,vec4 r){vec2 d=abs(p-r.xy-r.zw*.5)-r.zw*.5;return length(max(d,0.))+min(max(d.x,d.y),0.);}",
// un rond par carreau : anneaux emboîtés, chacun nourri par une bande ; ch : chaleur
"vec3 papier(vec2 q,float ch,float t,float w){q+=ch*.055*vec2(sin(q.y*5.+t*1.7),cos(q.x*5.-t*1.3));vec2 id=floor(q),f=fract(q)-.5;float b=bandes[int(mod(id.x*5.+id.y*3.+160.,16.))],r=length(f)*2./(1.+.20*b+.07*ch*sin(t*1.3+id.x+id.y*1.7)),pair=mod(id.x+id.y,2.);",
  "vec3 a1=mix(c1,c2,.16),k1=mix(a1,c2,pair),k2=mix(c2,c3,pair),c=mix(NUIT*1.25,c3*.42,smoothstep(1.17-w,1.17+w,r));",
  "c=mix(c,k2*.62,smoothstep(.97+w,.97-w,r));c=mix(c,NUIT,smoothstep(.76+w,.76-w,r));c=mix(c,k1*.92,smoothstep(.62+w,.62-w,r));c=mix(c,k2*.45,smoothstep(.36+w,.36-w,r));return mix(c,mix(k1,vec3(1.,.96,.85),.35),smoothstep(.17+w,.17-w,r));}",
// le faisceau : un cône entre la lampe et sa cible, plein de poussière qui monte
"float cone(vec2 px,vec2 s,vec2 c,float large){vec2 d=c-s,p=px-s;float l=max(length(d),1.),u=dot(p,d)/(l*l),q=abs(p.x*d.y-p.y*d.x)/l,e=large*max(u,.02);return smoothstep(e,e*.55,q)*smoothstep(0.,.05,u)*smoothstep(1.25,.8,u);}",
"float poudre(vec2 p,float t){float v=0.;for(int k=0;k<3;k++){float f=float(k);vec2 q=p/(ech*(46.+f*28.))+vec2(sin(t*.11+f)*1.4,t*(.10+f*.05)),id=floor(q),g=fract(q)-.5,h=vec2(h1(id+f*7.),h1(id+f*13.+3.))-.5;v+=smoothstep(.05,.0,length(g-h*.7))*(.4+.6*sin(t*(.6+h.x)+h.y*20.));}return max(v,0.);}",
"void main(){vec2 px=vec2(gl_FragCoord.x,res.y-gl_FragCoord.y);float t=temps,s=min(res.x,res.y),car=132.*ech,w=2.6/car;",
"vec2 e=(px-ptr)/s,lampe=vec2(res.x*.5,70.*ech);float pr=ptr.x>0.?exp(-dot(e,e)*22.):0.;",
"float r=clic.z<1.?length(px-clic.xy)/s:9.,onde=clic.z<1.?exp(-pow((r-clic.z*.42)*22.,2.))*(1.-clic.z)+.3*exp(-r*8.)*pow(1.-clic.z,3.):0.;", // la chaleur du clic s'écarte en rond
"vec2 a=px-zone.xy,q=vec2(px.x-res.x*.5,px.y+haut)/car;",
"if(zone.w>0.&&a.x>=0.&&a.y>=0.&&a.x<zone.z&&a.y<zone.w){",
  "vec2 ct=toile.xy+toile.zw*.5;float d=rect(px,toile)/s,pres=exp(-max(d,0.)*5.5),ch=clamp(pres*.9+pr*.8+onde,0.,1.6);vec3 m=papier(q,ch,t,w);",
  "float f=cone(px,lampe,ct,max(toile.z,toile.w)*.62),flou=fbm2(px/(ech*170.)+vec2(0.,t*.12));",
  "vec3 c=mix(NUIT*.72,m,.30+.95*pres+.45*pr+.5*onde+.25*niveau);c+=c1*pres*.16+mix(c1,vec3(1.,.93,.78),.5)*f*(.07+.16*flou+.5*poudre(px,t));c+=vec3(1.,.72,.3)*exp(-length(px-lampe)/(ech*90.))*(.35+.4*niveau+.05*sin(t*9.)*sin(t*5.3));",
  // là où l'on lit, la luminance est plafonnée ; elle monte seulement du côté de l'image où il n'y a pas de texte
  "float cote=sign(ct.x-zone.x-zone.z*.5),loin=abs(ct.x-zone.x-zone.z*.5)/zone.z,bord=cote>0.?px.x-toile.x:toile.x+toile.z-px.x,libre=loin>.06?smoothstep(-52.*ech,60.*ech,bord):smoothstep(22.*ech,0.,rect(px,toile)),cap=mix(.045,.30,libre*libre),l;c=mix(mix(c,NUIT,.42),c,libre);l=lum(c);",
  "if(l>cap)c*=pow(cap/l,1./2.2);o=vec4(clamp(c+(h1(px*.71+t)-.5)*.012,0.,1.),1.);return;}",
"float f=ptr.x>0.?cone(px,vec2(res.x*.5,40.*ech),ptr,s*.13):0.,ch=clamp(pr+onde,0.,1.4),bas=smoothstep(.62,1.,px.y/res.y);vec3 m=papier(q,ch,t,w);",
"float v=clamp(.30+pr*.7+f*(.45+1.4*poudre(px,t))+onde*.9+bas*(.25+.5*bandes[int(clamp(px.x/res.x*16.,0.,15.))]),0.,1.);o=vec4(mix(fond,mix(m,c1,.45*clamp(f+pr,0.,1.)),.16*v),1.);}"].join("\n").replace("float cone(", "float fbm2(vec2 p){return .6*bruit(p)+.3*bruit(p*2.1+3.)+.1*bruit(p*4.3);}\nfloat cone(");

var gl = null, u;
try { gl = cv.getContext("webgl2", { alpha: false, antialias: false, depth: false, powerPreference: "low-power" }); } catch (e) { gl = null; }
if (!gl) return aurore("contexte WebGL2 refusé");
function allumer() { u = api.programme(gl, VS, FS); api.mode = "webgl2"; H.classList.remove("lumiere-aurore"); }
try { allumer(); } catch (e) { console.warn("lumiere.js : shader refusé", e.message); return aurore("shader refusé"); }
var dbg = gl.getExtension("WEBGL_debug_renderer_info"); api.rendu = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : "";

function rgb(h) { h = String(h || "#000000").trim(); return h.charAt(0) === "#" ? [1, 3, 5].map(function (j) { return parseInt(h.substr(j, 2), 16) / 255; }) : (h.match(/[\d.]+/g) || [0, 0, 0]).slice(0, 3).map(function (v) { return v / 255; }); }
function vers(a, b, v) { a.forEach(function (x, i) { a[i] += (b[i] - x) * v; }); }
var c1 = [0.94, 0.66, 0], c2 = [0.78, 0.22, 0.11], c3 = [0.29, 0.23, 0.61], fond = [0.11, 0.05, 0.08], niv = 0, ptr = [-999, -999], ptrV = [-999, -999], clic = [-999, -999], tClic = 0, VIDE = new Float32Array(16);
var t0 = performance.now(), tFige = REDUIT ? 12 : null, raf = 0, dernier = 0, visible = true, echelle = 1, W = 0, Hh = 0, L = innerWidth, doux = new Float32Array(16), mesures = [];
function lireFond() { fond = rgb(getComputedStyle(H).getPropertyValue("--fond")); }
function taille() {
  var dpr = Math.min(window.devicePixelRatio || 1, 1.5) * echelle; L = cv.clientWidth || innerWidth; W = Math.max(1, Math.round(L * dpr)); Hh = Math.max(1, Math.round(innerHeight * dpr));
  if (cv.width !== W || cv.height !== Hh) { cv.width = W; cv.height = Hh; } api.echelle = echelle;
}
function peindre() { if (api.mode === "webgl2") image(performance.now()); }
function palier() {
  var p = E.palier || 0; echelle = p >= 2 ? 0.5 : p === 1 ? 0.75 : 1; taille(); if (api.perdu) return;
  if (p >= 3) { peindre(); aurore("garde-fou P3"); } else if (api.raison === "garde-fou P3") { api.raison = ""; H.classList.remove("lumiere-aurore"); api.mode = "webgl2"; demarrer(); }
  if (!raf) peindre();
}
function image(now) {
  var et = E.etat, fixe = tFige != null, t = fixe ? tFige : (now - t0) / 1000 + 12, dt = Math.min(0.1, (now - (dernier || now)) / 1000), k = api.images, ba = et && et.niveau && !REDUIT ? et.bandes : VIDE, i;
  if (et) {
    var cs = api.couleurs = et.couleurs(), lisse = fixe || !k ? 1 : Math.min(1, dt * 6); // fondu d'environ 500 ms
    vers(c1, rgb(cs[0]), lisse); vers(c2, rgb(cs[1]), lisse); vers(c3, rgb(cs[2] || cs[0]), lisse); niv += ((REDUIT ? 0 : et.niveau || 0) - niv) * 0.3;
  }
  if (!REDUIT) vers(ptrV, ptr, 0.15);
  var sx = W / L, sy = Hh / innerHeight, hs = H.scrollHeight - innerHeight;
  var z = D.getElementById("zone-mur"), r = z && z.getBoundingClientRect(), vu = r && r.bottom > 0 && r.top < innerHeight && r.width, tl = vu && D.getElementById("zone-toile"), b = tl ? tl.getBoundingClientRect() : r;
  function boite(x) { return [x.left * sx, x.top * sy, x.width * sx, x.height * sy]; }
  for (i = 0; i < 16; i++) doux[i] += (ba[i] - doux[i]) * (fixe || !k ? 1 : ba[i] > doux[i] ? 0.35 : 0.08); // monte vite, retombe lentement : aucun clignotement
  gl.viewport(0, 0, W, Hh);
  u.poser({ res: [W, Hh], temps: [t], defil: [hs > 0 && !REDUIT ? scrollY / hs : 0], niveau: [niv], ptr: [ptrV[0] * sx, ptrV[1] * sy], clic: [clic[0] * sx, clic[1] * sy, fixe || !tClic ? 9 : (now - tClic) / 1100],
    fond: fond, c1: c1, c2: c2, c3: c3, bandes: doux, zone: vu ? boite(r) : [0, 0, 0, 0], toile: vu ? boite(b) : [0, 0, 0, 0], haut: [scrollY * sy], ech: [sx] });
  gl.drawArrays(gl.TRIANGLES, 0, 3); if (!api.images++ || !peint) { peint = true; H.classList.add("mur-peint"); } dernier = now;
}
function boucle(now) {
  raf = 0; if (D.hidden || !visible || api.mode !== "webgl2") return;
  if (!(E.etat && E.etat.veille) || now - dernier >= 32) { image(now); mesures.push(now); while (now - mesures[0] > 1000) mesures.shift(); api.ips = mesures.length; } // 30 i/s en veille
  raf = requestAnimationFrame(boucle);
}
function demarrer() { if (!raf && !api.fige && !REDUIT && api.mode === "webgl2") raf = requestAnimationFrame(boucle); }
function arreter() { cancelAnimationFrame(raf); raf = 0; }

D.addEventListener("palier", palier);
addEventListener("resize", function () { taille(); if (!raf) peindre(); });
D.addEventListener("pointermove", function (e) { ptr = [e.clientX, e.clientY]; }, { passive: true });
D.addEventListener("pointerdown", function (e) { clic = [e.clientX, e.clientY]; tClic = performance.now(); }, { passive: true });
D.addEventListener("ambiance", function () { var fin = performance.now() + 700; (function f() { lireFond(); if (!raf) peindre(); if (performance.now() < fin) requestAnimationFrame(f); })(); }); // --fond glisse en 500 ms
D.addEventListener("visibilitychange", demarrer);
new IntersectionObserver(function (es) { visible = es[0].isIntersecting; demarrer(); }).observe(cv);
cv.addEventListener("webglcontextlost", function (e) { e.preventDefault(); arreter(); aurore("contexte perdu"); api.perdu = true; });
cv.addEventListener("webglcontextrestored", function () { try { allumer(); api.perdu = false; palier(); demarrer(); } catch (e) { aurore("restauration impossible"); } });
api.figer = function (t) { api.fige = true; tFige = t; arreter(); peindre(); };
api.reprendre = function () { api.fige = false; tFige = null; demarrer(); };
api.perdre = function () { var x = gl.getExtension("WEBGL_lose_context"); if (x) { x.loseContext(); api.retrouver = function () { x.restoreContext(); }; } };

lireFond(); palier();
// mouvement réduit : image figée, repeinte au défilement, au changement de thème et quand on marche
if (REDUIT) { api.fige = true; setTimeout(function () { lireFond(); peindre(); }, 300); addEventListener("scroll", peindre, { passive: true }); } else demarrer();
})();
