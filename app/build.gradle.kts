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
        versionCode = 100
        versionName = "0.1.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }

    // lint 的報告本來只被打包成 artifact，等於錯誤藏在一個要下載解壓才看得到的
    // zip 裡。textOutput 指向 stdout 之後，違規內容直接印在 CI log 上，
    // 讀 log 就知道是哪一條規則，不必為了看一行訊息再跑一次建置。
    lint {
        textReport = true
        textOutput = file("stdout")
        htmlReport = true
        xmlReport = true
    }
}

// 征服的平衡模擬（ConquestSimulation）平常不跑；要跑時用 -Dmapconquer.simulate=true，
// 這幾個屬性得轉交給執行測試的那個 JVM，不然它看不到。
tasks.withType<Test>().configureEach {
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
