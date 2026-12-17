// Bruitages du combat (sons CC0 : Kenney Impact, OpenGameArt — voir tools/musique/bruitages.py).
// Web Audio : tous les sons sont décodés une fois, puis joués sans latence, avec une petite
// variation de hauteur pour que deux coups identiques ne sonnent jamais pareil.
(function () {
  const NB = { coup: 5, lourd: 5, garde: 5, pas: 5, chute: 5, swish: 6, effort: 8, douleur: 6 };
  const SEULS = ['cri_ko', 'cloche', 'foule', 'applaudir'];
  let ctx = null, maitre = null;
  const buf = {};
  let foule = null;

  function init() {
    if (ctx) return;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    ctx = new AC();
    maitre = ctx.createGain(); maitre.gain.value = 0.9; maitre.connect(ctx.destination);
    const charger = n => fetch('sfx/' + n + '.ogg').then(r => r.arrayBuffer())
      .then(a => new Promise((ok, ko) => ctx.decodeAudioData(a, ok, ko))).then(b => { buf[n] = b; }).catch(() => {});
    Object.entries(NB).forEach(([n, k]) => { for (let i = 0; i < k; i++) charger(n + i); });
    SEULS.forEach(charger);
  }
  init();   // la WebView du jeu autorise l'audio sans geste ; sinon il reprend au premier toucher
  // le navigateur n'ouvre l'audio qu'après un geste : on se branche sur le premier toucher
  addEventListener('pointerdown', () => { init(); if (ctx && ctx.state === 'suspended') ctx.resume(); }, true);
  addEventListener('keydown', () => { init(); if (ctx && ctx.state === 'suspended') ctx.resume(); }, true);
  document.addEventListener('visibilitychange', () => { if (ctx) document.hidden ? ctx.suspend() : ctx.resume(); });

  // joue « nom » (ou une variante au hasard de la famille), volume v, hauteur r, panoramique p (-1..1)
  function jouer(nom, v = 1, r = 1, p = 0, boucle = false) {
    if (!ctx) init();
    if (!ctx) return null;
    const n = NB[nom] ? nom + Math.floor(Math.random() * NB[nom]) : nom;
    const b = buf[n];
    if (!b) return null;
    const s = ctx.createBufferSource(); s.buffer = b; s.loop = boucle;
    s.playbackRate.value = r * (0.94 + Math.random() * 0.12);
    const g = ctx.createGain(); g.gain.value = v;
    let fin = g;
    if (ctx.createStereoPanner) { const pn = ctx.createStereoPanner(); pn.pan.value = Math.max(-1, Math.min(1, p)); g.connect(pn); fin = pn; }
    s.connect(g); fin.connect(maitre); s.start();
    return { s, g };
  }

  window.Sons = {
    jouer,
    // ambiance de foule en boucle, très bas, pendant le combat
    foule(on) {
      if (on && !foule) { foule = jouer('foule', 0.22, 1, 0, true); if (!foule) setTimeout(() => this.foule(true), 800); }
      if (!on && foule) { const f = foule; foule = null; f.g.gain.setTargetAtTime(0, ctx.currentTime, 0.4); setTimeout(() => f.s.stop(), 2000); }
    },
    // clameur brève : la foule réagit à un gros coup
    clameur(v = 0.5) { const c = jouer('foule', v, 1.05); if (c) { c.g.gain.setTargetAtTime(0, ctx.currentTime + 1.2, 0.5); setTimeout(() => c.s.stop(), 4000); } },
  };
})();
