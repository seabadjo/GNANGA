// Icônes dessinées pour Gnanga (aucune bibliothèque) : gants, jambes, ceinture hexagonale, sac de frappe...
// Blanc = couleur principale (currentColor), rouge = accent de mouvement ou d'impact. viewBox 64×64.
(function () {
  const R = '#e11d2e', D = '#0b0b0d';
  const svg = body => `<svg class="ico" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">${body}</svg>`;

  // gant vu de côté, poing vers la droite ; t = transformation SVG
  const gant = (t = '') => `<g transform="${t}">
    <path d="M8 24h7v18H8z" fill="${R}"/>
    <path d="M15 22c0-6 4-9 10-9h15c10 0 16 6 16 15v4c0 8-6 13-15 13H26c-5 0-8-2-10-5h-1z" fill="currentColor"/>
    <path d="M27 33c6-1 11 1 13 6" stroke="${D}" stroke-width="2.6" fill="none" stroke-linecap="round"/>
    <path d="M47 17c3 3 4 7 4 11" stroke="${D}" stroke-width="2" fill="none" stroke-linecap="round"/></g>`;
  // jambe tendue vers la droite, short rouge à la hanche
  const jambe = (t = '') => `<g transform="${t}">
    <path d="M14 24l22-1 14-1c3 0 4-2 5-4l3-6c1-2 4-2 4 1l-1 9c-1 6-4 9-9 9l-15 2-23 3z" fill="currentColor"/>
    <path d="M2 18l13-1 1 20-14 2z" fill="${R}"/></g>`;
  const trait = (d, w = 3.5, c = R) => `<path d="${d}" stroke="${c}" stroke-width="${w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`;
  const hexa = (cx, cy, r) => Array.from({ length: 6 }, (_, i) => { const a = i * Math.PI / 3; return (cx + r * Math.cos(a)).toFixed(1) + ',' + (cy + r * Math.sin(a)).toFixed(1); }).join(' ');
  const eclat = (cx, cy, r1, r2, n = 8) => Array.from({ length: n * 2 }, (_, i) => { const a = i * Math.PI / n - Math.PI / 2, r = i % 2 ? r2 : r1; return (cx + r * Math.cos(a)).toFixed(1) + ',' + (cy + r * Math.sin(a)).toFixed(1); }).join(' ');
  // deux gants qui se croisent en X, poings vers le haut
  const gantsCroises = `${gant('translate(64 0) scale(-1 1) translate(8 58) rotate(-52) scale(.82) translate(-8 -30)')}${gant('translate(8 58) rotate(-52) scale(.82) translate(-8 -30)')}`;
  const garde = `${gant('translate(0 64) rotate(-90) scale(.72)')}${gant('translate(24 60) rotate(-90) scale(.72)')}`;
  const prise = `${trait('M6 28h17a9 9 0 0 1 0 18h-5', 8, 'currentColor')}${trait('M58 36H41a9 9 0 0 1 0-18h5', 8, R)}`;

  const I = {
    // ---------- coups ----------
    Lead_Jab: svg(gant('translate(10 4) scale(.84)') + trait('M3 24h9M1 32h11M3 40h9', 3)),
    Jab_Cross: svg(gant('translate(4 6) scale(.8)') + `<polygon points="${eclat(56, 31, 9, 4, 7)}" fill="${R}"/>`),
    Hook: svg(trait('M8 56C4 34 16 16 36 14', 4.5) + gant('translate(24 2) scale(.66)')),
    Uppercut: svg(trait('M10 60C6 44 10 30 22 20', 4.5) + gant('translate(22 62) rotate(-90) scale(.66)')),
    Mma_Kick: svg(jambe('translate(2 10)') + trait('M4 52h12M8 58h10', 3)),
    Roundhouse_Kick: svg(trait('M8 54A27 27 0 0 1 52 10', 4.5) + jambe('rotate(-28 32 32) translate(4 14) scale(.9)')),
    garde: svg(garde),
    // projection de judo : le corps passe par-dessus l'épaule et retombe
    projection: svg(trait('M4 50C4 12 60 10 60 40', 3) + trait('M12 56C12 24 52 22 52 48', 10, 'currentColor') + `<circle cx="52" cy="54" r="7" fill="currentColor"/><path d="M2 60h60" stroke="${R}" stroke-width="3" stroke-linecap="round"/>`),
    // combat au sol : un combattant allongé, l'autre à genoux au-dessus
    sol: svg(`<path d="M4 54h44" stroke="currentColor" stroke-width="9" stroke-linecap="round"/><circle cx="56" cy="53" r="6" fill="currentColor"/>
      <path d="M18 46l6-18h14l4 18" stroke="${R}" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/><circle cx="31" cy="18" r="7" fill="${R}"/>`),

    // ---------- menus ----------
    ceinture: svg(`<path d="M2 25h60v14H2z" fill="currentColor"/><circle cx="8" cy="32" r="2" fill="${D}"/><circle cx="56" cy="32" r="2" fill="${D}"/>
      <polygon points="${hexa(32, 32, 17)}" fill="${R}"/><polygon points="${hexa(32, 32, 9)}" fill="currentColor"/><polygon points="${hexa(32, 32, 4)}" fill="${R}"/>`),
    combat: svg(gant('translate(-5 10) scale(.66)') + gant('translate(69 10) scale(-.66 .66)') + `<polygon points="${eclat(32, 30, 10, 4, 6)}" fill="${R}"/>`),
    combattant: svg(`<circle cx="32" cy="19" r="11" fill="currentColor"/><path d="M8 60c1-18 10-24 24-24s23 6 24 24z" fill="currentColor"/>
      ${trait('M38 44c6 1 10 5 11 11M43 41l6-3M36 52l5 4', 3)}`),
    retour: svg(trait('M40 12L20 32l20 20', 7, 'currentColor') + trait('M46 32H30', 4)),
    suite: svg(trait('M24 12l20 20-20 20', 7, 'currentColor') + trait('M18 32h14', 4)),

    // ---------- fiche ----------
    age: svg(`<path d="M17 7h30v5c0 10-10 14-10 20s10 10 10 20v5H17v-5c0-10 10-14 10-20S17 22 17 12z" fill="currentColor"/>
      <path d="M24 53h16c0-6-8-9-8-13 0 4-8 7-8 13z" fill="${R}"/><path d="M26 16h12c-1 4-6 6-6 9-0-3-5-5-6-9z" fill="${R}"/>`),
    rep: svg(`<circle cx="13" cy="32" r="7" fill="currentColor"/><circle cx="51" cy="32" r="7" fill="currentColor"/><circle cx="32" cy="27" r="8" fill="currentColor"/>
      <path d="M2 60c0-12 5-18 11-18s11 6 11 18zM40 60c0-12 5-18 11-18s11 6 11 18zM19 60c0-14 6-22 13-22s13 8 13 22z" fill="currentColor"/>
      ${trait('M41 32l7-16', 5)}<circle cx="49" cy="13" r="4.5" fill="${R}"/>`),
    argent: svg(`<ellipse cx="25" cy="48" rx="17" ry="6" fill="currentColor"/><path d="M8 40h34v8H8z" fill="currentColor"/><ellipse cx="25" cy="40" rx="17" ry="6" fill="${D}"/>
      <ellipse cx="25" cy="39" rx="17" ry="6" fill="currentColor"/><path d="M8 31h34v8H8z" fill="currentColor"/><ellipse cx="25" cy="31" rx="17" ry="6" fill="${D}"/><ellipse cx="25" cy="30" rx="17" ry="6" fill="currentColor"/>
      <text x="25" y="34.5" font-size="11" font-weight="900" text-anchor="middle" fill="${R}" font-family="sans-serif">F</text>
      <path d="M40 18l20-6 3 12-20 6z" fill="${R}"/><circle cx="51.5" cy="18" r="3" fill="currentColor"/>`),
    palmares: svg(gantsCroises),
    pantheon: svg(`<polygon points="${hexa(32, 30, 12)}" fill="${R}"/><polygon points="${hexa(32, 30, 5)}" fill="currentColor"/>` +
      [0, 1, 2, 3, 4].map(i => { const a = Math.PI * (0.62 + i * 0.13); const x = 32 + 24 * Math.cos(a), y = 30 + 24 * Math.sin(a);
        return `<ellipse cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" rx="5" ry="2.4" transform="rotate(${(a * 180 / Math.PI + 60).toFixed(0)} ${x.toFixed(1)} ${y.toFixed(1)})" fill="currentColor"/>
          <ellipse cx="${(64 - x).toFixed(1)}" cy="${y.toFixed(1)}" rx="5" ry="2.4" transform="rotate(${(-a * 180 / Math.PI - 60).toFixed(0)} ${(64 - x).toFixed(1)} ${y.toFixed(1)})" fill="currentColor"/>`; }).join('')),
    retraite: svg(`<circle cx="32" cy="6" r="3.5" fill="${R}"/>${trait('M32 6L20 22M32 6l12 16', 2, 'currentColor')}
      ${gant('translate(30 18) rotate(90) scale(.5)')}${gant('translate(56 18) rotate(90) scale(.5)')}`),
    verrou: svg(trait('M21 28v-8a11 11 0 0 1 22 0v8', 6, 'currentColor') + `<polygon points="${hexa(32, 42, 17)}" fill="currentColor"/><polygon points="${hexa(32, 42, 5)}" fill="${R}"/>`),

    // ---------- stats ----------
    puissance: svg(`<polygon points="${eclat(46, 30, 18, 9, 8)}" fill="${R}"/>` + gant('translate(0 4) scale(.8)')),
    vitesse: svg(gant('translate(-2 6) scale(.78)') + `<path d="M50 4L38 30h9l-6 26 18-32h-10l7-20z" fill="${R}"/>`),
    cardio: svg(`<path d="M32 56C14 44 6 34 6 22 6 13 13 7 21 7c5 0 9 3 11 7 2-4 6-7 11-7 8 0 15 6 15 15 0 12-8 22-26 34z" fill="currentColor"/>
      ${trait('M2 32h14l5-10 7 20 6-14 4 4h24', 4)}`),
    defense: svg(garde + trait('M2 10l10 6M62 10l-10 6', 3)),
    lutte: svg(prise),

    // ---------- styles d'adversaire ----------
    frappeur: svg(gant('translate(4 4) scale(.86)')),
    kickboxeur: svg(jambe('translate(2 10)')),
    lutteur: svg(prise),
    encaisseur: svg(`<path d="M4 10h26v12H4zM34 10h26v12H34zM4 26h12v12H4zM20 26h26v12H20zM50 26h10v12H50zM4 42h26v12H4zM34 42h26v12H34z" fill="currentColor"/>
      <polygon points="${eclat(40, 32, 9, 4, 6)}" fill="${R}"/>`),

    // ---------- camp ----------
    sac: svg(`${trait('M32 2v8', 3, 'currentColor')}<path d="M20 10h24v6H20z" fill="${D}"/><rect x="18" y="14" width="28" height="46" rx="10" fill="currentColor"/>
      <path d="M18 32h28v7H18z" fill="${R}"/>`),
    patte: svg(`<circle cx="30" cy="34" r="25" fill="currentColor"/><circle cx="30" cy="34" r="14" fill="${R}"/><circle cx="30" cy="34" r="6" fill="currentColor"/>
      <path d="M54 22l8-4v32l-8-4z" fill="${D}"/>`),
    course: svg(`<path d="M6 34c6-2 12-10 16-16l8 2c4 6 12 8 22 10 6 1 9 4 9 9v3H6z" fill="currentColor"/><path d="M6 42h55v6H6z" fill="${R}"/>
      ${trait('M4 56c6-4 10-4 16 0s10 4 16 0 10-4 16 0', 3, 'currentColor')}`),
    sparring: svg(`<path d="M32 4C16 4 8 16 8 30c0 16 8 28 24 30 16-2 24-14 24-30C56 16 48 4 32 4z" fill="currentColor"/>
      <ellipse cx="32" cy="34" rx="12" ry="15" fill="${D}"/><path d="M10 34c4 0 8 4 9 12l-9 2zM54 34c-4 0-8 4-9 12l9 2z" fill="${R}"/>`),
    sable: svg(`<g transform="translate(0 -6)">${prise}</g>` + [8, 18, 28, 38, 48, 56].map((x, i) => `<circle cx="${x}" cy="${56 + (i % 2) * 4}" r="2.4" fill="${R}"/>`).join('')),
    coach: svg(`<path d="M6 30a16 16 0 0 1 16-16h26v12H34a16 16 0 1 1-28 4z" fill="currentColor"/><circle cx="22" cy="32" r="5" fill="${R}"/>
      ${trait('M48 14l10-8', 3, 'currentColor')}`),
  };
  // activités du camp → icône
  I.activite = { puissance: I.sac, vitesse: I.patte, cardio: I.course, defense: I.sparring, lutte: I.sable };

  window.Icones = I;
})();
