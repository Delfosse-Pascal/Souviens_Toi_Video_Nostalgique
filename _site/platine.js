/* Platine : le rond du papier peint, ceint de 120 barres qui suivent le spectre réel ; publie « lecture » et « piste » pour les autres pages. */
(function () {
"use strict";
var D = document, H = D.documentElement, m = D.getElementById("audio"), P = window.PLAYLIST || [], S = window.SITE;
if (!m || !S) return;
var anneau = D.getElementById("onde-anneau"), prog = D.querySelector(".platine-progres"), cv = D.getElementById("platine-figure");
var N = 120, barres = [], pics = [], spectre = null, son = null, bandes = new Float32Array(16), raf = 0, k = 0, dernierePub = 0;
function courant() { var s = m.getAttribute("src"); return P.filter(function (p) { return p.s === s; })[0] || P[0] || {}; }
function dessiner() {
  var p = courant(), h = "", s = son = S.musique(p.sp);
  pics = p.pics || [];
  for (var i = 0; i < N; i++) h += "<rect x=\"-2.4\" y=\"-150\" width=\"4.8\" height=\"8\" transform=\"rotate(" + i / N * 360 + ")\"/>";
  anneau.innerHTML = h; barres = [].slice.call(anneau.children);
  if (p.g) p.g.forEach(function (c, j) { H.style.setProperty("--c" + (j + 1), c); });
  spectre = null; S.spectre(s, function (sp) { if (s === son) spectre = sp; });
  S.rond(cv, s); peindre();
}
function peindre() { // hauteur = onde réelle (repos) ou spectre interpolé entre les 16 bandes (lecture)
  var f = m.duration ? m.currentTime / m.duration : 0, vif = spectre && !m.paused && !S.REDUIT, niv = 0;
  if (vif) S.bandesA(spectre, m.currentTime, bandes); else bandes.fill(0);
  for (var i = 0; i < barres.length; i++) {
    var v = pics.length ? pics[Math.floor(i / N * pics.length)] : 0.2;
    if (vif) { var x = (i < N / 2 ? i : N - i) / (N / 2) * 15, j = Math.floor(x); v = bandes[j] * (1 - x + j) + bandes[Math.min(15, j + 1)] * (x - j); niv += v; }
    barres[i].setAttribute("height", (6 + v * 34).toFixed(1));
    barres[i].classList.toggle("joue", i < f * N);
  }
  prog.style.strokeDasharray = (f * 1000).toFixed(1) + " 1000";
  H.style.setProperty("--niveau", (niv / N).toFixed(3));
  if (vif && k % 3 === 0) S.rond(cv, son, bandes); // les anneaux gonflent selon les bandes réelles
  k++;
}
function boucle() { peindre(); raf = m.paused || S.REDUIT ? 0 : requestAnimationFrame(boucle); }
function publier() { if (son) { dernierePub = Date.now(); S.ecrire("piste", JSON.stringify({ sp: son.id, n: son.nom, t: +m.currentTime.toFixed(2), at: dernierePub })); } }
m.addEventListener("pics", dessiner);
m.addEventListener("timeupdate", function () { if (!raf) peindre(); if (!m.paused && Math.abs(Date.now() - dernierePub) > 5000) { publier(); S.ecrire("lecture", "1"); } });
m.addEventListener("seeked", publier);
addEventListener("storage", function (e) { if (e.key === "musique-ici" && !m.paused) m.pause(); }); // la salle d’écoute a pris la main
m.addEventListener("play", function () { publier(); S.ecrire("lecture", "1"); H.classList.add("lecture-en-cours"); if (!raf) raf = requestAnimationFrame(boucle); });
["pause", "ended"].forEach(function (e) { m.addEventListener(e, function () { S.ecrire("lecture", "0"); H.classList.remove("lecture-en-cours"); }); });
addEventListener("pagehide", function () { S.ecrire("lecture", "0"); });
if (m.getAttribute("data-pics")) dessiner();
window.PLATINE = { barres: function () { return barres.length; }, jouees: function () { return D.querySelectorAll("#onde-anneau rect.joue").length; }, spectre: function () { return !!spectre; }, bandes: function () { return Array.from(bandes); }, images: function () { return k; } };
})();
