plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

// Firma de las versiones publicadas: se usa si existen las variables de entorno
// (en GitHub Actions vienen de los secretos del repositorio). Si no, se firma con
// la clave de depuración, válida para probar pero no para actualizar sobre otra instalación.
val keystorePath: String? = System.getenv("OSLEEPY_KEYSTORE")

android {
    namespace = "io.github.pepewowpython.osleepy"
    compileSdk = 35

    defaultConfig {
        applicationId = "io.github.pepewowpython.osleepy"
        minSdk = 26
        targetSdk = 35
        versionCode = 5
        versionName = "0.1.0b5"
    }

    signingConfigs {
        create("release") {
            if (keystorePath != null) {
                storeFile = file(keystorePath)
                storeType = "pkcs12"
                storePassword = System.getenv("OSLEEPY_KEYSTORE_PASSWORD")
                keyAlias = System.getenv("OSLEEPY_KEY_ALIAS")
                keyPassword = System.getenv("OSLEEPY_KEY_PASSWORD")
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            signingConfig = if (keystorePath != null) {
                signingConfigs.getByName("release")
            } else {
                signingConfigs.getByName("debug")
            }
        }
    }

    buildFeatures {
        buildConfig = true
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }

    lint {
        abortOnError = false
        checkReleaseBuilds = false
    }
}

dependencies {
    testImplementation("junit:junit:4.13.2")
}
