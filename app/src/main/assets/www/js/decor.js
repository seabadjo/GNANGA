// Décor de la salle : cage hexagonale (jamais octogonale), tapis, grillage, tribunes en billboards,
// portique d'éclairage. Tout est généré au chargement (aucun fichier image) : léger pour le KM10.
(function () {
  const B = window.BABYLON_AECM, V3 = B.Vector3;
  const R = 4.4;                     // rayon de la cage (sommet de l'hexagone)
  const H = 1.75;                    // hauteur du grillage

  function toile(w, h, dessin) {
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    dessin(c.getContext('2d'), w, h);
    return c;
  }
  function texture(scene, nom, canvas, alpha) {
    // chaque texture reçoit son propre canvas (sans canvas fourni, Babylon peut en partager un)
    const t = new B.DynamicTexture(nom, canvas, scene, true);
    t.update(); t.hasAlpha = !!alpha;
    return t;
  }
  function mat(scene, nom, couleur, opts = {}) {
    const m = new B.StandardMaterial(nom, scene);
    m.diffuseColor = B.Color3.FromHexString(couleur);
    m.specularColor = new B.Color3(opts.spec || 0.05, opts.spec || 0.05, opts.spec || 0.05);
    if (opts.emissive) m.emissiveColor = B.Color3.FromHexString(opts.emissive);
    return m;
  }
  const hexa = i => { const a = i * Math.PI / 3; return new V3(Math.cos(a) * R, 0, Math.sin(a) * R); };

  function construire(scene) {
    scene.clearColor = new B.Color4(0.02, 0.02, 0.025, 1);
    scene.fogMode = 2;               // brouillard exponentiel : la salle se perd dans le noir
    scene.fogDensity = 0.022;
    scene.fogColor = new B.Color3(0.02, 0.02, 0.025);

    // ---------- lumières ----------
    const hemi = new B.HemisphericLight('salle', new V3(0, 1, 0), scene);
    hemi.intensity = 0.28; hemi.groundColor = new B.Color3(0.05, 0.05, 0.06);
    const key = new B.DirectionalLight('cle', new V3(0.25, -1, 0.45), scene); key.intensity = 1.25;
    const spot = new B.SpotLight('projecteur', new V3(0, 7.5, 0), new V3(0, -1, 0), 1.25, 2, scene);
    spot.intensity = 2.2;

    // ---------- sol de la salle ----------
    const sol = B.CreateGround('sol', { width: 60, height: 60 }, scene);
    sol.position.y = -0.62; sol.material = mat(scene, 'm_sol', '#0b0b0d');

    // estrade sous la cage
    const estrade = B.CreateDisc('estrade', { radius: R + 1.1, tessellation: 6 }, scene);
    estrade.rotation.x = Math.PI / 2; estrade.position.y = -0.02;
    estrade.material = mat(scene, 'm_estrade', '#141418');
    const flanc = B.CreateBox('flanc', { width: 2 * (R + 1.1), depth: 2 * (R + 1.1), height: 0.6 }, scene);
    flanc.position.y = -0.32; flanc.material = mat(scene, 'm_flanc', '#101013');
    flanc.scaling.x = 0.95;

    // ---------- tapis ----------
    const tapis = toile(1024, 1024, (g, w, h) => {
      g.fillStyle = '#2b2b30'; g.fillRect(0, 0, w, h);
      for (let i = 0; i < 9000; i++) {                // grain de la toile
        g.fillStyle = `rgba(255,255,255,${Math.random() * 0.025})`;
        g.fillRect(Math.random() * w, Math.random() * h, 2, 2);
      }
      g.save(); g.translate(w / 2, h / 2);
      g.strokeStyle = 'rgba(225,29,46,0.55)'; g.lineWidth = 10;
      g.beginPath();
      for (let i = 0; i <= 6; i++) { const a = i * Math.PI / 3; g.lineTo(Math.cos(a) * 470, Math.sin(a) * 470); }
      g.stroke();
      g.fillStyle = 'rgba(255,255,255,0.13)';
      g.font = '900 150px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.rotate(Math.PI / 2); g.fillText('GNANGA', 0, 0);
      g.beginPath(); g.arc(0, 0, 290, 0, Math.PI * 2); g.strokeStyle = 'rgba(255,255,255,0.08)'; g.lineWidth = 6; g.stroke();
      g.restore();
    });
    const sTapis = B.CreateDisc('tapis', { radius: R, tessellation: 6 }, scene);
    sTapis.rotation.x = Math.PI / 2; sTapis.position.y = 0.001;
    const mTapis = mat(scene, 'm_tapis', '#ffffff');
    mTapis.diffuseTexture = texture(scene, 't_tapis', tapis);
    sTapis.material = mTapis;

    // ---------- poteaux et boudins ----------
    const mPoteau = mat(scene, 'm_poteau', '#18181b', { spec: 0.25 });
    const mMousse = mat(scene, 'm_mousse', '#7f1018');
    for (let i = 0; i < 6; i++) {
      const p = hexa(i);
      const poteau = B.CreateBox('poteau' + i, { width: 0.12, depth: 0.12, height: H + 0.25 }, scene);
      poteau.position.set(p.x, (H + 0.25) / 2, p.z); poteau.material = mPoteau;
      const mousse = B.CreateBox('mousse' + i, { width: 0.24, depth: 0.24, height: H - 0.2 }, scene);
      mousse.position.set(p.x * 0.985, H / 2, p.z * 0.985); mousse.rotation.y = -Math.atan2(p.z, p.x);
      mousse.material = mMousse;
    }

    // ---------- grillage ----------
    const maille = toile(128, 128, (g, w) => {
      g.clearRect(0, 0, w, w);
      g.strokeStyle = 'rgba(205,205,210,0.95)'; g.lineWidth = 9;
      g.beginPath(); g.moveTo(0, w / 2); g.lineTo(w / 2, 0); g.lineTo(w, w / 2); g.lineTo(w / 2, w); g.closePath(); g.stroke();
    });
    const tMaille = texture(scene, 't_maille', maille, true);
    tMaille.uScale = 16; tMaille.vScale = 6;
    const panneaux = [];
    const mRail = mat(scene, 'm_rail', '#111114', { spec: 0.2 });
    for (let i = 0; i < 6; i++) {
      const a = hexa(i), b = hexa(i + 1), mil = a.add(b).scale(0.5), long = V3.Distance(a, b);
      const m = mat(scene, 'm_grille' + i, '#c8c8cc');
      m.diffuseTexture = tMaille; m.useAlphaFromDiffuseTexture = true; m.backFaceCulling = false;
      m.emissiveColor = new B.Color3(0.12, 0.12, 0.13);
      const p = B.CreatePlane('grille' + i, { width: long, height: H - 0.1 }, scene);
      p.position.set(mil.x, H / 2 + 0.05, mil.z);
      p.rotation.y = -Math.atan2(b.z - a.z, b.x - a.x);
      p.material = m;
      panneaux.push({ p, m, normale: mil.normalizeToNew() });
      // boudins haut et bas
      [H, 0.12].forEach((y, k) => {
        const rail = B.CreateBox('rail' + i + k, { width: long, height: k ? 0.16 : 0.12, depth: 0.12 }, scene);
        rail.position.set(mil.x, y, mil.z); rail.rotation.y = p.rotation.y; rail.material = mRail;
      });
    }

    // ---------- tribunes (billboards) ----------
    const TEINTES = ['#f1d3b8', '#e0b08a', '#c68a5e', '#a0673f', '#7a4a2a', '#5a3420', '#3b2216'];
    const HAUTS = ['#e11d2e', '#f5f5f5', '#1d4ed8', '#f59e0b', '#15803d', '#111111', '#7c3aed', '#0e7490', '#f97316', '#9ca3af'];
    const r = a => a[Math.floor(Math.random() * a.length)];
    function foule(seed) {
      return toile(1024, 256, (g, w, h) => {
        g.fillStyle = '#1a1a20'; g.fillRect(0, 0, w, h);
        for (let rang = 0; rang < 3; rang++) {
          const y0 = 40 + rang * 70, ech = 1.25 - rang * 0.05;
          for (let x = 10 + (rang % 2) * 22; x < w; x += 30 * ech) {
            const dx = x + (Math.random() - 0.5) * 6, dy = y0 + (Math.random() - 0.5) * 6;
            g.fillStyle = r(HAUTS);                                     // buste
            g.beginPath(); g.ellipse(dx, dy + 26 * ech, 13 * ech, 10 * ech, 0, Math.PI, 0); g.fill();
            g.fillRect(dx - 13 * ech, dy + 26 * ech, 26 * ech, 18 * ech);
            g.fillStyle = r(TEINTES);                                   // tête
            g.beginPath(); g.arc(dx, dy + 6 * ech, 9.5 * ech, 0, Math.PI * 2); g.fill();
            if (Math.random() < 0.18) {                                  // bras levé
              g.strokeStyle = g.fillStyle; g.lineWidth = 5 * ech;
              g.beginPath(); g.moveTo(dx + 10 * ech, dy + 18 * ech); g.lineTo(dx + 16 * ech, dy - 18 * ech); g.stroke();
            }
          }
        }
        const fondu = g.createLinearGradient(0, 0, 0, h);              // haut des tribunes dans le noir
        fondu.addColorStop(0, 'rgba(10,10,12,0.7)'); fondu.addColorStop(0.3, 'rgba(10,10,12,0)');
        g.fillStyle = fondu; g.fillRect(0, 0, w, h);
      });
    }
    const textures = [0, 1, 2].map(i => texture(scene, 't_foule' + i, foule(i)));
    const tribunes = [];
    for (let etage = 0; etage < 3; etage++) {
      const rayon = 8.2 + etage * 2.4, n = 12;
      for (let i = 0; i < n; i++) {
        const a = (i + 0.5 + etage * 0.5) / n * Math.PI * 2;
        const larg = 2 * rayon * Math.tan(Math.PI / n) + 0.05;
        const p = B.CreatePlane('tribune' + etage + '_' + i, { width: larg, height: 2.4 }, scene);
        p.position.set(Math.cos(a) * rayon, 0.6 + etage * 1.5, Math.sin(a) * rayon);
        p.rotation.y = -a - Math.PI / 2;               // tournée vers la cage
        p.rotation.x = -0.12;
        const m = new B.StandardMaterial('m_tribune' + etage + i, scene);
        // texture diffuse sans éclairage : la foule garde sa luminosité, quel que soit le projecteur
        const lum = 1 - etage * 0.18;
        m.diffuseTexture = textures[(i + etage) % 3]; m.diffuseColor = new B.Color3(lum, lum, lum);
        m.specularColor = new B.Color3(0, 0, 0); m.backFaceCulling = false;
        p.material = m;
        tribunes.push({ p, y0: p.position.y, phase: Math.random() * 6 });
      }
    }

    // lumière propre au public : uniforme (ciel et sol blancs), elle ne touche que les tribunes.
    // (dans notre version allégée de Babylon, émissif et « sans éclairage » rendent blanc ou noir)
    const lFoule = new B.HemisphericLight('lumiere_public', new V3(0, 1, 0), scene);
    lFoule.diffuse = new B.Color3(1, 1, 1); lFoule.groundColor = new B.Color3(1, 1, 1);
    lFoule.specular = new B.Color3(0, 0, 0); lFoule.intensity = 0.42;
    lFoule.includedOnlyMeshes = tribunes.map(t => t.p);
    [hemi, key, spot].forEach(l => { l.excludedMeshes = tribunes.map(t => t.p); });

    // ---------- portique d'éclairage ----------
    const mTruss = mat(scene, 'm_truss', '#1a1a1e', { spec: 0.3 });
    const mLampe = mat(scene, 'm_lampe', '#000000', { emissive: '#fff4dc' });
    for (let i = 0; i < 4; i++) {
      const a = i * Math.PI / 2;
      const poutre = B.CreateBox('truss' + i, { width: 7.2, height: 0.22, depth: 0.22 }, scene);
      poutre.position.set(Math.cos(a) * 3.6, 6.4, Math.sin(a) * 3.6); poutre.rotation.y = a + Math.PI / 2;
      poutre.material = mTruss;
      for (let k = -1; k <= 1; k++) {
        const l = B.CreateBox('lampe' + i + k, { width: 0.32, height: 0.12, depth: 0.32 }, scene);
        l.position.set(Math.cos(a) * 3.6 + Math.cos(a + Math.PI / 2) * k * 2.2, 6.25, Math.sin(a) * 3.6 + Math.sin(a + Math.PI / 2) * k * 2.2);
        l.material = mLampe;
      }
    }

    // ---------- ombres portées simples sous les combattants ----------
    const tOmbre = texture(scene, 't_ombre', toile(128, 128, (g, w) => {
      const d = g.createRadialGradient(w / 2, w / 2, 4, w / 2, w / 2, w / 2);
      d.addColorStop(0, 'rgba(0,0,0,0.6)'); d.addColorStop(1, 'rgba(0,0,0,0)');
      g.fillStyle = d; g.fillRect(0, 0, w, w);
    }), true);
    function ombre(suivre) {
      const o = B.CreateGround('ombre', { width: 1.1, height: 0.8 }, scene);
      const m = new B.StandardMaterial('m_ombre', scene);
      m.diffuseTexture = tOmbre; m.useAlphaFromDiffuseTexture = true; m.specularColor = new B.Color3(0, 0, 0);
      m.disableLighting = true; m.emissiveColor = new B.Color3(0, 0, 0);
      o.material = m; o.position.y = 0.004;
      scene.onBeforeRenderObservable.add(() => { const p = suivre(); o.position.x = p.x; o.position.z = p.z; });
      return o;
    }

    // ---------- animation : public qui bouge, grillage avant atténué ----------
    let t = 0;
    scene.onBeforeRenderObservable.add(() => {
      t += engine().getDeltaTime() / 1000;
      tribunes.forEach(s => { s.p.position.y = s.y0 + Math.sin(t * 2.2 + s.phase) * 0.025; });
      const cam = scene.activeCamera; if (!cam) return;
      const vers = cam.position.clone(); vers.y = 0; vers.normalize();
      // le pan de grillage entre la caméra et les combattants est presque transparent
      panneaux.forEach(({ m, normale }) => { m.alpha = V3.Dot(normale, vers) > 0.5 ? 0.22 : 1; });
    });
    const engine = () => scene.getEngine();

    return { R, ombre, spot };
  }

  window.Decor = { construire, R };
})();
