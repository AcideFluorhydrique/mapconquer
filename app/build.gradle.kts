// SPDX-FileCopyrightText: 2026 AcideFluorhydrique
// SPDX-License-Identifier: GPL-3.0-or-later

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "io.github.acidefluorhydrique.mapconquer"
    compileSdk = 34

    defaultConfig {
        applicationId = "io.github.acidefluorhydrique.mapconquer"
        minSdk = 26
        targetSdk = 34
        // versionName x.y.z 編成 versionCode = x*10000 + y*100 + z。三段各自 0–99。
        // 商店只存整數，所以 0.1.0 是 100，更新說明是 changelogs/100.txt。
        versionCode = 101
        versionName = "0.1.1"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
        // 試玩用：包名不同，可以跟正式版裝在一起，存檔與進度各自獨立。
        // 名稱在 src/debug/AndroidManifest.xml，關卡全開在 game/Progress.kt。
        debug {
            applicationIdSuffix = ".debug"
            versionNameSuffix = "-debug"
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }

    // 文字報告寫在 build/reports/lint-results-debug.txt，CI 會把它印在 log 上，
    // 讀 log 就知道是哪一條規則，不必下載 artifact。（這裡原本寫 textOutput = file("stdout")，
    // 但這一版 AGP 把它當成檔名，報告進了 app/stdout 這個檔案，log 上什麼也沒有。）
    lint {
        textReport = true
        // 字串都用名稱查（core/Strings.byName），lint 看不到，把將近七百條都報成沒用到，
        // 真正的問題淹在裡面。鍵有沒有對上由 StringResourcesTest 檢查。
        disable += "UnusedResources"
        htmlReport = true
        xmlReport = true
    }
}

// 征服的平衡模擬（ConquestSimulation）平常不跑；要跑時用 -Dmapconquer.simulate=true，
// 這幾個屬性得轉交給執行測試的那個 JVM，不然它看不到。
tasks.withType<Test>().configureEach {
    // 測試直接從原始碼目錄讀地圖、劇本與字串。Gradle 自己看不出來，不宣告的話，
    // 只改了劇本再跑一次會直接沿用上一次的結果。
    inputs.dir("src/main/assets").withPathSensitivity(PathSensitivity.RELATIVE)
    inputs.dir("src/main/res").withPathSensitivity(PathSensitivity.RELATIVE)
    for (key in listOf(
        "mapconquer.simulate",
        "mapconquer.simulate.scenarios",
        "mapconquer.simulate.turns",
        "mapconquer.simulate.seeds"
    )) {
        System.getProperty(key)?.let { systemProperty(key, it) }
    }
    // 模擬的進度要印在 log 上，不然跑一個小時都看不出它是卡住了還是只是慢。
    if (System.getProperty("mapconquer.simulate") == "true") {
        testLogging.showStandardStreams = true
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.12.0")
    implementation("androidx.appcompat:appcompat:1.6.1")

    testImplementation("junit:junit:4.13.2")
}
