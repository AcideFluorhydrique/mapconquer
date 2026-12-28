#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 AcideFluorhydrique
# SPDX-License-Identifier: GPL-3.0-or-later
#
# 在一台已經開機的裝置或模擬器上實際玩一下 debug 版：
#
#     ./gradlew testDebugUnitTest --tests '*StoryTest' assembleDebug && tools/devicesmoke.sh [截圖資料夾]
#
# 注意：它會清掉裝置上這個 app 的資料（包括存檔）。
#
# JVM 測試碰不到畫面層（GameView 與所有 renderer）。這支腳本走一遍玩家的路：開第一場
# 戰役、切到背景、程序被系統殺掉、回來按「繼續」，再看一則劇情、回答一題選擇題、
# 確認戰役與征服的存檔互不干擾，最後用固定種子亂點一輪。
# 任何一步閃退、存檔沒寫出來、讀檔後存檔不見了，都算失敗。
set -euo pipefail

# debug 版的包名多了 .debug，類別的套件沒有變。
app=io.github.acidefluorhydrique.mapconquer.debug
activity=io.github.acidefluorhydrique.mapconquer.MainActivity
apk=app/build/outputs/apk/debug/app-debug.apk
choice=app/build/device/choice.save
shots=${1:-build/device}
mkdir -p "$shots"

fail() { echo "devicesmoke: $*" >&2; exit 1; }

finish() {
    status=$?
    adb logcat -d > "$shots/logcat.txt" || true
    if [ "$status" -ne 0 ]; then
        adb exec-out screencap -p > "$shots/failure.png" || true
        adb logcat -b crash -d || true
    fi
    adb shell wm size reset || true
    adb shell wm density reset || true
}
trap finish EXIT

shot() { adb exec-out screencap -p > "$shots/$1.png"; }
tap() { adb shell input tap "$1" "$2"; sleep 2; }
# 舊版模擬器上 adb 偶爾會回傳空的或不完整的內容，所以連讀兩次一樣才算數。
# 存檔真的不對的話，讀幾次都一樣不對，不會因此漏掉。
save() {
    local last="" now
    for _ in 1 2 3 4 5; do
        now=$(adb shell run-as "$app" cat files/campaign.save 2>/dev/null || true)
        if [ -n "$now" ] && [ "$now" = "$last" ]; then break; fi
        last=$now
        sleep 0.3
    done
    printf '%s\n' "$now"
}
# 存檔裡有沒有這一行。先整份讀完再找：直接接管線的話，grep -q 一找到就關掉管線，
# 還在寫的那一頭會失敗，pipefail 就把「找到了」當成失敗。
saved() { grep -q "$1" <<< "$(save)"; }

# 只算這個 app 的閃退；剛開機的模擬器上，別的系統程序也會自己倒。
crashed() { grep -q "Process: $app" <<< "$(adb logcat -b crash -d)"; }

alive() {
    adb shell pidof "$app" > /dev/null || fail "$1：程序不在了"
    ! crashed || fail "$1：閃退"
}

launch() {
    adb shell am start -W -n "$app/$activity" > /dev/null
    # 等到視窗拿到焦點、而且真的畫出東西。剛開機的模擬器可能要二十秒，這之前點什麼都會
    # 落空。空白畫面壓縮之後只有十幾 KB，主選單超過 300 KB。
    for _ in $(seq 1 60); do
        if grep -q "mCurrentFocus.*$app/" <<< "$(adb shell dumpsys window)" &&
            [ "$(adb exec-out screencap -p | wc -c)" -gt 100000 ]; then
            sleep 2
            return
        fi
        sleep 1
    done
    fail "等了一分鐘，畫面還沒出來"
}

# 畫面大小固定，下面的座標才有意義：介面依畫面高度縮放（core/Ui.kt），
# 橫向 1920x1080 時一個基準單位是 2.7 像素。版面改了就要跟著改這裡的座標。
adb shell wm size 1080x1920
adb shell wm density 400
adb install -r "$apk"
adb shell pm clear "$app" > /dev/null
# 剛開機時 logcat 偶爾清不掉，多試幾次。
for _ in 1 2 3 4 5; do if adb logcat -b all -c; then break; fi; sleep 2; done

launch
alive 主選單
shot 1-menu

tap 960 472    # 主選單第一顆：戰役（還沒有存檔）
shot 2-campaign
tap 960 273    # 第一場戰役
shot 3-setup
tap 960 1018   # 開始
sleep 3
alive 開局
shot 4-game

# 切到背景要存檔，然後模擬系統把背景程序收掉。
adb shell input keyevent KEYCODE_HOME
sleep 3
saved '^turn 1' || fail "切到背景之後沒有存檔"
before=$(save)
adb shell am kill "$app"
sleep 2
! adb shell pidof "$app" > /dev/null || adb shell am force-stop "$app"

launch
shot 5-menu-with-save
tap 960 356    # 繼續
sleep 3
alive 讀檔
shot 6-restored
adb shell input keyevent KEYCODE_HOME
sleep 3
printf '%s\n' "$before" > "$shots/before.save"
save > "$shots/after.save"
diff "$shots/before.save" "$shots/after.save" || fail "讀檔再存檔，內容不一樣了"

# 結束回合，等 AI 走完。輪回玩家時會自動存檔，存檔裡的回合數就是證據。
launch
tap 1798 54
for _ in $(seq 1 60); do
    if saved '^turn 2'; then break; fi
    sleep 2
done
saved '^turn 2' || fail "結束回合之後 AI 沒有走完"
alive 第二回合
shot 7-turn-2

# 劇情對話框：把存檔改成高難度的第 7 回合再讀進來，蘇聯就該從背後打進波蘭。
# 用改存檔的而不是真的打到第 7 回合，是因為 AI 每次打成什麼樣子不一定。
adb shell input keyevent KEYCODE_HOME
sleep 3
adb shell am force-stop "$app"
adb shell run-as "$app" sed -i -e "'s/^turn .*/turn 7/'" -e "'s/^difficulty .*/difficulty COMMANDER/'" files/campaign.save
saved '^turn 7' || fail "存檔沒有改成功"
launch
tap 960 356    # 繼續
sleep 3
alive 劇情
shot 8-story
for _ in 1 2 3 4; do tap 960 540; done   # 一則一則看完
shot 9-after-story
adb shell input keyevent KEYCODE_HOME
sleep 3
saved '^story .*poland_soviet' || fail "第 7 回合蘇聯沒有參戰"
! saved '^unread' || fail "點過的劇情還留在待看清單"
launch

# 選擇題：載入停在核彈抉擇的存檔（StoryTest 產生的），點旁邊不能跳過，按鈕要有作用。
adb shell input keyevent KEYCODE_HOME
sleep 3
adb shell am force-stop "$app"
adb push "$choice" /data/local/tmp/choice.save > /dev/null
adb shell "run-as $app sh -c 'cat > files/campaign.save' < /data/local/tmp/choice.save"
launch
tap 960 356    # 繼續
sleep 3
alive 選擇題
shot 10-choice
tap 960 150    # 對話框外面
adb shell input keyevent KEYCODE_BACK
sleep 1
adb shell input keyevent KEYCODE_HOME
sleep 3
saved '^unread dow_bomb' || fail "選擇題沒選就被跳過了"
launch
tap 960 356
sleep 3
tap 1250 750   # 投下
shot 11-chosen
adb shell input keyevent KEYCODE_HOME
sleep 3
saved '^chosen dow_bomb' || fail "按了選擇題的按鈕，沒有反應"
launch
tap 960 356
sleep 2
tap 960 540

# 戰役與征服各有自己的存檔：征服開一局，戰役那份要原封不動，主選單要有兩顆「繼續」。
adb shell input keyevent KEYCODE_HOME
sleep 3
before=$(save)
adb shell am force-stop "$app"
launch
tap 960 588    # 征服（第一列是「繼續戰役」）
tap 960 273    # 第一個年份
tap 960 1018   # 開始
sleep 4
alive 征服開局
adb shell input keyevent KEYCODE_HOME
sleep 4
adb shell run-as "$app" cat files/conquest.save | grep -c "^scenario conquest_" > /dev/null || fail "征服沒有自己的存檔"
[ "$before" = "$(save)" ] || fail "開征服動到了戰役的存檔"
adb shell am force-stop "$app"
launch
shot 13-two-saves
tap 1175 356   # 繼續征服
sleep 4
alive 繼續征服
shot 14-conquest
adb shell input keyevent KEYCODE_HOME
sleep 3
adb shell am force-stop "$app"
launch
tap 745 356    # 繼續戰役
sleep 3
alive 繼續戰役
shot 15-campaign

# 亂點一輪。種子固定，出事時重跑得出同一串操作。不用 monkey：它會拉下通知列、點到別的
# app，倒的常常是系統而不是遊戲。這裡只點畫面裡面，避開會觸發系統手勢的邊緣。
awk -v seed=20261223 -v n=250 'BEGIN {
    srand(seed)
    for (i = 0; i < n; i++) {
        x = 60 + int(rand() * 1800); y = 30 + int(rand() * 1000)
        if (rand() < 0.15) printf "input swipe %d %d %d %d 150\n", x, 200 + y / 2, 60 + int(rand() * 1800), 200 + int(rand() * 700)
        else printf "input tap %d %d\n", x, y
    }
}' > "$shots/taps.txt"
adb shell < "$shots/taps.txt"
sleep 2
shot 12-random
alive 亂點
! grep -q "ANR in $app" <<< "$(adb logcat -d)" || fail "亂點時沒有回應"

echo "devicesmoke: 開局、存檔、讀檔、結束回合、劇情、選擇題、兩份存檔與 250 次亂點都沒有問題。"
