// Bande-son de Gnanga : 5 thèmes orchestraux de ~3 min produits dans FL Studio
// (tools/musique/themes_epiques.py → FL + sforzando/VSCO 2 → decouper.py).
// Menus : Héritage / Trône. Combat : Désert, Fierté ou Arène au hasard.
// Le morceau en cours reprend où il en était d'un écran à l'autre.
(function () {
  const COMBAT = /index\.html/.test(location.pathname);
  const LISTE = COMBAT ? ['desert', 'fierte', 'arene'] : ['heritage', 'trone'];
  const K = 'gnanga.musique';
  let etat = {};
  try { etat = JSON.parse(sessionStorage.getItem(K) || '{}'); } catch (e) {}
  let i = LISTE.indexOf(etat.nom);
  if (i < 0) i = Math.floor(Math.random() * LISTE.length);
  const a = new Audio();
  // plus bas pendant le combat pour laisser entendre les coups
  a.volume = COMBAT ? 0.32 : 0.6;
  const charger = (n, t) => {
    a.src = 'audio/' + LISTE[n] + '.ogg';
    if (t) a.addEventListener('loadedmetadata', () => { a.currentTime = t; }, { once: true });
  };
  charger(i, LISTE[i] === etat.nom ? etat.t : 0);
  const lancer = () => a.play().catch(() => {});
  a.addEventListener('ended', () => { i = (i + 1) % LISTE.length; charger(i, 0); lancer(); });
  lancer();
  // si le navigateur exige un geste, la musique part au premier toucher
  addEventListener('pointerdown', lancer, { once: true });
  const garder = () => sessionStorage.setItem(K, JSON.stringify({ nom: LISTE[i], t: a.currentTime }));
  addEventListener('pagehide', garder);
  setInterval(garder, 1000);
  document.addEventListener('visibilitychange', () => { document.hidden ? a.pause() : lancer(); });
  window.Musique = a;
})();
