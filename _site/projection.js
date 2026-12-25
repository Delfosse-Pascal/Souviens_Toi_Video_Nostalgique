/* L'écran d'un souvenir : lecteur vidéo, temps étiré, petite télé, album projeté, vidéos à la suite. Sans JavaScript, la page garde le lecteur du navigateur. */
(function () {
"use strict";
var D = document, S = window.SITE, E = window.EFFETS || {}, ec = D.querySelector(".ecran"); if (!ec || !S) return;
var T = S.tous, s = T[+ec.getAttribute("data-i")], z = ec.parentNode, cmd = z.querySelector(".ecran-commandes"), temps = z.querySelector(".ecran-temps"), api = E.projection = { souvenir: function () { return s; }, manque: false };
function sansOrigine() { var a = D.querySelector("[data-origine]"); if (a) a.hidden = true; } // copie sans médias : le lien mènerait à un fichier absent
function b(n) { return cmd.querySelector(n); }
if (!s) return;
ec.style.setProperty("--c1", s.c1);

/* Album */
if (s.album) {
  var im = ec.querySelector("img"), aLien = ec.querySelector("a"), vues = [].slice.call(z.querySelectorAll(".planche a")), k = 0, minut = 0; cmd.hidden = false;
  var secours = function () { if (api.manque !== k) { api.manque = k; sansOrigine(); im.src = aLien.href = S.R + "_site/miniatures/a-" + s.num + "-" + ("0" + (k + 1)).slice(-2) + ".jpg"; } }; // copie sans médias
  var montrer = function (n, doux) {
    k = (n + vues.length) % vues.length; api.manque = false; im.removeAttribute("width"); im.removeAttribute("height"); im.src = aLien.href = S.media(s, k); im.alt = s.titre + ", image " + (k + 1) + " sur " + vues.length; temps.textContent = (k + 1) + " / " + vues.length;
    vues.forEach(function (x, j) { if (j === k) x.setAttribute("aria-current", "true"); else x.removeAttribute("aria-current"); });
    if (doux && !S.reduit()) im.animate([{ opacity: 0, transform: "translateY(-18px)" }, { opacity: 1, transform: "none" }], { duration: 420, easing: "ease-out" });
    if (minut) { clearTimeout(minut); minut = setTimeout(function () { montrer(k + 1, true); }, 4000); }
  };
  var projeter = function (v) { clearTimeout(minut); minut = v ? setTimeout(function () { montrer(k + 1, true); }, 4000) : 0; var j = b("[data-album=jouer]"); j.textContent = v ? "❚❚" : "▶"; j.setAttribute("aria-label", v ? "Arrêter la projection" : "Projeter l’album"); temps.setAttribute("aria-live", v ? "off" : "polite"); };
  im.addEventListener("error", secours); if (im.complete && !im.naturalWidth) secours();
  cmd.addEventListener("click", function (e) { var x = e.target.closest("[data-album]"); if (!x) return; var v = x.getAttribute("data-album"); if (v === "jouer") projeter(!minut); else { projeter(false); montrer(k + +v, true); } });
  z.querySelector(".planche").addEventListener("click", function (e) { var x = e.target.closest("[data-vue]"); if (x && !e.ctrlKey && !e.shiftKey && !e.metaKey) { e.preventDefault(); projeter(false); montrer(+x.getAttribute("data-vue"), true); } });
  var ancreVue = function () { var m = /^#v(\d+)$/.exec(location.hash); if (m && vues[m[1] - 1]) { montrer(m[1] - 1); z.scrollIntoView({ block: "center" }); } }; addEventListener("hashchange", ancreVue); ancreVue();
  D.addEventListener("click", function (e) { var a = e.target.closest && e.target.closest('a[href^="#v"]'); if (a && a.hash === location.hash) ancreVue(); }); // même ancre une seconde fois : pas de hashchange
  api.vue = function () { return k; }; api.projette = function () { return !!minut; }; return;
}

/* Vidéo */
var v = ec.querySelector("video"), fil = z.querySelector(".temps-etire"), bulle = D.createElement("b"), tele = null, neuve = 0, demande = null; bulle.setAttribute("aria-hidden", "true"); fil.appendChild(bulle);
v.controls = false; cmd.hidden = false;
function duree() { return v.duration && isFinite(v.duration) ? v.duration : s.d; }
function peindre() {
  var t = v.currentTime, d = duree(); fil.style.setProperty("--prog", Math.min(1, t / d).toFixed(4)); temps.textContent = S.mmss(t) + " / " + S.mmss(d);
  if (fil.getAttribute("aria-valuenow") !== String(Math.round(t))) { fil.setAttribute("aria-valuenow", Math.round(t)); fil.setAttribute("aria-valuetext", S.mmss(t) + " sur " + S.mmss(d)); }
  if (E.etat && E.etat.lueur && ec._l !== E.etat.lueur) ec.style.setProperty("--c1", ec._l = E.etat.lueur); // la lampe prend la couleur de l'image
}
function image() { neuve = 0; peindre(); if (!v.paused) suivreImage(); }
function suivreImage() { if (!neuve && v.requestVideoFrameCallback) neuve = v.requestVideoFrameCallback(image); }
function bouton() { var j = b("[data-video=jouer]"), m = b("[data-video=muet]"); j.textContent = v.paused ? "▶" : "❚❚"; j.setAttribute("aria-label", v.paused ? "Lire la vidéo" : "Mettre en pause"); m.setAttribute("aria-pressed", String(v.muted)); m.setAttribute("aria-label", v.muted ? "Remettre le son" : "Couper le son"); }
function jouer() { var p = v.play(); if (p) p.catch(function (e) { if (e.name === "NotAllowedError") S.toast("Clique sur ▶ : le navigateur attend ton accord pour le son"); }); }
function aller(t) { v.currentTime = Math.max(0, Math.min(duree() - 0.05, t)); peindre(); }
function absente() { // copie du site sans les médias : les dix instants remplacent la vidéo
  v.pause(); if (api.manque) return; api.manque = true; sansOrigine(); cmd.hidden = true; fil.setAttribute("aria-disabled", "true"); fil.tabIndex = -1;
  var x = D.createElement("div"); x.className = "sans-media"; x.innerHTML = '<p>Cette copie du site n’a pas la vidéo. Voici dix de ses instants.</p><img src="' + S.esc(S.R + "_site/miniatures/p-" + s.num + ".jpg") + '" alt="Dix instants de la vidéo, du début à la fin" width="1080" height="192">'; ec.appendChild(x);
}
v.addEventListener("error", absente); if (v.error || v.networkState === 3) absente();
["play", "pause", "volumechange", "ended"].forEach(function (n) { v.addEventListener(n, bouton); });
v.addEventListener("playing", function () { S.ecrire("musique-ici", String(Date.now())); D.querySelectorAll("audio").forEach(function (a) { a.pause(); }); }); // « playing » : une vidéo absente ne coupe pas la musique
v.addEventListener("play", function () { if (E.suivre) E.suivre(v, s); suivreImage(); eveil(true); });
v.addEventListener("pause", function () { eveil(false); }); v.addEventListener("timeupdate", peindre); v.addEventListener("seeked", peindre); v.addEventListener("loadedmetadata", function () { fil.setAttribute("aria-valuemax", Math.round(duree())); if (demande != null) { aller(demande); demande = null; } peindre(); });
v.addEventListener("click", function () { if (D.fullscreenElement) return; if (v.paused) jouer(); else v.pause(); });
var verrou = null; function eveil(o) { if (!o) { if (verrou) verrou.release().catch(function () {}); verrou = null; } else if (navigator.wakeLock) navigator.wakeLock.request("screen").then(function (w) { if (v.paused || verrou) w.release(); else verrou = w; }).catch(function () {}); }

/* Le temps étiré : cliquer, glisser, ou les flèches */
function lireX(e) { var r = fil.getBoundingClientRect(); return Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)); }
fil.addEventListener("pointerdown", function (e) { if (e.button || api.manque) return; fil.setPointerCapture(e.pointerId); fil._t = true; aller(lireX(e) * duree()); });
fil.addEventListener("pointermove", function (e) { var x = lireX(e); bulle.textContent = S.mmss(x * duree()); fil.style.setProperty("--x", (x * 100).toFixed(1) + "%"); if (fil._t) aller(x * duree()); });
["pointerup", "pointercancel"].forEach(function (n) { fil.addEventListener(n, function () { fil._t = false; }); });
fil.addEventListener("keydown", function (e) {
  if ((e.key === " " || e.key === "Enter") && !api.manque) { e.preventDefault(); return v.paused ? jouer() : v.pause(); }
  var p = { ArrowRight: 5, ArrowUp: 5, ArrowLeft: -5, ArrowDown: -5, PageUp: 15, PageDown: -15 }[e.key], t = e.key === "Home" ? 0 : e.key === "End" ? duree() : p && v.currentTime + p; if (t == null || api.manque) return; e.preventDefault(); aller(t);
});

/* La petite télé : la vraie vidéo passe dans une fenêtre toujours visible, puis revient */
var DP = window.documentPictureInPicture, bt = b("[data-video=tele]"); bt.hidden = !(DP || D.pictureInPictureEnabled);
function petite() {
  if (tele) return tele.close();
  if (!DP) return (D.pictureInPictureElement ? D.exitPictureInPicture() : v.requestPictureInPicture()).catch(function () { S.toast("Lance d’abord la vidéo, puis la petite télé"); });
  DP.requestWindow({ width: 300, height: 590 }).then(function (w) {
    tele = w; api.tele = true; var d = w.document, p = d.createElement("p"), st = d.createElement("style"); d.documentElement.lang = "fr"; d.title = s.titre; p.id = "dit"; p.textContent = [s.titre, S.quand(s), S.age(s)].filter(Boolean).join(" · ");
    st.textContent = "body{margin:0;height:100vh;display:flex;flex-direction:column;background:#1c0d14;color:#fff4d9}video{flex:1;min-height:0;width:100%;object-fit:contain;cursor:pointer}p{margin:0;padding:8px 12px 10px;font:600 14px/1.35 'Segoe UI',sans-serif;color:#1c0d14;background:#fff4d9}";
    var joue = !v.paused; d.head.appendChild(st); d.body.append(v, p); ec.style.aspectRatio = "9 / 16"; if (joue) jouer(); bt.setAttribute("aria-pressed", "true");
    w.addEventListener("pagehide", function () { var j = !v.paused; ec.insertBefore(v, ec.firstChild); tele = null; api.tele = false; bt.setAttribute("aria-pressed", "false"); if (j) jouer(); });
  }).catch(function () { S.toast("Le navigateur a refusé la petite télé"); });
}
cmd.addEventListener("click", function (e) {
  var x = e.target.closest("[data-video]"); if (!x) return;
  ({ jouer: function () { if (v.paused) jouer(); else v.pause(); }, muet: function () { v.muted = !v.muted; }, tele: petite, plein: function () { if (v.requestFullscreen) v.requestFullscreen().catch(function () { S.toast("Le navigateur a refusé le plein écran"); }); } })[x.getAttribute("data-video")]();
});
D.addEventListener("fullscreenchange", function () { v.controls = D.fullscreenElement === v; });

/* Un mot-souvenir mène à son instant : #t32 */
function ancre(h, lire) { var m = /^#t(\d+(?:\.\d+)?)$/.exec(h); if (!m) return; if (v.readyState) aller(+m[1]); else demande = +m[1]; z.scrollIntoView({ block: "center", behavior: S.reduit() ? "auto" : "smooth" }); if (lire && !api.manque) jouer(); }
D.addEventListener("click", function (e) { var a = e.target.closest && e.target.closest('a[href^="#t"]'); if (a && /^#t[\d.]+$/.test(a.getAttribute("href"))) { e.preventDefault(); history.replaceState(null, "", a.getAttribute("href")); ancre(a.getAttribute("href"), true); } });
addEventListener("hashchange", function () { ancre(location.hash, true); }); ancre(location.hash, false);
api.video = v; api.aller = aller; peindre(); bouton();

/* Les vidéos à la suite */
if (!ec.hasAttribute("data-suite")) return;
function $(i) { return D.getElementById(i); }
var liste = [], ici = 0, choix = [].slice.call(D.querySelectorAll(".suite-choix")), filtre = 0, VID = T.filter(function (x) { return !x.album; }), MOI = E.DECS || [["Toutes", function () { return true; }]];
function dire() { $("suite-nom").textContent = s.titre; $("suite-place").textContent = (ici + 1) + " sur " + liste.length; $("suite-fiche").href = S.lien(s); choix.forEach(function (c) { if (+c.getAttribute("data-i") === s.i) c.setAttribute("aria-current", "true"); else c.removeAttribute("aria-current"); }); }
function mettre(n, lire) {
  if (!liste.length) return; ici = (n + liste.length) % liste.length; s = liste[ici]; api.manque = false; var x = ec.querySelector(".sans-media"); if (x) x.remove(); cmd.hidden = false; fil.removeAttribute("aria-disabled"); fil.tabIndex = 0;
  ec.setAttribute("data-i", s.i); ec.style.setProperty("--c1", s.c1); v.poster = S.affiche(s); v.src = S.media(s); fil.querySelector("img").src = S.R + "_site/miniatures/t-" + s.num + ".jpg"; fil.setAttribute("aria-valuemax", Math.round(s.d));
  if (tele) { tele.document.title = s.titre; tele.document.getElementById("dit").textContent = [s.titre, S.quand(s), S.age(s)].filter(Boolean).join(" · "); }
  try { history.replaceState(null, "", "#s" + s.num); } catch (e) { /* file:// strict : l'adresse ne change pas */ } dire(); peindre(); if (lire) jouer();
}
function trier(n) { filtre = n; var l = VID.filter(MOI[n][1]); if (!l.length) { S.toast("Aucune vidéo de cette époque : les voici toutes"); return $("suite-dec").firstChild.click(); } liste = l; choix.forEach(function (c) { c.closest("li").hidden = liste.indexOf(T[+c.getAttribute("data-i")]) < 0; }); var p = liste.indexOf(s); if (p < 0) mettre(0, !v.paused); else { ici = p; dire(); } }
if (E.boutons) { E.boutons($("suite-dec"), MOI, trier); E.compterDecs($("suite-dec"), VID); D.addEventListener("naissance", function () { E.compterDecs($("suite-dec"), VID); }); }
$("suite-prec").addEventListener("click", function () { mettre(ici - 1, true); }); $("suite-suiv").addEventListener("click", function () { mettre(ici + 1, true); });
$("suite-alea").addEventListener("click", function () { for (var i = liste.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = liste[i]; liste[i] = liste[j]; liste[j] = t; } mettre(0, true); S.toast("Ordre mélangé"); });
$("suite-liste").addEventListener("click", function (e) { var c = e.target.closest("[data-i]"); if (c) { mettre(liste.indexOf(T[+c.getAttribute("data-i")]), true); z.scrollIntoView({ block: "center", behavior: S.reduit() ? "auto" : "smooth" }); } });
v.addEventListener("ended", function () { if (ici < liste.length - 1) mettre(ici + 1, true); else S.toast("C’était la dernière"); });
liste = VID.slice(); var h = S.souvenir(location.hash.slice(1)), p = h && liste.indexOf(h); if (p > 0) mettre(p, false); else dire();
api.suite = { longueur: function () { return liste.length; }, place: function () { return ici; }, mettre: mettre };
})();
