/* Radar des capacités (§12.1) : classes cap-* sur <html> ; une capacité absente retire un effet, jamais une fonction. */
(function () {
"use strict";
var S = function (p) { try { return CSS.supports(p); } catch (e) { return false; } };
var gl2 = false;
try {
  var c = document.createElement("canvas"), g = c.getContext("webgl2");
  gl2 = !!g;
  var perte = g && g.getExtension("WEBGL_lose_context");
  if (perte) perte.loseContext();               // libère tout de suite le contexte de détection
} catch (e) { gl2 = false; }
var C = {
  vt: "startViewTransition" in document,
  defilement: S("animation-timeline: view()"),
  debut: "CSSStartingStyleRule" in window,
  popover: HTMLElement.prototype.hasOwnProperty("popover"),
  closedby: typeof HTMLDialogElement !== "undefined" && "closedBy" in HTMLDialogElement.prototype,
  forme: S("clip-path: shape(from 0 0, line to 1px 1px, close)"),   // relevé seulement
  coin: S("corner-shape: squircle"),                                // panneaux ; repli border-radius
  equilibre: S("text-wrap: balance"),
  attrType: S("opacity: attr(data-t type(<number>), 1)"),
  selectPerso: S("appearance: base-select"),
  verreLiquide: S("backdrop-filter: url(#a)") && !!window.chrome,
  visibiliteContenu: S("content-visibility: auto"),
  webgl2: gl2,
  surlignage: typeof CSS !== "undefined" && "highlights" in CSS,
  segmenteur: typeof Intl !== "undefined" && "Segmenter" in Intl,
  cede: "scheduler" in window && "yield" in window.scheduler,
  eveil: "wakeLock" in navigator,
  sessionMedia: "mediaSession" in navigator,
  petiteTele: "documentPictureInPicture" in window,                 // la vidéo dans une fenêtre toujours visible ; repli : image dans l’image
  imageVideo: typeof HTMLVideoElement !== "undefined" && "requestVideoFrameCallback" in HTMLVideoElement.prototype // la lampe suit l’image affichée ; repli : timeupdate
};
var h = document.documentElement;
try { if (localStorage.getItem("radar-coupe") === "oui") Object.keys(C).forEach(function (k) { C[k] = false; }); } catch (e) {}
Object.keys(C).forEach(function (k) { if (C[k]) h.classList.add("cap-" + k.replace(/[A-Z]/g, function (m) { return "-" + m.toLowerCase(); })); });
window.CAPACITES = C;
})();
