import java.util.Properties

plugins {
    alias(libs.plugins.android.application)
}

// Clé de signature Play Store : lue depuis keystore.properties (racine du projet,
// JAMAIS commité). Absent = build release non signé.
val keystoreProps = Properties().apply {
    val f = rootProject.file("keystore.properties")
    if (f.exists()) f.inputStream().use { load(it) }
}

android {
    namespace = "com.kwenistudio.gnanga"
    compileSdk {
        version = release(37)
    }

    defaultConfig {
        // ⚠ Identifiant définitif sur le Play Store : ne plus le changer après la première publication.
        applicationId = "com.kwenistudio.gnanga"
        minSdk = 24
        targetSdk = 37
        versionCode = 1
        versionName = "0.1.0"
    }

    signingConfigs {
        if (keystoreProps.getProperty("storeFile") != null) {
            create("release") {
                storeFile = rootProject.file(keystoreProps.getProperty("storeFile"))
                storePassword = keystoreProps.getProperty("storePassword")
                keyAlias = keystoreProps.getProperty("keyAlias")
                keyPassword = keystoreProps.getProperty("keyPassword")
            }
        }
    }

    buildTypes {
        release {
            signingConfigs.findByName("release")?.let { signingConfig = it }
            optimization {
                enable = false
            }
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }
    // Les modèles .glb et textures .ktx2 sont déjà compressés : ne pas les recompresser dans l'APK.
    androidResources {
        noCompress += listOf("glb", "ktx2", "m4a", "ogg")
    }
}

dependencies {
    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.appcompat)
    implementation(libs.androidx.activity.ktx)
    implementation(libs.androidx.webkit)
}
