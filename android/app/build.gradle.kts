import java.util.Properties

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.plugin.compose")
    id("com.chaquo.python")
}

val moltVersion = Regex("__version__ = \"([^\"]+)\"").find(file("../../src/molt/__init__.py").readText())!!.groupValues[1]
val numbers = Regex("\\d+").findAll(moltVersion).map { it.value.toInt() }.toList()

android {
    namespace = "com.vinceretutal.molt"
    compileSdk { version = release(37) { minorApiLevel = 1 } }
    defaultConfig {
        applicationId = "com.vinceretutal.molt"
        minSdk = 30               // Wireless debugging, which the app needs to work without a PC, came with Android 11
        targetSdk = 37
        versionCode = numbers[0] * 1_000_000 + numbers[1] * 10_000 + numbers[2] * 100 + if (moltVersion.contains("dev")) 0 else 50
        versionName = moltVersion
        ndk { abiFilters += (findProperty("molt.abis") as String? ?: "arm64-v8a").split(",") }
    }
    // The release key stays on the PC of the owner: a file outside the repository, named in ~/.gradle/gradle.properties.
    val key = findProperty("molt.keystore") as String?
    if (key != null) signingConfigs.create("release") { storeFile = file(key); storePassword = findProperty("molt.keystore.password") as String; keyAlias = "molt"; keyPassword = storePassword }
    buildTypes {
        release { isMinifyEnabled = true; isShrinkResources = true; proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard.pro"); signingConfig = signingConfigs.findByName("release") }
    }
    buildFeatures { compose = true; buildConfig = true }
    compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
    packaging { resources.excludes += setOf("META-INF/versions/9/OSGI-INF/MANIFEST.MF", "META-INF/LICENSE*", "META-INF/NOTICE*") }
}

// The engine is the same Python code as on the PC. The window, the self-test and the pictures of other devices stay out.
val engine = tasks.register<Sync>("engine") {
    from("../../src") { include("molt/**"); exclude("molt/gui/**", "**/__pycache__/**", "molt/data/assistant/**", "molt/data/brand/app/**") }
    from("src/main/python")
    into(layout.buildDirectory.dir("engine"))
}
chaquopy {
    defaultConfig { version = "3.13"; buildPython((findProperty("molt.python") as String?) ?: "python3.13"); extractPackages("molt") }
    sourceSets { getByName("main") { setSrcDirs(listOf(engine.map { it.destinationDir })) } }
}
tasks.withType<Test>().configureEach { testLogging { quiet { events("failed"); exceptionFormat = org.gradle.api.tasks.testing.logging.TestExceptionFormat.FULL } } }
tasks.matching { it.name.startsWith("merge") && it.name.endsWith("PythonSources") }.configureEach { dependsOn(engine) }

dependencies {
    implementation(platform("androidx.compose:compose-bom:2026.12.00"))
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.animation:animation")
    implementation("androidx.activity:activity-compose:1.13.1")
    implementation("androidx.core:core-ktx:1.20.0")
    implementation("com.github.MuntashirAkon:libadb-android:3.1.1")
    implementation("org.lsposed.hiddenapibypass:hiddenapibypass:6.2")
    testImplementation("junit:junit:4.13.2")
}
