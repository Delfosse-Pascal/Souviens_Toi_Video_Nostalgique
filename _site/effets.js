/* Diachrome : spectre vivant, âges, projections de l'accueil, salle d'écoute, mur, souvenir du jour, spectacle, allumage, veille, garde-fou. Le grand panier et l'écran des fiches ont leur fichier : panier, projection. */
(function () {
"use strict";
var D = document, H = D.documentElement, S = window.SITE;
if (!S || H.hasAttribute("data-lecteur")) return;
var MOD = window.MODULES || {}, CAP = window.CAPACITES || {}, T = S.tous, REM = T.filter(function (s) { return s.num !== "119"; }), PAGE = H.getAttribute("data-page") || "";
var E = window.EFFETS = window.EFFETS || {}, esc = S.esc, reduit = S.reduit;
function $(id) { return D.getElementById(id); }
function nb(n) { return n.toLocaleString("fr-FR"); }
function cite(t) { return "«\xa0" + t + "\xa0»"; }
function pluriel(n, mot) { return nb(n) + "\xa0" + mot + (n > 1 ? "s" : ""); }
function remarquable() { return REM[Math.floor(Math.random() * REM.length)]; }

/* État partagé avec le moteur de lumière */
var etat = E.etat = { souvenir: null, vedette: null, joue: null, lueur: "", bandes: new Float32Array(16), niveau: 0, veille: 0 };
etat.courant = function () { return etat.joue || etat.vedette || etat.souvenir; };
etat.couleurs = function () {
  var s = etat.courant(), cs = H.style, g = ["--g1", "--g2", "--g3"].map(function (n) { return cs.getPropertyValue(n).trim() || "#f0a800"; });
  if (etat.joue && etat.lueur) return [etat.lueur, s.c1, s.c2]; // la lampe a la couleur de l’image affichée
  if (s && (S.lire("cameleon") === "1" || etat.joue)) return [s.c1, s.c2, s.c3];
  return s ? [g[0], g[1], s.c1] : g; // la palette garde la main ; le souvenir regardé teinte une couleur sur trois
};
var dernierC = "";
function majCouleurs() { var c = etat.couleurs(), k = c.join(); if (k !== dernierC) { dernierC = k; c.forEach(function (v, j) { H.style.setProperty("--c" + (j + 1), v); }); } }
D.addEventListener("ambiance", majCouleurs); E.majCouleurs = majCouleurs;

/* Spectre vivant : la seule boucle d'image de la lecture */
var spectre = E.spectre = { bandes: etat.bandes, audio: null, son: null, sp: null, trame: -1, images: 0 }, bouclage = 0;
function suivre(audio, s) {
  var neuf = spectre.son !== s; spectre.audio = audio; spectre.son = s; // avant S.spectre, qui répond tout de suite si le paquet est déjà là
  if (neuf) { spectre.sp = null; etat.bandes.fill(0); S.spectre(s, function (sp) { if (spectre.son === s) spectre.sp = sp; }); }
  etat.joue = s; majCouleurs(); media(s);
  if (!bouclage) bouclage = requestAnimationFrame(boucleSpectre);
}
/* Platine d'une autre fenêtre : ses bandes sont recalculées ici */
var distant = null;
function lireDistant() {
  var v = null; try { v = JSON.parse(S.lire("piste") || "null"); } catch (e) { v = null; }
  var s = v && S.lire("lecture") === "1" ? S.musique(v.sp) : null;
  if (!s || v.n !== s.nom) { distant = null; return; } // le lecteur d'un autre site
  distant = { s: s, t: +v.t || 0, at: +v.at || Date.now(), sp: distant && distant.s === s ? distant.sp : null };
  S.spectre(s, function (sp) { if (distant && distant.s === s) distant.sp = sp; });
  if (!bouclage) bouclage = requestAnimationFrame(boucleSpectre);
}
addEventListener("storage", function (e) { if (e.key === "piste" || e.key === "lecture") lireDistant();
  if (e.key === "musique-ici" || e.key === "lecture" && e.newValue === "1") { D.querySelectorAll(".piste audio, .ecran video").forEach(function (a) { a.pause(); }); if (spectre.audio) spectre.audio.pause(); } // une seule musique à la fois, toutes fenêtres confondues ; la petite télé a emporté sa vidéo hors de la page
});
E.distant = function () { return distant && { id: distant.s.id, pret: !!distant.sp }; };
var posees = {};
function poser(n, v) { v = v.toFixed(2); if (posees[n] !== v) { posees[n] = v; H.style.setProperty(n, v); } } // chaque écriture recalcule tous les styles
function boucleSpectre() {
  bouclage = 0;
  var a = spectre.audio, s = spectre.son, sp = null, t = 0;
  if (a && !a.paused && !a.ended) { sp = spectre.sp; t = a.currentTime; }
  else if (distant) { s = distant.s; sp = distant.sp; t = distant.t + (Date.now() - distant.at) / 1000; }
  else {
    etat.niveau = 0; etat.bandes.fill(0); poser("--niveau", 0);
    etat.lueur = ""; if (etat.joue) { etat.joue = null; majCouleurs(); }
    return;
  }
  if (etat.joue !== s) { etat.joue = s; majCouleurs(); }
  if (sp) {
    spectre.trame = S.bandesA(sp, t, etat.bandes);
    var b = etat.bandes, niv = 0; for (var j = 0; j < 16; j++) niv += b[j];
    etat.niveau = niv / 16; spectre.images++; E.suivi = t;
    var lu = sp.l ? "#" + sp.l.substr(Math.min(sp.l.length / 6 - 1, Math.floor(t * 2)) * 6, 6) : ""; if (lu !== etat.lueur) { etat.lueur = lu; majCouleurs(); }
    poser("--niveau", reduit() ? 0 : etat.niveau);
    if (!reduit()) { var dq = spectre.images % 3 === 0 && D.querySelector(".piste.joue .disque canvas"); if (dq) S.rond(dq, s, b); }
  }
  if (!bouclage) bouclage = requestAnimationFrame(boucleSpectre);
}
E.suivre = suivre;
function media(s) { if (navigator.mediaSession && window.MediaMetadata) navigator.mediaSession.metadata = new MediaMetadata({ title: s.nom || s.titre, artist: "Diachrome", album: s.musique ? "La salle d’écoute" : S.quand(s) }); }
if (navigator.mediaSession) [["play", function () { if (spectre.audio) spectre.audio.play(); }], ["pause", function () { if (spectre.audio) spectre.audio.pause(); }]].forEach(function (x) { try { navigator.mediaSession.setActionHandler(x[0], x[1]); } catch (e) { /* touche inconnue du navigateur */ } });

/* Salle d'écoute : chaque disque est un rond du papier peint, ses seize anneaux sont les seize bandes */
function regler(o, t, d) { // valeurs lues par les lecteurs d'écran : une fois par seconde au plus
  o.style.setProperty("--prog", d ? Math.min(1, t / d).toFixed(4) : 0); var v = t.toFixed(0); if (o._v === v) return; o._v = v;
  o.setAttribute("aria-valuemax", d.toFixed(0)); o.setAttribute("aria-valuenow", v); o.setAttribute("aria-valuetext", S.mmss(t) + " sur " + S.mmss(d)); if (o._t) o._t.textContent = S.mmss(t) + " / " + S.mmss(d);
}
function reglette(o, duree, place, vers) { // clic et clavier ; vers(secondes, lire)
  o.addEventListener("click", function (e) { var r = o.getBoundingClientRect(); vers(Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)) * duree(), true); });
  o.addEventListener("keydown", function (e) {
    var d = duree(), pas = d > 100 ? 5 : d / 20, n = { ArrowRight: pas, ArrowUp: pas, ArrowLeft: -pas, ArrowDown: -pas, PageUp: d / 10, PageDown: -d / 10, Home: -1e9, End: 1e9 }[e.key];
    if (!n || e.ctrlKey || e.altKey || e.metaKey) return; e.preventDefault(); e.stopPropagation(); vers(Math.max(0, Math.min(d * 0.995, place() + n)), false);
  });
}
function houle(o, v) { // l'onde réelle, en houle ; --prog découpe la partie jouée
  var n = v.length, h = "", b = "";
  for (var k = 0; k < n; k++) { var y = 3 + v[k] * 45; h += (k ? "L" : "M") + k + " " + (50 - y).toFixed(1); b = "L" + k + " " + (50 + y).toFixed(1) + b; }
  o.innerHTML = '<svg viewBox="0 0 ' + Math.max(1, n - 1) + ' 100" preserveAspectRatio="none" aria-hidden="true"><path fill="currentColor" d="' + h + b + 'z"/><path class="joue-part" fill="currentColor" d="' + h + b + 'z"/></svg>';
}
function etiqueter(b, joue, nom) { b.firstChild.textContent = joue ? "❚❚" : "▶"; b.setAttribute("aria-label", (joue ? "Pause " : "Écouter ") + cite(nom)); }
function salleEcoute() {
  D.querySelectorAll(".onde[data-pics]").forEach(function (o) { houle(o, o.getAttribute("data-pics").split("").map(function (x) { return parseInt(x, 36) / 35; })); });
  D.querySelectorAll(".piste audio").forEach(function (a) {
    var p = a.closest(".piste"), s = S.musique(p.getAttribute("data-son")), cv = p.querySelector("canvas"); if (!s) return; S.rond(cv, s);
    var b = p.querySelector(".piste-jouer"), o = p.querySelector(".onde-cliquable"); o._t = p.querySelector(".piste-temps");
    function duree() { return a.duration || s.d; }
    function lire() { var q = a.play(); if (q) q.catch(function (x) { if (x.name === "AbortError") return; a.pause(); S.toast("Lecture impossible : " + cite(s.nom) + ". Le dossier musique doit être à côté du site."); }); }
    a.addEventListener("play", function () { D.querySelectorAll("audio").forEach(function (x) { if (x !== a && !x.paused) x.pause(); }); p.classList.add("joue"); S.ecrire("musique-ici", String(Date.now())); suivre(a, s); etiqueter(b, true, s.nom); D.dispatchEvent(new CustomEvent("son")); });
    a.addEventListener("pause", function () { p.classList.remove("joue"); S.rond(cv, s); etiqueter(b, false, s.nom); D.dispatchEvent(new CustomEvent("son")); }); // « pause » précède toujours « ended »
    a.addEventListener("timeupdate", function () { regler(o, a.currentTime, duree()); });
    b.addEventListener("click", function () { if (a.paused) lire(); else a.pause(); });
    reglette(o, duree, function () { return a.currentTime; }, function (t, l) { a.currentTime = t; regler(o, t, duree()); if (l && a.paused) lire(); });
  });
}

/* Une diapositive (mêmes balises que carte() dans generer.py) */
function carte(l) {
  return '<article class="diapo" data-i="' + l.i + '" style="--c1:' + l.c1 + ";--c2:" + l.c2 + '"><a class="diapo-lien" href="' + esc(S.lien(l)) + '"><span class="diapo-vue"><img src="' + esc(S.affiche(l)) + '" alt="" width="432" height="768" loading="lazy" decoding="async"></span>' +
    '<span class="diapo-titre">' + esc(l.titre) + '</span><span class="diapo-meta"><b class="tampon">' + esc(S.quand(l)) + "</b><small>" + esc(S.fiche(l)) + '</small></span><em class="diapo-age" data-age="' + l.i + '" hidden></em></a></article>';
}
E.carte = carte;

/* L'âge que tu avais : une année de naissance, et chaque date devient un âge */
var ages = E.ages = { miennes: function (l) { var n = S.naissance(), a = l.an || (l.dec ? l.dec + 5 : 0); return !!(n && a && a - n >= 8 && a - n <= 20); } };
function poserFrise() {
  var n = S.naissance();
  D.querySelectorAll(".annee").forEach(function (g) {
    var an = +g.getAttribute("data-an"), dec = +g.getAttribute("data-dec"), e = g.querySelector(".annee-age"), t = S.age({ an: an, dec: dec }, n);
    e.textContent = t.replace("l’année de ", ""); e.hidden = !t; g.classList.toggle("mienne", !!n && ages.miennes({ an: an, dec: dec }));
  });
}
function construireAges() {
  D.querySelectorAll(".naissance").forEach(function (f) {
    var c = f.querySelector("input"), dit = f.querySelector("small"), b = f.querySelector("button"); c.value = S.naissance() || "";
    f.addEventListener("submit", function (e) {
      e.preventDefault(); var v = c.value.trim(), n = +v, max = new Date().getFullYear();
      if (v && !(/^\d{4}$/.test(v) && n >= 1900 && n <= max)) { dit.textContent = "Écris quatre chiffres, entre 1900 et " + max + "."; c.setAttribute("aria-invalid", "true"); c.focus(); return; }
      c.removeAttribute("aria-invalid"); S.ecrire("naissance", v); if ((S.naissance() || "") !== (v ? n : "")) { dit.textContent = "Ce navigateur refuse de garder ton année."; return; } // relue avant d’être annoncée
      D.dispatchEvent(new CustomEvent("naissance"));
    });
  });
  D.addEventListener("naissance", function () {
    var n = S.naissance(), nbm = T.filter(ages.miennes).length; S.poserAges(); poserFrise();
    D.querySelectorAll(".naissance").forEach(function (f) { f.querySelector("input").value = n || ""; f.querySelector("small").textContent = n ? pluriel(nbm, "souvenir") + (nbm > 1 ? " tombent" : " tombe") + " entre tes 8 et tes 20 ans. Vide le champ pour l’effacer." : "Elle reste dans ce navigateur."; });
  });
  if (S.naissance()) D.dispatchEvent(new CustomEvent("naissance"));
  var fr = $("frise"); if (!fr) return; // un seul arrêt de tabulation, puis les flèches
  var l = [].slice.call(fr.querySelectorAll("a[data-i]")); l[0].tabIndex = 0;
  fr.addEventListener("keydown", function (e) { var i = l.indexOf(D.activeElement), k = { ArrowRight: i + 1, ArrowLeft: i - 1, ArrowDown: i + 8, ArrowUp: i - 8, Home: 0, End: l.length - 1 }[e.key]; if (i < 0 || k == null) return; e.preventDefault(); k = Math.max(0, Math.min(l.length - 1, k)); l[i].tabIndex = -1; l[k].tabIndex = 0; l[k].focus(); });
}

/* Les trois projections de l'accueil : de vraies vidéos, muettes, qui changent l'une après l'autre */
var hero = E.hero = { arret: false, vue: true, changes: 0, videos: 0, basculer: function () {} };
function construireHero() {
  var z = $("zone-toile"), p = z && [].slice.call(z.querySelectorAll(".projection")); if (!p || !p.length) return;
  var b = $("hero-pause"), k = 0, minut = 0, file = [];
  hero.arret = S.lire("images") ? S.lire("images") === "arretees" : reduit();
  function joue() { return !hero.arret && !D.hidden && hero.vue && !D.querySelector("dialog[open]") && !etat.veille; }
  function suivant() { // les souvenirs de tes 8 à 20 ans passent en premier
    if (!file.length) { file = REM.map(function (s) { return [ages.miennes(s) ? 0 : 1, Math.random(), s]; }).sort(function (x, y) { return x[0] - y[0] || x[1] - y[1]; }).map(function (x) { return x[2]; }); if (S.naissance()) file = file.filter(function (s, n) { return n < 30; }); }
    var pris = p.map(function (a) { return +a.getAttribute("data-i"); }), s; do s = file.shift(); while (s && pris.indexOf(s.i) >= 0); return s;
  }
  function filmer(a) {
    var s = T[+a.getAttribute("data-i")], v = a.querySelector("video"); if (!s || s.album || v || reduit() || E.palier >= 2) return;
    v = D.createElement("video"); v.muted = true; v.loop = v.playsInline = true; v.preload = "auto"; v.className = "part"; v.tabIndex = -1; v.setAttribute("aria-hidden", "true"); v.src = S.media(s); v.currentTime = s.affiche;
    v.playbackRate = [0.95, 1, 1.05][p.indexOf(a)]; // trois vidéos à la même cadence : Chrome bride alors toute la page, curseur compris, à 30 images/s
    v.addEventListener("playing", function () { v.classList.remove("part"); hero.videos++; }, { once: true }); v.addEventListener("error", function () { v.remove(); }); // copie sans médias : l'affiche reste
    a.insertBefore(v, a.lastElementChild); var q = v.play(); if (q) q.catch(function () {});
  }
  function vider(v) { v.pause(); v.removeAttribute("src"); v.load(); v.remove(); }
  function changer(a, s) {
    if (!s) return; var im = new Image(), vieux = a.querySelector("img"), vv = a.querySelector("video"); im.className = "part"; im.alt = "";
    im.onload = function () {
      a.insertBefore(im, a.lastElementChild); void im.offsetWidth; im.classList.remove("part"); a.setAttribute("data-i", s.i); a.href = S.lien(s); a.setAttribute("aria-label", s.titre + ", " + S.quand(s).toLowerCase()); a.style.setProperty("--p1", s.c1); a.querySelector(".projection-date").textContent = S.quand(s);
      hero.changes++; setTimeout(function () { vieux.remove(); if (vv) vider(vv); if (joue()) filmer(a); }, 1250); centrer();
    }; im.src = S.affiche(s);
  }
  function etats() { p.forEach(function (a) { var v = a.querySelector("video"); if (v) { if (joue()) { var q = v.play(); if (q) q.catch(function () {}); } else v.pause(); } else if (joue()) filmer(a); }); b.textContent = hero.arret ? "▶ Relancer les images" : "❚❚ Arrêter les images"; }
  function battre() { clearInterval(minut); minut = setInterval(function () { etats(); if (!joue()) return; for (var n = 0; n < 3; n++) { var a = p[k++ % 3]; if (!a.matches(":hover, :focus-visible")) return changer(a, suivant()); } }, 5200); }
  hero.basculer = function () { hero.arret = !hero.arret; S.ecrire("images", hero.arret ? "arretees" : "vives"); etats(); };
  b.addEventListener("click", hero.basculer);
  D.addEventListener("naissance", function () { file = []; }); D.addEventListener("visibilitychange", etats);
  if ("IntersectionObserver" in window) new IntersectionObserver(function (es) { hero.vue = es[0].isIntersecting; etats(); }).observe(z);
  p.forEach(function (a) { a.style.setProperty("--p1", T[+a.getAttribute("data-i")].c1); });
  b.textContent = hero.arret ? "▶ Relancer les images" : "❚❚ Arrêter les images";
  function partir() { setTimeout(function () { etats(); battre(); }, 900); } if (D.readyState === "complete") partir(); else addEventListener("load", partir);
}

/* Le mur : les 126 diapositives sont déjà dans la page */
var mur = E.mur = { resultats: 0, etat: { q: "", tri: "ordre", dec: 0, type: 0 }, maj: function () {} };
var TRIS = [["ordre", "Dans l’ordre du dossier"], ["annee", "De la plus ancienne époque"], ["long", "La plus longue d’abord"], ["teinte", "Par couleur"], ["proche", "Par ressemblance avec le dernier ouvert"]];
var DECS = [["Toutes", function () { return true; }], ["Mes années", ages.miennes]].concat([1970, 1980, 1990, 2000, 2010].map(function (d) { return ["Années " + (d < 2000 ? d % 100 : d), function (l) { return l.dec === d; }]; }), [["Sans époque", function (l) { return !l.dec; }]]);
var SORTES = [["Tout", function () { return true; }], ["Vidéos", function (l) { return !l.album; }], ["Albums", function (l) { return l.album; }]];
function teinte(h) { var c = S.hexRgb(h).map(function (v) { return v / 255; }), M = Math.max.apply(0, c), m = Math.min.apply(0, c), d = M - m; if (d < 0.09) return 7 + M; return ((M === c[0] ? (c[1] - c[2]) / d + 6 : M === c[1] ? (c[2] - c[0]) / d + 2 : (c[0] - c[1]) / d + 4) % 6); } // les gris à la fin
function boutons(z, l, choisir) { // un groupe de filtres, un seul enfoncé
  z.innerHTML = l.map(function (t, n) { return '<button type="button" class="filtre" data-n="' + n + '" aria-pressed="' + !n + '">' + t[0] + " <small></small></button>"; }).join("");
  z.addEventListener("click", function (x) { var b = x.target.closest("[data-n]"); if (!b) return; [].forEach.call(z.children, function (y) { y.setAttribute("aria-pressed", String(y === b)); }); choisir(+b.getAttribute("data-n")); });
}
E.boutons = boutons; E.DECS = DECS;
function compterDecs(z, l) { [].forEach.call(z.children, function (b, n) { b.querySelector("small").textContent = l.filter(DECS[n][1]).length; b.hidden = n === 1 && !S.naissance(); }); }
E.compterDecs = compterDecs;
function construireMur() {
  var g = $("mur-grille"); if (!g || !MOD.mur) return;
  var e = mur.etat, tempo = 0, cq = $("mur-recherche"), ct = $("mur-tri"), cd = $("mur-dec"), cy = $("mur-type"), dit = D.querySelector(".mur-compte"), cartes = [].slice.call(g.children), vide = D.createElement("p"); vide.className = "mur-vide"; vide.textContent = "Aucun souvenir ne répond. Essaie une année, un objet comme «\xa0flipper\xa0», ou enlève un filtre.";
  ct.innerHTML = TRIS.map(function (t) { return '<option value="' + t[0] + '">' + t[1] + "</option>"; }).join("");
  boutons(cd, DECS, function (n) { e.dec = n; maj(); }); boutons(cy, SORTES, function (n) { e.type = n; maj(); });
  addEventListener("pageshow", function () { ct.value = e.tri; cq.value = e.q; }); // champs rendus par le navigateur après F5
  function trier(l) {
    var ref = +S.lire("dernier"), v = {}, C = { annee: function (x) { return x.an || (x.dec ? x.dec + 5.5 : 9999); }, long: function (x) { return -x.d; }, teinte: function (x) { return teinte(x.c1); } }[e.tri];
    if (e.tri === "proche") { S.cousins(ref, S.N).forEach(function (k, n) { v[k] = n + 1; }); v[ref] = 0; } else if (C) l.forEach(function (k) { v[k] = C(T[k]); }); else return l;
    return l.sort(function (a, b) { return v[a] - v[b] || a - b; });
  }
  function maj() {
    var q = e.q.trim(), base = (q ? S.trouver(q) : T.map(function (x) { return x.i; })).filter(function (k) { return SORTES[e.type][1](T[k]); }), avant = {}, vus = innerHeight + 200;
    compterDecs(cd, base.map(function (k) { return T[k]; }));
    var l = trier(base.filter(function (k) { return DECS[e.dec][1](T[k]); })), dans = {};
    function vue(r) { return r.bottom > -200 && r.top < vus; }
    if (!reduit()) cartes.forEach(function (c, k) { if (c.isConnected) avant[k] = c.getBoundingClientRect(); });
    l.forEach(function (k) { dans[k] = true; }); g.replaceChildren.apply(g, l.length ? l.map(function (k) { return cartes[k]; }) : [vide]);
    if (!reduit()) l.forEach(function (k) { // FLIP, pour les seules cartes à l'écran
      var a = avant[k], b = cartes[k].getBoundingClientRect(); if (!vue(b)) return;
      cartes[k].animate([{ transform: a && vue(a) ? "translate(" + (a.left - b.left) + "px," + (a.top - b.top) + "px)" : "translateY(40px)" }, { transform: "none" }], { duration: 460, easing: "cubic-bezier(.2,.9,.25,1.1)" });
    });
    mur.resultats = l.length; dit.textContent = pluriel(l.length, "souvenir") + (l.length < S.N ? " sur " + S.N : "") + (e.tri === "proche" ? ", les plus proches de " + cite(T[+S.lire("dernier")].titre) + " d’abord" : "");
  }
  mur.maj = maj; compterDecs(cd, T); D.addEventListener("naissance", function () { cartes.forEach(function (c) { S.poserAges(c); }); if (e.dec === 1 && !S.naissance()) cd.firstChild.click(); else maj(); }); // les cartes filtrées sont hors de la page
  cq.addEventListener("input", function () { e.q = cq.value; clearTimeout(tempo); tempo = setTimeout(maj, 140); });
  ct.addEventListener("change", function () { if (ct.value === "proche" && !T[S.lire("dernier")]) { ct.value = e.tri; S.toast("Ouvre d’abord un souvenir : les autres se rangeront par ressemblance avec lui"); return; } e.tri = ct.value; maj(); });
}
/* Le souvenir du jour (change chaque jour sans régénérer) */
function duJour() {
  var z = $("souvenir-du-jour"); if (!z || !MOD.du_jour || !REM.length) return;
  var j0 = new Date(new Date().getFullYear(), 0, 0), k = Math.floor((new Date() - j0) / 864e5) % REM.length, l = REM[k];
  z.innerHTML = carte(l) + '<div><p class="jour-titre">' + esc(l.titre) + '</p><p class="intro">' + esc(l.texte) + '</p><p class="actions"><a class="bouton bouton-plein" href="' + esc(S.lien(l)) + '">▶ ' + (l.album ? "Ouvrir l’album" : "Regarder la vidéo") + "</a></p></div>"; E.duJour = { id: l.id, indice: k };
}
/* Spectacle : un souvenir toutes les 7 s ; derrière lui, ses dix instants sur la pellicule */
var spectacle = E.spectacle = { ouvert: false, vues: 0, ouvrir: ouvrirSpectacle }, sp = null, spTimer = 0, spPause = false, verrou = null, spHist = [];
function ouvrirSpectacle(depuis) {
  if (!MOD.spectacle) return; if (!REM.length) return S.toast(S.MANQUE);
  if (!sp) {
    sp = S.dialogue("spectacle", "sp-titre", '<div class="sp-scene"><div class="sp-pellicule" aria-hidden="true"></div><img class="sp-vue" alt=""><img class="sp-vue" alt=""><div class="sp-legende"><h2 id="sp-titre"></h2><p></p><i class="sp-temps" aria-hidden="true"></i></div>' +
      '<div class="sp-commandes"><button type="button" class="mini" data-sp="-1" aria-label="Précédent">←</button><button type="button" class="mini" data-sp="pause" autofocus>❚❚ Pause</button><button type="button" class="mini" data-sp="1" aria-label="Suivant">→</button><button type="button" class="mini dlg-fermer">✕ Fermer</button></div></div>', "spectacle");
    sp.addEventListener("click", function (e) { var b = e.target.closest("[data-sp]"); if (!b) return; var v = b.getAttribute("data-sp"); if (v === "pause") { spPause = !spPause; b.textContent = spPause ? "▶ Reprendre" : "❚❚ Pause"; programmer(); } else suivante(+v); });
    sp.addEventListener("keydown", function (e) { if (e.key === "ArrowRight" || e.key === "ArrowLeft") { e.preventDefault(); suivante(e.key === "ArrowRight" ? 1 : -1); } else if (e.key === " " && !e.target.closest("button")) { e.preventDefault(); sp.querySelector("[data-sp=pause]").click(); } });
    sp.addEventListener("ferme", function () { spectacle.ouvert = false; clearTimeout(spTimer); if (verrou) { verrou.release().catch(function () {}); verrou = null; } if (D.fullscreenElement) D.exitFullscreen().catch(function () {}); etat.vedette = null; majCouleurs(); });
    D.addEventListener("visibilitychange", function () { if (!D.hidden && sp.open) eveiller(); });
    D.addEventListener("fullscreenchange", function () { var f = spectacle.pleinEcran = sp.contains(D.fullscreenElement); if (D.fullscreenElement && !f) return; if (f && !sp.open) D.exitFullscreen().then(sp._rendre, function () {}); else if (!f && sp.open && !(D.activeElement && D.activeElement.closest("dialog[open]:not(#spectacle)"))) sp.close(); }); // un seul Échap ferme tout
  }
  spectacle.ouvert = true; S.ouvrirDlg(sp, depuis && depuis.focus ? depuis : D.activeElement);
  var scene = sp.querySelector(".sp-scene"); // la norme interdit le plein écran sur <dialog>
  setTimeout(function () { // après la première image : le clic répond tout de suite
    if (sp.open && scene.requestFullscreen && !reduit()) scene.requestFullscreen().catch(function () { /* refusé : le dialogue occupe déjà toute la fenêtre */ });
  }, 300);
  eveiller(); suivante(1);
}
function eveiller() { if (navigator.wakeLock) navigator.wakeLock.request("screen").then(function (v) { if (sp.open) verrou = v; else v.release(); }, function () { /* refusé */ }); } // le navigateur lâche ce verrou quand l'onglet est caché
function suivante(sens) {
  var l; if (sens < 0 && spHist.length > 1) { spHist.pop(); l = spHist.pop(); } else do l = remarquable(); while (REM.length > 1 && l === spHist[spHist.length - 1]);
  spHist.push(l); if (spHist.length > 50) spHist.shift();
  var cur = sp.querySelector(".sp-vue.vue"), nxt = sp.querySelector(".sp-vue:not(.vue)");
  sp.querySelector(".sp-pellicule").innerHTML = l.album ? "" : '<img src="' + esc(S.R + "_site/miniatures/p-" + l.num + ".jpg") + '" alt="">';
  nxt.src = S.affiche(l); nxt.alt = l.titre; nxt.classList.add("vue"); if (cur) cur.classList.remove("vue");
  sp.querySelector("#sp-titre").textContent = l.titre; sp.querySelector(".sp-legende p").textContent = [S.quand(l), S.fiche(l), S.age(l)].filter(Boolean).join(" · ");
  sp.style.setProperty("--c1", l.c1); sp.style.setProperty("--c2", l.c2); etat.vedette = l; majCouleurs(); spectacle.vues++; programmer();
}
function programmer() { clearTimeout(spTimer); var b = sp.querySelector(".sp-temps"); b.classList.remove("court"); void b.offsetWidth; if (!spPause && spectacle.ouvert) { b.classList.add("court"); spTimer = setTimeout(function () { suivante(1); }, 7000); } }

/* Sons d'interface : coupés par défaut, muets avant un geste et pendant une lecture ; plus l'époque est proche, plus la note est haute */
var sons = E.sons = { actif: S.lire("sons") === "1", ctx: null, notes: 0 };
function note(f, d, v, retard) {
  if (!sons.actif || etat.joue || (navigator.userActivation && !navigator.userActivation.hasBeenActive)) return; var ac = sons.ctx = sons.ctx || new (window.AudioContext || window.webkitAudioContext)(), o = ac.createOscillator(), g = ac.createGain(), t = ac.currentTime + (retard || 0);
  o.type = "sine"; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(f * 1.5, t + d); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + 0.006); g.gain.exponentialRampToValueAtTime(0.0001, t + d); o.connect(g).connect(ac.destination); o.start(t); o.stop(t + d + 0.02); sons.notes++;
}
sons.basculer = function () { sons.actif = !sons.actif; S.ecrire("sons", sons.actif ? "1" : "0"); S.toast("Sons d’interface " + (sons.actif ? "activés" : "coupés")); note(330, 0.4, 0.08); };
function construireSons() {
  D.addEventListener("click", function (e) { if (e.target.closest && e.target.closest("a, button")) note(240, 0.14, 0.05); });
  D.addEventListener("mouseover", function (e) { var c = e.target.closest && e.target.closest(".diapo"); if (c && !c.contains(e.relatedTarget)) { var l = T[+c.getAttribute("data-i")]; if (l) note(240 + ((l.an || l.dec || 1985) - 1970) * 11, 0.1, 0.018); } });
  D.addEventListener("ambiance", function () { if (D.hidden) return; var c = S.hexRgb(etat.couleurs()[0]), f = 140 + (c[0] - c[2] + 255) * 0.3; [1, 1.25, 1.5].forEach(function (m, n) { note(f * m, 0.9, 0.035, n * 0.05); }); }); // accord tiré de la teinte
}

/* Caméléon : les couleurs du souvenir au centre de l'écran (sur une fiche : le sien) */
var centrer = function () {};
function cameleon() {
  var t = 0, fixe = T.filter(function (x) { return x.num === H.getAttribute("data-souvenir"); })[0]; if (fixe) S.ecrire("dernier", String(fixe.i));
  centrer = function () {
    t = 0; var best = null, bd = 1e9, cy = innerHeight / 2, z = D.querySelector(".hero"), r0 = z && z.getBoundingClientRect();
    if (r0 && r0.bottom > cy) best = z.querySelectorAll(".projection")[1];
    else D.querySelectorAll("main .diapo[data-i], main .piste[data-son]").forEach(function (e) { var r = e.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) return; var d = Math.abs(r.top + r.height / 2 - cy); if (d < bd) { bd = d; best = e; } });
    etat.souvenir = fixe || (best ? S.element(best) : null); majCouleurs();
  };
  addEventListener("scroll", function () { if (!t) t = setTimeout(centrer, 250); }, { passive: true });
  centrer();
}
/* Révélations, compteurs, barre de lecture (repli), décodage */
function revelations() {
  var cibles = D.querySelectorAll(".revele"), vu = function (c) { c.classList.add("vu"); };
  if (!CAP.defilement || !H.classList.contains("cap-defilement")) {
    if (!("IntersectionObserver" in window) || reduit()) cibles.forEach(vu);
    else {
      H.classList.add("js-revele");
      var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { vu(e.target); io.unobserve(e.target); } }); }, { threshold: 0.08 });
      cibles.forEach(function (c) { io.observe(c); });
    }
    var fil = $("barre-lecture"), raf = 0;
    if (fil && !(window.CSS && CSS.supports("animation-timeline: scroll()"))) addEventListener("scroll", function () { if (!raf) raf = requestAnimationFrame(function () { raf = 0; var h = H.scrollHeight - innerHeight; fil.style.setProperty("--p", h > 0 ? (scrollY / h).toFixed(4) : 0); }); }, { passive: true });
  } else cibles.forEach(vu);
  var cpt = D.querySelectorAll("[data-compte]");
  if (!reduit() && "IntersectionObserver" in window) {
    var io2 = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return; io2.unobserve(e.target);
        var el = e.target, fin = +el.getAttribute("data-compte"), t0 = performance.now(); el.style.cssText = "display:inline-block;text-align:right;min-width:" + Math.ceil(el.getBoundingClientRect().width) + "px"; // la ligne ne se recoupe pas pendant le compte
        (function pas(t) { var u = Math.max(0, Math.min(1, (t - t0) / 1100)); el.textContent = nb(Math.round(fin * (1 - Math.pow(1 - u, 3)))); if (u < 1) requestAnimationFrame(pas); })(t0);
      });
    });
    cpt.forEach(function (c) { io2.observe(c); });
  } else cpt.forEach(function (c) { c.textContent = nb(+c.getAttribute("data-compte")); });
  var lettres = D.querySelectorAll(".titre-cinetique .l").length;
  E.decodage = { fini: reduit(), duree: lettres * 25 + 600 };
  setTimeout(function () { E.decodage.fini = true; }, reduit() ? 0 : lettres * 25 + 650);
}

/* Allumage : la lampe chauffe et le compte des souvenirs défile (1,2 s, une fois par session) */
E.allumage = { joue: false, vu: false };
function allumage() {
  if (PAGE !== "accueil" || !MOD.allumage || reduit()) return;
  var deja = null; try { deja = sessionStorage.getItem("allumage"); sessionStorage.setItem("allumage", "1"); } catch (e) { deja = "1"; }
  if (deja) return;
  var a = D.createElement("div"); a.id = "allumage"; a.setAttribute("aria-hidden", "true"); a.innerHTML = '<i></i><p><span>0</span> souvenirs dans le panier</p>';
  D.body.appendChild(a); E.allumage.joue = E.allumage.vu = true;
  var spn = a.querySelector("span"), t0 = performance.now();
  function fin() { if (!a.isConnected) return; a.remove(); E.allumage.joue = false; D.removeEventListener("keydown", fin); D.removeEventListener("pointerdown", fin); }
  (function pas(t) { var u = Math.max(0, Math.min(1, (t - t0) / 700)); spn.textContent = nb(Math.round(S.N * u * u)); if (u < 1 && a.isConnected) requestAnimationFrame(pas); })(t0);
  setTimeout(fin, 1180); D.addEventListener("keydown", fin); D.addEventListener("pointerdown", fin);
}

/* Veille : le panier tourne seul en plein écran et donne l'heure (75 s sans action) */
var veille = E.veille = { active: false };
function initVeille() {
  if (PAGE !== "accueil" || !MOD.veille) return;
  var minut = 0, tour = 0, avant = null, i0 = 0;
  function mural(v) { if (E.panier && E.panier.plein) E.panier.plein(v); }
  function armer() { clearTimeout(minut); if (!reduit()) minut = setTimeout(function () { if (reduit()) return; if (!D.hidden && !(E.panier && E.panier.mode === "grille") && !D.querySelector("dialog[open]") && !(D.activeElement && D.activeElement.matches("input, textarea, select"))) lancer(); else armer(); }, 75000); }
  function lancer() {
    if (veille.active) return; if (reduit()) return S.toast("La veille est coupée : les animations sont réduites"); if (E.panier && E.panier.mode === "grille") return S.toast("La veille a besoin du panier en trois dimensions, absent ici");
    veille.active = true; etat.veille = 1; avant = { y: scrollY, amb: S.ambianceActive() }; H.classList.add("veille"); mural(true);
    var A = window.AMBIANCES;
    function pas() {
      etat.vedette = remarquable(); majCouleurs(); i0++;
      if (A && A.ordre.length) window.appliquerAmbiance(A.ordre[(A.ordre.indexOf(avant.amb[0]) + i0) % A.ordre.length], avant.amb[1]);
      D.dispatchEvent(new CustomEvent("ambiance"));
    }
    S.index(function (c) { if (!c || !veille.active) return; pas(); tour = setInterval(pas, 9000); });
    setTimeout(function () { ["mousemove", "keydown", "pointerdown", "touchstart", "wheel"].forEach(function (ev) { D.addEventListener(ev, arreterVeille, { once: true, capture: true }); }); }, 300);
  }
  // le geste du réveil n'agit pas sur la page cachée (une souris bouge avant le clic)
  var reveil = -1e9, appui = 0;
  addEventListener("pointerdown", function (x) { appui = x.timeStamp; if (appui - reveil < 400) x.stopImmediatePropagation(); }, true);
  ["pointerup", "mousedown", "click", "auxclick"].forEach(function (n) { addEventListener(n, function (x) { if ((x.detail || n === "pointerup") && appui - reveil < 400) { x.preventDefault(); x.stopImmediatePropagation(); } }, true); });
  function arreterVeille(e) {
    if (!veille.active) return;
    if (e && (e.key === "Enter" || e.key === " ")) {
      var stop = function (x) { if (x === e || x.repeat) { x.preventDefault(); x.stopPropagation(); } }; stop(e); // touche tenue : ses répétitions aussi
      addEventListener("keydown", stop, true); addEventListener("keyup", function () { removeEventListener("keydown", stop, true); }, { once: true, capture: true });
    }
    else if (e) { reveil = e.timeStamp; if (e.type === "pointerdown" || e.key === "Escape") e.stopPropagation(); }
    veille.active = false; etat.veille = 0; etat.vedette = null; clearInterval(tour); H.classList.remove("veille"); mural(false);
    window.appliquerAmbiance(avant.amb[0], avant.amb[1]); D.dispatchEvent(new CustomEvent("ambiance"));
    scrollTo({ top: avant.y, behavior: "instant" }); armer();
  }
  veille.lancer = lancer; veille.arreter = arreterVeille;
  if (location.hash === "#veille") { history.replaceState(null, "", location.pathname + location.search); setTimeout(lancer, 600); } // demandée depuis une autre page
  addEventListener("storage", function (e) { if (veille.active && /^(ambiance|mode|cameleon)$/.test(e.key)) avant.amb = S.ambianceActive(); }); // changé dans une autre fenêtre
  ["mousemove", "keydown", "pointerdown", "scroll", "touchstart"].forEach(function (ev) { addEventListener(ev, function () { if (!veille.active) armer(); }, { passive: true, capture: ev !== "scroll" }); }); 
  armer();
}

/* Garde-fou de fluidité (paliers P0 → P3, hystérésis) */
var gardeFou = E.gardeFou = { palier: 0, ips: 60, simule: null, actif: S.lire("garde-fou") !== "non" };
E.simuler = function (ips) { gardeFou.simule = ips; };
Object.defineProperty(E, "palier", { get: function () { return gardeFou.palier; } });
function poserPalier(p) {
  gardeFou.palier = p;
  H.classList.toggle("palier-1", p === 1); H.classList.toggle("palier-2", p >= 2); H.classList.toggle("effets-reduits", p >= 3);
  D.dispatchEvent(new CustomEvent("palier", { detail: p }));
}
function surveiller() {
  if (!gardeFou.actif || S.REDUIT) return;
  if ((navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 4) || (navigator.deviceMemory && navigator.deviceMemory <= 4)) poserPalier(2);
  var images = [], haut = 0, bas = 0, monte = -1e9, patience = 6000; // une remontée qui échoue quadruple l’attente de la suivante
  (function boucle(t) {
    if (!D.hidden) {
      images.push(t); while (images.length && t - images[0] > 2000) images.shift();
      var ips = gardeFou.simule != null ? gardeFou.simule : images.length > 10 ? (images.length - 1) / ((t - images[0]) / 1000) : 60;
      gardeFou.ips = ips;
      if (images.length > 20 || gardeFou.simule != null) {
        if (ips < 50) { haut = 0; if (!bas) bas = t; if (t - bas > 2000 && gardeFou.palier < 3) { if (t - monte < 15000) patience *= 4; poserPalier(gardeFou.palier + 1); images = []; bas = t; } } // 2 s sous 50 i/s
        else if (ips > 58) { bas = 0; if (!haut) haut = t; if (t - haut > patience && gardeFou.palier > 0) { poserPalier(gardeFou.palier - 1); haut = 0; monte = t; } }
        else haut = bas = 0;
      }
    }
    requestAnimationFrame(boucle);
  })(performance.now());
}

function init() {
  revelations(); allumage(); surveiller(); construireAges(); construireHero(); duJour(); S.poserAges($("souvenir-du-jour")); construireMur(); construireSons(); salleEcoute(); initVeille(); cameleon(); lireDistant();
}
if (D.readyState === "loading") D.addEventListener("DOMContentLoaded", init); else init();
})();
