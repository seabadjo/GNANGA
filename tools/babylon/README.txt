Paquet Babylon.js d'AECM (vendor/babylon-aecm.js) — Babylon 9.29.0, seulement les modules utilisés.
Reconstruire :
  npm i @babylonjs/core@9.29.0 @babylonjs/loaders@9.29.0 esbuild@0.24
  node build.mjs
puis copier babylon-aecm.js dans app/src/main/assets/www/vendor/.
Ajouter un module : l'importer dans entry.js (et l'ajouter à l'objet BABYLON_AECM s'il doit être utilisé par match3d.js).
Attention : certains modules ont besoin d'un import « à effet » (ex. Culling/ray pour les reflets de projecteurs) ;
sans lui Babylon lève une erreur à chaque image et l'écran 3D reste noir.
