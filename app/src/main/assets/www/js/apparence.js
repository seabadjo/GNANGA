// Apparence d'un combattant : couleurs, morphologie, tatouages. Partagé par le créateur et le combat.
// Un seul modèle 3D pour tout le monde : tout est appliqué au chargement.
//  - peau et short sont peints dans une texture (1024 px) ; les tatouages sont un calque au-dessus,
//    indépendant de la couleur de peau ;
//  - la morphologie déplace les sommets en pose de repos selon leurs poids d'os : le corps modifié
//    reste correct dans toutes les animations.
(function () {
  const B = window.BABYLON_AECM;
  const CLE = 'gnanga.combattant';
  const TEX = 1024;

  const DEFAUT = {
    nom: '', surnom: '',
    peau: '#5a3420', short: '#b01e23', gants: '#151515',
    taille: 1, carrure: 1, corpulence: 1, bras: 1, jambes: 1,
    tatouages: null            // PNG (data URL) du calque de dessin
  };
  const TEINTES = ['#f1d3b8', '#e0b08a', '#c68a5e', '#a0673f', '#7a4a2a', '#5a3420', '#3b2216'];
  const SHORTS = ['#b01e23', '#1d4ed8', '#111111', '#f5f5f5', '#15803d', '#f59e0b', '#7c3aed', '#0e7490'];

  function charger() {
    try { return Object.assign({}, DEFAUT, JSON.parse(localStorage.getItem(CLE) || 'null') || {}); }
    catch (e) { return Object.assign({}, DEFAUT); }
  }
  function enregistrer(look) {
    localStorage.setItem(CLE, JSON.stringify(look));
  }
  function aleatoire() {
    const r = a => a[Math.floor(Math.random() * a.length)];
    const v = (a, b) => +(a + Math.random() * (b - a)).toFixed(2);
    return Object.assign({}, DEFAUT, { peau: r(TEINTES), short: r(SHORTS), taille: v(0.95, 1.05), carrure: v(0.95, 1.08), corpulence: v(0.95, 1.1), bras: v(0.95, 1.1) });
  }

  // ---------- préparation d'un combattant chargé (une fois) ----------
  // f = { root, meshes } ; renvoie l'objet « peau » attaché à f.peau
  function preparer(f, scene) {
    const parts = f.meshes.filter(m => m.getTotalVertices && m.getTotalVertices() > 0 && m.skeleton);
    const sk = parts[0].skeleton;
    // positions des os en pose de repos, dans l'espace du maillage
    const os = {};
    sk.bones.forEach(b => {
      const inv = b.getAbsoluteInverseBindMatrix ? b.getAbsoluteInverseBindMatrix() : b.getInvertedAbsoluteTransform();
      const m = new B.Matrix(); inv.invertToRef(m);
      os[b.name.replace('mixamorig:', '')] = m.getTranslation();
    });
    const noms = sk.bones.map(b => b.name.replace('mixamorig:', ''));
    parts.forEach(m => {
      m._g = {
        pos: Float32Array.from(m.getVerticesData('position')),
        ind: m.getVerticesData('matricesIndices'), w: m.getVerticesData('matricesWeights'),
        indX: m.getVerticesData('matricesIndicesExtra'), wX: m.getVerticesData('matricesWeightsExtra'),
        uv: m.getVerticesData('uv'), idx: m.getIndices()
      };
    });

    // texture partagée : couche de base (couleurs) + calque de dessin
    const toileTex = document.createElement('canvas'); toileTex.width = toileTex.height = TEX;
    const tex = new B.DynamicTexture('peau_tex', toileTex, scene, true, undefined, undefined, false);   // canvas propre à ce combattant
    tex.wrapU = tex.wrapV = 0;          // clamp
    const base = document.createElement('canvas'); base.width = base.height = TEX;
    const dessin = document.createElement('canvas'); dessin.width = dessin.height = TEX;
    parts.forEach(m => {
      const n = m.material && m.material.name;
      if (n === 'peau' || n === 'short') {
        m.material.albedoTexture = tex; m.material.albedoColor = new B.Color3(1, 1, 1);
        m.material.metallic = 0; m.material.roughness = n === 'peau' ? 0.6 : 0.85;
      }
      if (n === 'gants') { m.material.metallic = 0; m.material.roughness = 0.45; }
    });
    f.peau = { tex, base, dessin, parts, os, noms };
    return f.peau;
  }

  function hex(c) { return B.Color3.FromHexString(c).toLinearSpace(); }

  // peint chaque triangle de la couche de base avec la couleur de sa zone
  function peindreBase(p, look) {
    const ctx = p.base.getContext('2d');
    ctx.fillStyle = look.peau; ctx.fillRect(0, 0, TEX, TEX);
    p.parts.forEach(m => {
      const n = m.material && m.material.name;
      if (n !== 'peau' && n !== 'short') return;
      const c = n === 'peau' ? look.peau : look.short;
      const { uv, idx } = m._g;
      if (!uv) return;
      ctx.fillStyle = ctx.strokeStyle = c; ctx.lineWidth = 3; ctx.lineJoin = 'round';
      ctx.beginPath();
      for (let i = 0; i < idx.length; i += 3) {
        for (let k = 0; k < 3; k++) {
          const v = idx[i + k];
          const x = uv[v * 2] * TEX, y = uv[v * 2 + 1] * TEX;
          k ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
        }
        ctx.closePath();
      }
      ctx.fill(); ctx.stroke();       // le trait déborde un peu : pas de liseré aux coutures UV
    });
  }
  function composer(p) {
    const ctx = p.tex.getContext();
    ctx.globalCompositeOperation = 'source-over';
    ctx.drawImage(p.base, 0, 0); ctx.drawImage(p.dessin, 0, 0);
    p.tex.update(false);
  }

  // ---------- morphologie ----------
  function poids(g, i, noms) {
    const w = {};
    for (let k = 0; k < 4; k++) {
      const ww = g.w[i * 4 + k]; if (ww > 0) w[noms[g.ind[i * 4 + k]]] = (w[noms[g.ind[i * 4 + k]]] || 0) + ww;
      if (g.wX) { const wx = g.wX[i * 4 + k]; if (wx > 0) w[noms[g.indX[i * 4 + k]]] = (w[noms[g.indX[i * 4 + k]]] || 0) + wx; }
    }
    return w;
  }
  function radial(px, py, pz, a, b, k) {
    // pousse le point loin de l'axe [a, b] d'un facteur k
    const ab = b.subtract(a), ap = new B.Vector3(px - a.x, py - a.y, pz - a.z);
    const t = Math.max(0, Math.min(1, B.Vector3.Dot(ap, ab) / ab.lengthSquared()));
    const cx = a.x + ab.x * t, cy = a.y + ab.y * t, cz = a.z + ab.z * t;
    return [cx + (px - cx) * k, cy + (py - cy) * k, cz + (pz - cz) * k];
  }
  function morpher(p, look) {
    const o = p.os;
    const S = (n, w) => w[n] || 0;
    const zTorse = o.Spine1.z;
    p.parts.forEach(m => {
      const g = m._g, src = g.pos, out = new Float32Array(src.length);
      for (let i = 0; i < src.length / 3; i++) {
        let x = src[i * 3], y = src[i * 3 + 1], z = src[i * 3 + 2];
        const w = poids(g, i, p.noms);
        // corpulence : ventre, taille, bas du dos
        const wb = S('Hips', w) * 0.6 + S('Spine', w) + S('Spine1', w) * 0.8 + S('Spine2', w) * 0.35;
        if (wb && look.corpulence !== 1) {
          const k = (look.corpulence - 1) * wb;
          x *= 1 + k; z = zTorse + (z - zTorse) * (1 + k * 1.25);
        }
        // bras et jambes : épaisseur autour de l'os
        for (const L of ['Left', 'Right']) {
          const wa = S(L + 'Arm', w), wf = S(L + 'ForeArm', w);
          if ((wa || wf) && look.bras !== 1) {
            if (wa) [x, y, z] = radial(x, y, z, o[L + 'Arm'], o[L + 'ForeArm'], 1 + (look.bras - 1) * wa);
            if (wf) [x, y, z] = radial(x, y, z, o[L + 'ForeArm'], o[L + 'Hand'], 1 + (look.bras - 1) * 0.7 * wf);
          }
          const wu = S(L + 'UpLeg', w), wl = S(L + 'Leg', w);
          if ((wu || wl) && look.jambes !== 1) {
            if (wu) [x, y, z] = radial(x, y, z, o[L + 'UpLeg'], o[L + 'Leg'], 1 + (look.jambes - 1) * wu);
            if (wl) [x, y, z] = radial(x, y, z, o[L + 'Leg'], o[L + 'Foot'], 1 + (look.jambes - 1) * 0.8 * wl);
          }
        }
        // carrure : poitrine et épaules plus larges, les bras suivent
        if (look.carrure !== 1) {
          const wc = S('Spine2', w) + S('LeftShoulder', w) + S('RightShoulder', w) + S('Neck', w) * 0.3;
          let wArm = 0;
          for (const n in w) if (/Arm|Hand/.test(n)) wArm += w[n];
          x = x * (1 + (look.carrure - 1) * wc) + Math.sign(x) * (look.carrure - 1) * 0.19 * wArm;
          z = z + (z - o.Spine2.z) * (look.carrure - 1) * 0.5 * S('Spine2', w);
        }
        out[i * 3] = x; out[i * 3 + 1] = y; out[i * 3 + 2] = z;
      }
      m._g.morph = out;
      m.setVerticesData('position', out, true);
      m.refreshBoundingInfo();
    });
    normales(p);
  }
  // Normales lissées : les sommets dédoublés aux coutures UV (et entre peau et short) sont soudés
  // par position, sinon le corps paraît facetté.
  function normales(p) {
    const cle = (a, i) => Math.round(a[i] * 2000) + ',' + Math.round(a[i + 1] * 2000) + ',' + Math.round(a[i + 2] * 2000);
    const acc = new Map();
    p.parts.forEach(m => {
      const P = m._g.morph, I = m._g.idx;
      for (let t = 0; t < I.length; t += 3) {
        const a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3;
        const ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2];
        const vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2];
        const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;   // pondéré par l'aire
        for (const s of [a, b, c]) {
          const k = cle(P, s); const n = acc.get(k) || [0, 0, 0];
          n[0] += nx; n[1] += ny; n[2] += nz; acc.set(k, n);
        }
      }
    });
    p.parts.forEach(m => {
      const P = m._g.morph, N = new Float32Array(P.length);
      const sens = m._g.sens || (m._g.sens = sensNormales(m));
      for (let i = 0; i < P.length; i += 3) {
        const n = acc.get(cle(P, i)), l = Math.hypot(n[0], n[1], n[2]) || 1;
        N[i] = n[0] / l * sens; N[i + 1] = n[1] / l * sens; N[i + 2] = n[2] / l * sens;
      }
      m.setVerticesData('normal', N, true);
    });
  }
  // l'ordre des triangles peut être inversé par rapport aux normales d'origine : on le détecte
  function sensNormales(m) {
    const N0 = m.getVerticesData('normal'), P = m._g.pos, I = m._g.idx;
    let s = 0;
    for (let t = 0; t < Math.min(I.length, 3000); t += 3) {
      const a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3;
      const ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2];
      const vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2];
      s += (uy * vz - uz * vy) * N0[a] + (uz * vx - ux * vz) * N0[a + 1] + (ux * vy - uy * vx) * N0[a + 2];
    }
    return s >= 0 ? 1 : -1;
  }

  // ---------- application complète ----------
  function appliquer(f, look, scene, quoi) {
    const p = f.peau || preparer(f, scene);
    quoi = quoi || { couleurs: true, morpho: true, dessin: true };
    if (quoi.couleurs) {
      peindreBase(p, look);
      p.parts.forEach(m => { if (m.material && m.material.name === 'gants') m.material.albedoColor = hex(look.gants); });
    }
    if (quoi.morpho) {
      morpher(p, look);
      f.root.scaling.setAll(look.taille);
    }
    const fin = () => composer(p);
    if (quoi.dessin && look.tatouages) {
      const img = new Image();
      img.onload = () => { const c = p.dessin.getContext('2d'); c.clearRect(0, 0, TEX, TEX); c.drawImage(img, 0, 0); fin(); };
      img.src = look.tatouages;
    }
    fin();
    return p;
  }

  // Les captures Mixamo de garde sont jouées penchées en avant (~21° bassin-tête). On redresse
  // la colonne de 5° par vertèbre et on rend 10° au cou pour que le regard reste à l'horizontale.
  // À appeler une fois sur le groupe d'animation source, avant de le cloner.
  function redresser(groupe) {
    const dos = B.Quaternion.RotationAxis(new B.Vector3(1, 0, 0), -5 * Math.PI / 180);
    const cou = B.Quaternion.RotationAxis(new B.Vector3(1, 0, 0), 10 * Math.PI / 180);
    groupe.targetedAnimations.forEach(t => {
      if (t.animation.targetProperty !== 'rotationQuaternion') return;
      const n = t.target.name.replace('mixamorig:', '');
      const q = n === 'Spine' || n === 'Spine1' || n === 'Spine2' ? dos : n === 'Neck' ? cou : null;
      if (q) t.animation.getKeys().forEach(k => { k.value = k.value.multiply(q); });
    });
  }

  window.Apparence = {
    redresser, DEFAUT, TEINTES, SHORTS, TEX, charger, enregistrer, aleatoire, appliquer, composer };
})();
