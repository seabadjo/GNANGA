// Mode Carrière : état sauvegardé, histoire en 4 chapitres (20 combats), combats de classement générés,
// camp d'entraînement, âge, ceinture et défenses du titre. Aucune page ici : carriere.html affiche, index.html combat.
(function () {
  const CLE = 'gnanga.carriere', CLE_COMBAT = 'gnanga.combat', CLE_RES = 'gnanga.resultat', CLE_PANTHEON = 'gnanga.pantheon';
  const STATS = ['puissance', 'vitesse', 'cardio', 'defense', 'lutte'];
  const NOMS_STATS = { puissance: 'Puissance', vitesse: 'Vitesse', cardio: 'Cardio', defense: 'Défense', lutte: 'Lutte' };
  const TECH = ['Lead_Jab', 'Jab_Cross', 'Hook', 'Uppercut', 'Mma_Kick', 'Roundhouse_Kick'];
  const NOMS_TECH = { Lead_Jab: 'Jab', Jab_Cross: 'Direct', Hook: 'Crochet', Uppercut: 'Uppercut', Mma_Kick: 'Coup de pied', Roundhouse_Kick: 'Circulaire' };
  const STAT_MAX = 10, AGE_DEBUT = 20, AGE_DECLIN = 33;

  // style : quels coups l'IA préfère, et quelles stats sont plus fortes
  const STYLES = {
    frappeur:   { nom: 'Frappeur',   biais: { puissance: 1, vitesse: 1 }, poids: { Lead_Jab: 3, Jab_Cross: 3, Hook: 3, Uppercut: 2, Mma_Kick: 1, Roundhouse_Kick: 0.5 } },
    kickboxeur: { nom: 'Kickboxeur', biais: { vitesse: 1, cardio: 1 },    poids: { Lead_Jab: 2, Jab_Cross: 1, Hook: 1, Uppercut: 1, Mma_Kick: 3, Roundhouse_Kick: 3 } },
    lutteur:    { nom: 'Lutteur',    biais: { lutte: 2, cardio: 1 },      poids: { Lead_Jab: 2, Jab_Cross: 2, Hook: 3, Uppercut: 3, Mma_Kick: 1, Roundhouse_Kick: 0.5 } },
    encaisseur: { nom: 'Encaisseur', biais: { defense: 2, puissance: 1 }, poids: { Lead_Jab: 1, Jab_Cross: 2, Hook: 3, Uppercut: 2, Mma_Kick: 1, Roundhouse_Kick: 1 } },
  };

  const CHAPITRES = [
    { titre: 'La cour', lieu: 'Cour de lutte du quartier', fond: ['#4a3420', '#140d08'], intro: [
      ['', "Abidjan. Dans la cour de lutte du quartier, le sable est chaud et la foule est debout."],
      ['Awa', "Grand frère, tout le monde parle de toi. Mais ici, personne ne te prend au sérieux."],
      ['moi', "Alors je vais leur montrer."],
      ['', "Au fond de la cour, un vieil homme regarde sans rien dire. Autrefois, on l'appelait Papa Séry, le champion."]] },
    { titre: 'La salle', lieu: 'Salle de Papa Séry', fond: ['#3a1d1d', '#0f0909'], intro: [
      ['', "La salle de Papa Séry : une cage rouillée, deux sacs de frappe, un ventilateur qui tourne quand il veut."],
      ['Papa Séry', "Le loyer tombe dans deux mois. Si on ne paie pas, le Roi Kass rachète la salle."],
      ['Awa', "Alors on gagne des combats, et on paie le loyer avec les cachets !"]] },
    { titre: 'La ligue', lieu: 'Gymnase national', fond: ['#1d2a3a', '#080b10'], intro: [
      ['', "Le Gymnase national. Des tribunes, des caméras, et une ligue où chaque victoire compte au classement."],
      ['Awa', "Grand frère, ton combat passe à la télé !"],
      ['Papa Séry', "Le Roi Kass est au sommet. Pour l'atteindre, il faut monter marche après marche."]] },
    { titre: 'La ceinture', lieu: 'Grande Arène', fond: ['#3a2f12', '#0d0a04'], intro: [
      ['', "La Grande Arène. Projecteurs, musique, des milliers de spectateurs. Ici se joue la ceinture Gnanga."],
      ['Papa Séry', "Quatre combattants nous séparent du Roi. Ils viennent de toute l'Afrique de l'Ouest."],
      ['Awa', "Et toute la cour sera dans les tribunes."]] },
  ];

  const KASS = { peau: '#3b2216', short: '#f59e0b', gants: '#f59e0b', taille: 1.04, carrure: 1.12, corpulence: 1.04, bras: 1.06 };
  const H = (ch, nom, surnom, style, niveau, intro, victoire, o = {}) => Object.assign({ ch, nom, surnom, style, niveau, intro, victoire }, o);
  const HISTOIRE = [
    H(0, 'Bamba', 'Gros Caillou', 'encaisseur', 1,
      [['Bamba', "Le petit lutteur veut jouer dans la cage ? Je suis un caillou, tu vas te casser les mains."], ['Awa', "Garde les mains hautes, et frappe quand il s'ouvre."]],
      [['Awa', "Le caillou est tombé ! Toute la cour crie ton nom !"]]),
    H(0, 'Koné', 'Petit Piment', 'frappeur', 1.5,
      [['Koné', "Moi je suis rapide. Je pique, je pique, je pique."], ['', "Papa Séry s'est rapproché du grillage."]],
      [['Papa Séry', "Pas mal. Mais tu frappes avec les bras, pas avec les hanches."]]),
    H(0, 'Yapi', 'La Machette', 'kickboxeur', 2,
      [['Awa', "Attention, Yapi donne des coups de pied comme une machette."], ['Yapi', "Reste à distance, si tu peux."]],
      [['', "Dans la cour, on commence à parier sur toi."]]),
    H(0, 'Djédjé', 'Le Boss de la cour', 'lutteur', 2.5,
      [['Djédjé', "Cette cour, c'est chez moi depuis cinq ans. Personne ne me la prend."], ['moi', "Il y a un début à tout."]],
      [['Djédjé', "... Respect. La cour est à toi."], ['Awa', "Grand frère, Papa Séry veut te parler !"]]),
    H(0, 'Tiémoko', 'Le Disciple', 'frappeur', 3,
      [['Papa Séry', "J'ai été champion. Un homme m'a tout pris : le Roi Kass."], ['Papa Séry', "Tiémoko est mon dernier élève. Bats-le, et je t'entraîne."]],
      [['Papa Séry', "Demain, six heures, à ma salle. On commence le vrai travail."], ['', "Papa Séry t'apprend l'uppercut."]], { tech: ['Uppercut'] }),

    H(1, 'Doumbia', 'Le Douanier', 'frappeur', 3,
      [['Doumbia', "Personne ne passe sans payer. Même pas toi."]],
      [['Papa Séry', "Tu as tourné les hanches. Enfin."]]),
    H(1, 'Gnagne', 'Tonnerre', 'kickboxeur', 3.5,
      [['Awa', "Il paraît qu'il a cassé trois mâchoires avec son pied."], ['Papa Séry', "Alors nous aussi, on va apprendre à lever la jambe."]],
      [['Papa Séry', "Bien. Maintenant, à toi de donner des coups de pied."], ['', "Tu apprends le coup de pied."]], { tech: ['Mma_Kick'] }),
    H(1, 'Aka', 'Mur de Béton', 'encaisseur', 3.5,
      [['Aka', "Frappe. Frappe encore. Je ne tombe jamais."], ['Papa Séry', "Un mur, ça tombe par la base. Va au corps."]],
      [['Awa', "Le mur s'est effondré ! Le vendeur de garba du coin veut afficher ta photo !"], ['', "Premier sponsor : 20 000 FCFA."]], { argent: 20000 }),
    H(1, 'Fofana', 'Le Serpent', 'kickboxeur', 4,
      [['Fofana', "Tu ne me verras pas venir."]],
      [['Papa Séry', "Le loyer est presque payé. Reste concentré."]]),
    H(1, 'Sylla', 'Le Bras Droit', 'frappeur', 4.5,
      [['', "Un 4x4 noir s'arrête devant la salle. Le Roi Kass en descend."], ['Roi Kass', "Papa Séry, toujours à jouer avec des enfants ? Mon bras droit va régler ça."], ['Sylla', "Le Roi m'envoie. Après ce soir, cette salle est à lui."]],
      [['Roi Kass', "Profite, petit. On se reverra à la ligue."], ['Papa Séry', "Le loyer est payé. Et tu es prêt pour mon coup de pied circulaire, celui qui m'a fait champion."], ['', "Tu apprends le coup de pied circulaire."]], { tech: ['Roundhouse_Kick'] }),

    H(2, 'Traoré', 'Le Professeur', 'lutteur', 5,
      [['Traoré', "J'ai étudié tous tes combats. Je connais tes habitudes."]],
      [['Papa Séry', "Les habitudes, ça se change. Bravo."]]),
    H(2, "N'Guessan", 'Coup de Massue', 'frappeur', 5.5,
      [['Awa', "Il a gagné ses dix derniers combats par KO."]],
      [['', "Ton nom entre dans le top 10 du classement."]]),
    H(2, 'Diabaté', 'Le Faucon', 'kickboxeur', 5.5,
      [['Diabaté', "Je frappe d'en haut, comme un faucon."]],
      [['Awa', "Les journalistes veulent t'interviewer !"]]),
    H(2, 'Kouadio', 'Bulldozer', 'encaisseur', 6,
      [['Papa Séry', "Gagne ce combat, et le Roi Kass ne pourra plus t'éviter."]],
      [['Speaker', "Mesdames et messieurs... le Roi Kass accepte le défi !"]]),
    H(2, 'Kass', 'Le Roi', 'frappeur', 8.5,
      [['Roi Kass', "Tu es courageux, petit. Mais le courage ne suffit pas contre un roi."], ['Papa Séry', "N'aie pas peur de lui. S'il n'avait pas peur de toi, il ne parlerait pas autant."]],
      [['Roi Kass', "Un coup de chance. La ceinture, tu ne l'auras jamais."], ['Speaker', "Énorme surprise au Gymnase national !"]],
      { look: KASS, perteOk: true, defaite: [['Roi Kass', "Retourne dans ta cour, petit."], ['Papa Séry', "Relève-toi. Moi aussi, j'ai perdu contre lui la première fois. Pas la dernière."]] }),

    H(3, 'Zadi', "L'Éclair", 'kickboxeur', 6.5,
      [['Zadi', "Avant que tu voies mon pied, tu seras au sol."]],
      [['Papa Séry', "Plus que trois."]]),
    H(3, 'Ndiaye', 'Le Lion de Dakar', 'encaisseur', 7,
      [['Ndiaye', "J'ai fait le voyage depuis Dakar pour toi. Ne me déçois pas."]],
      [['Ndiaye', "Tu mérites ta place. Va chercher cette ceinture."]]),
    H(3, 'Okafor', 'Lagos Express', 'frappeur', 7.5,
      [['Awa', "Il frappe vite, très vite. Garde ta garde !"]],
      [['', "Il ne reste qu'un combat avant le Roi."]]),
    H(3, 'Ngono', 'Le Taureau de Douala', 'lutteur', 8,
      [['Ngono', "Le Roi Kass m'a payé pour te casser avant la finale."], ['Papa Séry', "Voilà comment il gagne. Montre-lui comment on gagne, nous."]],
      [['Roi Kass', "Très bien, petit. Viens chercher ma ceinture. Si tu peux."]]),
    H(3, 'Kass', 'Le Roi', 'frappeur', 9.5,
      [['Speaker', "Combat pour la ceinture Gnanga ! Le champion, le Roi Kass, contre le challenger de la cour : {moi} !"],
       ['Papa Séry', "Il y a dix ans, j'ai perdu cette ceinture contre lui. Ce soir, tu ne te bats pas pour moi. Tu te bats pour toi."],
       ['Roi Kass', "Ce soir, je te renvoie dans le sable."]],
      [['Speaker', "ET LE NOUVEAU CHAMPION GNANGA... {moi} !"], ['Papa Séry', "Merci, petit. Merci."], ['Awa', "Grand frère... tu l'as fait."],
       ['', "Le Roi est tombé. Mais un champion doit défendre son titre : les challengers arrivent déjà."]], { look: KASS, titre: true }),
  ];
  // victoires de classement (10 de réputation chacune) à gagner avant chaque combat d'histoire : ~34 au total
  const REQ = [0, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2];

  const PRENOMS = ['Konan', 'Kouamé', 'Kouassi', "N'Dri", 'Gnamien', 'Brou', 'Tano', 'Assi', 'Dibi', 'Ehui', 'Gohou', 'Zézé', 'Seka', 'Bléou', 'Digbeu',
    'Amani', 'Diomandé', 'Sangaré', 'Kéita', 'Dosso', 'Yobouet', 'Akré', 'Tapé', 'Gnahoré', 'Kipré', 'Boka', 'Lago', 'Méité'];
  const PRENOMS_LOIN = ['Diop', 'Faye', 'Okoro', 'Adebayo', 'Mensah', 'Asante', 'Ouédraogo', 'Mbida', 'Eyenga', 'Sow', 'Bah', 'Camara'];
  const SURNOMS = ['Le Bulldozer', 'Panthère', 'Le Marteau', 'Petit Lion', 'Le Sorcier', 'Gbaka', 'Le Requin', 'Kpakpato', 'Le Volcan', 'Tête Dure',
    'Le Boucher', 'La Fusée', 'Le Gorille', 'Mamba', 'Le Bûcheron', 'Le Taureau', 'Python', "L'Ouragan", 'Le Roc', 'Le Fantôme', 'Coup Sec', 'La Foudre'];

  // ---------- outils ----------
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  function rng(graine) {
    let h = 1779033703 ^ graine.length;
    for (const c of graine) { h = Math.imul(h ^ c.charCodeAt(0), 3432918353); h = h << 13 | h >>> 19; }
    return () => { h = Math.imul(h ^ h >>> 16, 2246822507); h = Math.imul(h ^ h >>> 13, 3266489909); h ^= h >>> 16; return (h >>> 0) / 4294967296; };
  }
  const arrondi = (v, pas = 500) => Math.round(v / pas) * pas;
  const fcfa = v => v.toLocaleString('fr-FR').replace(/ | /g, ' ') + ' FCFA';

  function adversaire(type, nom, surnom, style, niveau, graine, look) {
    const r = rng(graine || nom + surnom);
    const A = window.Apparence;
    const pick = a => a[Math.floor(r() * a.length)];
    const v = (a, b) => +(a + r() * (b - a)).toFixed(2);
    const lk = Object.assign({}, A.DEFAUT, {
      nom, surnom, peau: pick(A.TEINTES), short: pick(A.SHORTS), gants: '#151515',
      taille: v(0.95, 1.05), carrure: v(0.95, 1.1), corpulence: style === 'encaisseur' ? v(1.04, 1.15) : v(0.94, 1.08), bras: v(0.95, 1.1),
    }, look || {});
    const stats = {};
    STATS.forEach(s => { stats[s] = clamp(Math.round(niveau + (STYLES[style].biais[s] || 0) - 0.6 + r() * 1.2), 1, 12); });
    return { type, nom, surnom, style, niveau: +niveau.toFixed(1), stats, look: lk };
  }

  function ia(adv) {
    const n = adv.niveau, st = adv.style;
    return {
      agressivite: clamp(0.22 + 0.035 * n + (st === 'frappeur' ? 0.08 : st === 'encaisseur' ? -0.06 : 0), 0.15, 0.7),
      garde: clamp(0.12 + 0.04 * n + (st === 'encaisseur' ? 0.1 : 0), 0.1, 0.6),
      esquive: clamp(0.04 + 0.025 * n + (st === 'kickboxeur' ? 0.05 : 0), 0.02, 0.35),
      poids: Object.assign({}, STYLES[st].poids, n < 2 ? { Roundhouse_Kick: 0 } : {}),
    };
  }

  // ---------- état ----------
  function charger() {
    try { const s = JSON.parse(localStorage.getItem(CLE) || 'null'); return s && s.v === 1 ? s : null; } catch (e) { return null; }
  }
  function enregistrer(s) { localStorage.setItem(CLE, JSON.stringify(s)); }
  function nouvelle() {
    const s = {
      v: 1, age: AGE_DEBUT, combats: 0, victoires: 0, defaites: 0, nuls: 0, ko: 0, rep: 0, repPalier: 0, argent: 5000,
      stats: { puissance: 3, vitesse: 3, cardio: 3, defense: 3, lutte: 5 },     // lutteur traditionnel : bon en lutte, le reste à construire
      techniques: ['Lead_Jab', 'Jab_Cross', 'Hook'], histoire: 0, titre: false, defenses: 0, champion: null,
      choix: null, combatEnCours: null, vus: {}, debut: Date.now(),
    };
    enregistrer(s);
    return s;
  }
  function moi() {
    const l = window.Apparence.charger();
    return { look: l, affiche: l.surnom || l.nom || 'Petit', nom: l.nom || 'Toi' };
  }
  function chapitre(s) { return CHAPITRES[Math.min(3, Math.floor(Math.min(s.histoire, 19) / 5))]; }

  function histoireAdv(i) {
    const h = HISTOIRE[i];
    const a = adversaire('histoire', h.nom, h.surnom, h.style, h.niveau, 'h' + i + h.nom, h.look);
    a.index = i;
    return a;
  }
  // niveau de référence des combats de classement : un peu sous le prochain combat d'histoire
  function niveauBase(s) {
    if (s.histoire < 20) return HISTOIRE[s.histoire].niveau - 0.3;
    return 9 + Math.min(1.5, s.defenses * 0.25);
  }
  function genererChoix(s) {
    const base = niveauBase(s), loin = s.histoire >= 15;
    const ecarts = [[-1.2, 'Facile'], [-0.4, 'Égal'], [0.4, 'Risqué']];
    s.choix = ecarts.map(([d, label], i) => {
      const r = Math.random;
      const pool = loin && r() < 0.5 ? PRENOMS_LOIN : PRENOMS;
      const nom = pool[Math.floor(r() * pool.length)];
      const surnom = SURNOMS[Math.floor(r() * SURNOMS.length)];
      const styles = Object.keys(STYLES);
      const a = adversaire('classement', nom, surnom, styles[Math.floor(r() * styles.length)], clamp(base + d, 0.8, 10), 'c' + s.combats + i + nom + Math.random());
      a.label = label;
      return a;
    });
  }

  // ce que le joueur peut affronter maintenant
  function prochains(s) {
    const o = { histoire: null, verrou: null, classement: [], defense: null, reconquete: null };
    if (s.histoire < 20) {
      const a = histoireAdv(s.histoire), besoin = REQ[s.histoire] * 10;
      if (s.repPalier >= besoin) o.histoire = a;
      else o.verrou = { adv: a, manque: besoin - s.repPalier, besoin };
    } else if (s.titre) {
      const r = rng('d' + s.defenses + s.debut);
      const pool = r() < 0.5 ? PRENOMS_LOIN : PRENOMS;
      const styles = Object.keys(STYLES);
      o.defense = adversaire('defense', pool[Math.floor(r() * pool.length)], SURNOMS[Math.floor(r() * SURNOMS.length)],
        styles[Math.floor(r() * styles.length)], niveauBase(s), 'd' + s.defenses + s.debut);
      return o;
    } else if (s.champion) {
      if (s.repPalier >= 20) o.reconquete = Object.assign({}, s.champion, { type: 'reconquete' });
      else o.verrou = { adv: Object.assign({}, s.champion, { type: 'reconquete' }), manque: 20 - s.repPalier, besoin: 20 };
    }
    if (!s.choix) { genererChoix(s); enregistrer(s); }
    o.classement = s.choix;
    return o;
  }

  function titreCombat(s, adv) {
    if (adv.type === 'histoire') return 'Chapitre ' + (HISTOIRE[adv.index].ch + 1) + ' · ' + CHAPITRES[HISTOIRE[adv.index].ch].titre;
    if (adv.type === 'defense') return 'Défense du titre n°' + (s.defenses + 1);
    if (adv.type === 'reconquete') return 'Reconquête de la ceinture';
    return 'Combat de classement';
  }

  // prépare le combat pour index.html et y va
  function lancer(s, adv) {
    const id = Date.now();
    s.combatEnCours = { id, adv };
    enregistrer(s);
    const m = moi();
    localStorage.setItem(CLE_COMBAT, JSON.stringify({
      mode: 'carriere', id, titre: titreCombat(s, adv), arene: chapitre(s).lieu,
      moi: { stats: s.stats, techniques: s.techniques },
      lui: { look: adv.look, stats: adv.stats, style: adv.style, niveau: adv.niveau },
      ia: ia(adv),
    }));
    localStorage.removeItem(CLE_RES);
    location.href = 'index.html?mode=carriere';
  }

  // résultat renvoyé par index.html : récompenses, histoire, âge. Renvoie de quoi afficher l'écran de résultat.
  function resultatEnAttente(s) {
    try {
      const r = JSON.parse(localStorage.getItem(CLE_RES) || 'null');
      return r && s.combatEnCours && r.id === s.combatEnCours.id ? r : null;
    } catch (e) { return null; }
  }
  function appliquer(s, res) {
    const adv = s.combatEnCours.adv, lignes = [], planches = [];
    const gagne = res.victoire && !res.nul, ko = gagne && res.methode === 'KO';
    s.combats++;
    if (res.nul) s.nuls++; else if (gagne) s.victoires++; else s.defaites++;
    if (ko) s.ko++;
    const gainRep = v => { s.rep = Math.max(0, s.rep + v); s.repPalier = Math.max(0, s.repPalier + v); if (v) lignes.push(['rep', (v > 0 ? '+' : '') + v]); };
    const gainArgent = v => { v = arrondi(v); if (v > 0) { s.argent += v; lignes.push(['argent', '+' + fcfa(v)]); } };
    const bourse = 2000 + 2500 * adv.niveau;

    if (adv.type === 'classement') {
      if (gagne) { gainRep(ko ? 14 : 10); gainArgent(bourse); }
      else if (res.nul) gainArgent(bourse * 0.5);
      else { gainRep(-5); gainArgent(bourse * 0.3); }
    } else if (adv.type === 'histoire') {
      const h = HISTOIRE[adv.index];
      if (gagne || h.perteOk) {
        planches.push(...(gagne ? h.victoire : h.defaite));
        if (gagne) { s.rep += 20; lignes.push(['rep', '+20']); }
        gainArgent(gagne ? 8000 + 4000 * adv.niveau : bourse * 0.5);
        if (gagne || h.perteOk) {
          (h.tech || []).forEach(t => { if (!s.techniques.includes(t)) { s.techniques.push(t); lignes.push([t, 'NOUVEAU']); } });
          if (h.argent) { s.argent += h.argent; lignes.push(['argent', '+' + fcfa(h.argent)]); }
          if (h.titre && gagne) { s.titre = true; lignes.push(['ceinture', 'CHAMPION']); }
          s.histoire++; s.repPalier = 0;
        }
      } else { gainRep(-5); gainArgent(bourse * 0.3); lignes.push(['verrou', '']); }
    } else if (adv.type === 'defense') {
      if (gagne) { s.defenses++; gainArgent(40000 + 5000 * s.defenses); lignes.push(['ceinture', '×' + s.defenses]); }
      else if (!res.nul) { s.titre = false; s.champion = Object.assign({}, adv, { type: 'reconquete' }); s.repPalier = 0; lignes.push(['ceinture', '−']); gainArgent(15000); }
      else { lignes.push(['ceinture', '=']); gainArgent(20000); }
    } else if (adv.type === 'reconquete') {
      if (gagne) { s.titre = true; s.champion = null; lignes.push(['ceinture', 'CHAMPION']); gainArgent(50000); }
      else { gainRep(-5); s.repPalier = 0; gainArgent(10000); }
    }

    // âge : un an tous les 4 combats ; après 33 ans, une stat baisse chaque année
    const age = AGE_DEBUT + Math.floor(s.combats / 4);
    if (age > s.age) {
      s.age = age;
      lignes.push(['age', age + ' ans']);
      if (age > AGE_DECLIN) {
        const st = STATS[Math.floor(Math.random() * STATS.length)];
        if (s.stats[st] > 1) { s.stats[st]--; lignes.push([st, '−1']); }
      }
    }
    s.combatEnCours = null; s.choix = null;
    localStorage.removeItem(CLE_RES);
    enregistrer(s);
    return { gagne, nul: !!res.nul, methode: res.methode, lignes, planches, adv };
  }

  // camp d'entraînement : 3 activités tirées parmi 5 ; Papa Séry double le gain contre un cachet
  const ACTIVITES = [
    { stat: 'puissance', nom: 'Sac de frappe', texte: 'Des séries de crochets et de directs jusqu’à ne plus sentir les bras.' },
    { stat: 'vitesse', nom: "Pattes d'ours", texte: 'Enchaînements rapides sur les pattes tenues par Awa.' },
    { stat: 'cardio', nom: 'Course sur la plage', texte: 'Port-Bouët au lever du soleil, dans le sable mouillé.' },
    { stat: 'defense', nom: 'Sparring', texte: 'Trois rounds à esquiver et bloquer les coups d’un partenaire.' },
    { stat: 'lutte', nom: 'Lutte dans le sable', texte: 'Retour à la cour : projections et équilibre.' },
  ];
  const PRIX_COACH = 10000;
  function activites() {
    const a = ACTIVITES.slice();
    for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
    return a.slice(0, 3);
  }
  function entrainer(s, stat, coach) {
    const gain = coach && s.argent >= PRIX_COACH && s.histoire >= 5 ? 2 : 1;
    if (gain === 2) s.argent -= PRIX_COACH;
    const avant = s.stats[stat];
    s.stats[stat] = Math.min(STAT_MAX, avant + gain);
    enregistrer(s);
    return s.stats[stat] - avant;
  }

  // retraite : le palmarès entre au Panthéon, la carrière s'arrête
  function pantheon() { try { return JSON.parse(localStorage.getItem(CLE_PANTHEON) || '[]'); } catch (e) { return []; } }
  function retraite(s) {
    const m = moi(), p = pantheon();
    p.unshift({ nom: m.look.nom || 'Sans nom', surnom: m.look.surnom || '', age: s.age, victoires: s.victoires, defaites: s.defaites, nuls: s.nuls,
      ko: s.ko, titre: s.titre || s.histoire >= 20, defenses: s.defenses, date: Date.now() });
    localStorage.setItem(CLE_PANTHEON, JSON.stringify(p.slice(0, 30)));
    localStorage.removeItem(CLE);
  }

  window.Carriere = {
    STATS, NOMS_STATS, TECH, NOMS_TECH, STYLES, CHAPITRES, HISTOIRE, REQ, STAT_MAX, PRIX_COACH, AGE_DECLIN,
    charger, enregistrer, nouvelle, moi, chapitre, prochains, lancer, resultatEnAttente, appliquer, activites, entrainer,
    pantheon, retraite, fcfa,
  };
})();
