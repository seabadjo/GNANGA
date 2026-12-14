# Gnanga : catalogue des animations

Mis à jour le 12 décembre 2026. On a trouvé 342 clips gratuits utilisables commercialement : 297 Mixamo et 45 CMU. Ils couvrent tout le combat debout, les réactions, les KO, les entrées, le camp et le public. **Le combat au sol n'a aucune source gratuite** : c'est le seul vrai trou (voir plus bas).

Sélection exacte, clip par clip : `tools/mocap/selection_mixamo.txt` et `tools/mocap/selection_cmu.txt`.

## Sources

| Source | Clips retenus | Licence | Accès |
| --- | --- | --- | --- |
| Mixamo (miroir Hugging Face `tanish434/Mixamo-Animations-Characters`, déjà utilisé pour AECM) | 297 FBX, ~149 Mo bruts | Mixamo : gratuit, usage commercial autorisé dans les jeux | Sans compte |
| CMU Graphics Lab (`github.com/una-dinosauria/cmu-mocap`, déjà utilisé pour AECM) | 45 BVH, ~100 Mo bruts (estimation : 3,7 Mo pour 13_17) | Libre, usage commercial autorisé | Sans compte |

Les fichiers bruts restent dans `tools/mocap/` et ne partent jamais dans l'APK. Seule la banque finale (GLB compressé, squelette commun) va dans `app/src/main/assets/www/3d/animations/`.

## Couverture par besoin du GDD

| Besoin | Mixamo | CMU | État |
| --- | --- | --- | --- |
| Garde, posture de combat | 9 | | Couvert |
| Déplacements (pas avant/arrière, latéraux, tours) | 15 | | Couvert |
| Poings (jab, direct, crochet, uppercut, combos, corps) | 42 | 9 prises de boxe longues | Couvert, large choix |
| Coudes et genoux | 14 | | Couvert |
| Pieds (low, middle, high, side kick, balayages) | 30 | 17 (arts martiaux + kicks) | Couvert |
| Défense (blocs haut/corps, esquives 4 directions) | 22 | 4 blocs | Couvert |
| Touches à la tête (légère, moyenne, forte, uppercut) | 27 | | Couvert |
| Touches au corps (foie, côtes, estomac) | 18 | | Couvert |
| Touches aux jambes | 2 | | **Faible** : 2 clips seulement pour les low kicks |
| Sonné, KO, chutes, au sol inerte | 20 | 4 chutes | Couvert |
| Se relever | 4 | 12 (dos, ventre, côté) | Couvert |
| Amenées au sol et projections (double leg, projection d'épaule, slam) | 15, dont 4 paires attaquant/victime | | Partiel : 2 amenées vraiment MMA |
| Clinch (corps à corps, genoux en clinch, séparation) | ~3 approchants | | **Manque** |
| Sol : montada, garde, contrôle latéral, ground and pound | 2 approchants (Holding_Down, Crawl_Backwards) | | **Manque** |
| Soumissions : clé de bras, étranglement arrière, triangle, guillotine | 2 approchants (Strangling / Being_Strangled) | | **Manque** |
| Entrée en cage, provocation, salut | 17 | 3 échauffements | Couvert |
| Victoire, défaite, épuisement | 19 | | Couvert |
| Camp d'entraînement (sac, pompes, abdos, corde) | 10 + Jumping_Rope | | Couvert |
| Arbitre et coachs | 6 | | Partiel : pas de geste « Stop » ni de séparation |
| Public (debout, assis, cris, applaudissements) | 12 | | Couvert pour les billboards |
| Entrées de lutte traditionnelle (signe distinctif du GDD) | 0 | | **Manque** |

## Le trou : sol, clinch, soumissions

Aucune banque gratuite à usage commercial ne contient de combat au sol à deux. Recherche faite le 12 décembre 2026. Bandai Namco, HDM05 et HiPHI sont soit non commerciaux, soit sans grappling. Les packs gratuits Rokoko, Anderson Rohr et MoCap Online ne font que du debout et des déplacements.

Pistes, de la moins chère à la plus chère :

1. **Clés faites main dans Blender.** Le sol se joue en boucles courtes et synchronisées par paires (dessus/dessous). Il faut environ 16 paires : montada, garde, contrôle latéral, dos, ground and pound, 4 soumissions, 4 sorties ou renversements, 2 transitions. Clés posées sur le squelette Mixamo, 1 à 2 s par boucle.
2. **Vidéo vers mocap** (NVIDIA GEM-X, licence commerciale autorisée) sur Google Colab, à partir de vidéos que tu filmes toi-même. Ton PC n'a pas de GPU NVIDIA, d'où Colab.
3. **RTK Motion, payant** : captures BJJ à deux en BVH (kimura, contrôle latéral, De La Riva…), environ 99 $ la capture en licence commerciale. Leur version gratuite est réservée à la recherche (CC BY-NC-SA).

Recommandation : la piste 1 pour le prototype, puis la piste 2 si les boucles faites main manquent de vie.

## À vérifier en regardant les clips

- `Big_Body_Blow` : le nom ne dit pas si c'est le coup ou la réaction (classé en réaction pour l'instant).
- `Fist_Fight_A/B` et `Hell_Slammer_A/B` : à vérifier qu'ils forment bien des paires synchronisées.
- `Spin_Flip_Kick` et `Kip_Up` : trop acrobatiques pour le MMA ? Gardés comme coups rares.
