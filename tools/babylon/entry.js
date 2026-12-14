// Paquet Babylon.js d'AECM (9.29.0) : uniquement ce que le jeu utilise.
// Construit avec : node build.mjs  → babylon-aecm.js (window.BABYLON_AECM)
import { Engine } from '@babylonjs/core/Engines/engine';
import { Scene } from '@babylonjs/core/scene';
import { FreeCamera } from '@babylonjs/core/Cameras/freeCamera';
import { HemisphericLight } from '@babylonjs/core/Lights/hemisphericLight';
import { DirectionalLight } from '@babylonjs/core/Lights/directionalLight';
import { PointLight } from '@babylonjs/core/Lights/pointLight';
import { SpotLight } from '@babylonjs/core/Lights/spotLight';
import { Vector3, Quaternion, Matrix, Vector2 } from '@babylonjs/core/Maths/math.vector';
import { Color3, Color4 } from '@babylonjs/core/Maths/math.color';
import { TransformNode } from '@babylonjs/core/Meshes/transformNode';
import { Mesh } from '@babylonjs/core/Meshes/mesh';
import { CreateGround } from '@babylonjs/core/Meshes/Builders/groundBuilder';
import { CreateSphere } from '@babylonjs/core/Meshes/Builders/sphereBuilder';
import { CreateDisc } from '@babylonjs/core/Meshes/Builders/discBuilder';
import { CreateBox } from '@babylonjs/core/Meshes/Builders/boxBuilder';
import { CreatePlane } from '@babylonjs/core/Meshes/Builders/planeBuilder';
import { StandardMaterial } from '@babylonjs/core/Materials/standardMaterial';
import { PBRMaterial } from '@babylonjs/core/Materials/PBR/pbrMaterial';
import { Texture } from '@babylonjs/core/Materials/Textures/texture';
import { DynamicTexture } from '@babylonjs/core/Materials/Textures/dynamicTexture';
import { AnimationGroup } from '@babylonjs/core/Animations/animationGroup';
import { MeshoptCompression } from '@babylonjs/core/Meshes/Compression/meshoptCompression';
import { LoadAssetContainerAsync } from '@babylonjs/core/Loading/sceneLoader';
import '@babylonjs/loaders/glTF/2.0';
// --- nouveautés : effets visuels ---
import { DefaultRenderingPipeline } from '@babylonjs/core/PostProcesses/RenderPipeline/Pipelines/defaultRenderingPipeline';
import { GlowLayer } from '@babylonjs/core/Layers/glowLayer';
import { ParticleSystem } from '@babylonjs/core/Particles/particleSystem';
import '@babylonjs/core/Particles/particleSystemComponent';
import { LensFlareSystem } from '@babylonjs/core/LensFlares/lensFlareSystem';
import { LensFlare } from '@babylonjs/core/LensFlares/lensFlare';
import '@babylonjs/core/LensFlares/lensFlareSystemSceneComponent';
import '@babylonjs/core/Culling/ray';                 // occultation des reflets (picking)

const BABYLON_AECM = {
    Engine, Scene, FreeCamera, HemisphericLight, DirectionalLight, PointLight, SpotLight,
    Vector3, Vector2, Quaternion, Matrix, Color3, Color4, TransformNode, Mesh,
    CreateGround, CreateSphere, CreateDisc, CreateBox, CreatePlane,
    StandardMaterial, PBRMaterial, Texture, DynamicTexture, AnimationGroup,
    MeshoptCompression, LoadAssetContainerAsync,
    DefaultRenderingPipeline, GlowLayer, ParticleSystem, LensFlareSystem, LensFlare
};
(typeof window !== 'undefined' ? window : globalThis).BABYLON_AECM = BABYLON_AECM;
