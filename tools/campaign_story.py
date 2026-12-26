# SPDX-FileCopyrightText: 2026 AcideFluorhydrique
# SPDX-License-Identifier: GPL-3.0-or-later
"""
劇情戰役：多出來的關卡，以及每一關的劇情事件。

scenarios.py 裡的關卡是逐欄寫的；這裡的關卡多，用比較緊湊的寫法：

- 每座城預設屬於戰區地圖（theatres_story.py）上寫的主人，`owners` 只寫這一關不一樣的。
- 編制表是字串：`"INF 2 8 2, ARM 3 4"` = 八支二級、兩編制的步兵，加四支三級裝甲。
- 沒在任何陣營裡的國家是旁觀國。`reserve` 是開局不在圖上、由劇情事件帶進場的國家。

事件是一個五欄的 tuple：(代號, 最低難度, 說話的國家, 條件, 效果)。
條件用 `&` 連、效果用 `;` 連，格式就是劇本檔 [events] 的格式（見 ScenarioLoader.parseEvent），
差別只有兩個：省份寫城市的鍵（不帶 prov_），兵種可以用下面的縮寫；
SPAWN 的地點寫城市的鍵，或是 `@經度/緯度`。產生器會換成編號。

說話的人寫成「國家/人物」（人物在 story_text.PEOPLE），只寫國家就是旁白。效果裡有 `CHOICE` 的
是選擇題：玩家選「是」才執行其他效果，兩顆鈕的字是 `story_<代號>_yes` 與 `_no`；後續事件用
條件 `CHOSE:<代號>` 接下去。

文字在 story_text.py：關卡是 `scn_<id>`，事件是 `story_<代號>`。

史實與架空：波蘭被兩面夾擊、色當、火炬行動、天王星、仁川、志願軍過江都真的發生過。
軸心路線在亞歷山大港之後、冷戰的最後幾關與整個灰燼戰爭是架空的。
"""

KINDS = {
    "INF": "INFANTRY", "MTN": "MOUNTAIN_INFANTRY", "MAR": "MARINE", "REC": "RECON",
    "ARM": "ARMOUR", "AT": "ANTI_TANK", "ART": "ARTILLERY", "ROC": "ROCKET", "AA": "ANTI_AIR",
    "SUP": "SUPPLY_TRUCK", "HQ": "HEADQUARTERS", "TRN": "TRANSPORT_SHIP", "DD": "DESTROYER",
    "CA": "CRUISER", "BB": "BATTLESHIP", "SS": "SUBMARINE", "CV": "CARRIER",
}

COLD = {"RUS": "nation_sun", "DEU": "nation_frg", "CHN": "nation_prc", "TWN": "nation_roc"}
WW2 = {"RUS": "nation_sun", "ROC": "nation_chn"}

EASY, OFFICER, HARD, MARSHAL = "RECRUIT", "OFFICER", "COMMANDER", "MARSHAL"


# ----------------------------------------------------------------------
# 原有關卡的劇情。鍵是 scenarios.py 裡的關卡代號。
# ----------------------------------------------------------------------
_SOVIET_PINCER = ("poland_soviet", HARD, "RUS", "FROM:7",
                  "JOIN:RUS:AXIS:AGGRESSIVE;SPAWN:RUS:ARM:2:1:3:slutsk;SPAWN:RUS:INF:2:2:4:shepetivka;"
                  "SPAWN:RUS:INF:2:2:2:minsk;SPAWN:RUS:SUP:1:1:1:slutsk;FUNDS:RUS:600;MORALE:POL:-1:4")
_SEDAN = ("france_sedan", EASY, "FRA/reynaud", "HELD:DEU:sedan", "MORALE:FRA:-2:4")
_TORCH = "JOIN:USA:ALLIES:AGGRESSIVE;SPAWN:USA:ARM:2:1:3:@8.6/35.6;SPAWN:USA:INF:2:2:3:@8.6/36.6;SPAWN:USA:SUP:1:1:1:@8.6/36.0;FUNDS:USA:600"

EXISTING = {
    "campaign_ww2_01_poland_axis": {"events": [
        ("poland_bzura", HARD, "POL", "FROM:4", "SPAWN:POL:INF:2:2:2:lodz;MORALE:POL:1:2"),
        _SOVIET_PINCER,
        ("poland_warsaw", EASY, "POL", "HELD:DEU:warsaw", "MORALE:POL:-1:5"),
    ]},
    "campaign_ww2_01_poland": {"events": [
        ("poland_promise", EASY, "POL", "FROM:3", "FUNDS:POL:250;MORALE:POL:1:2"),
        _SOVIET_PINCER,
    ]},
    "campaign_ww2_02_france": {"events": [
        ("france_guderian", EASY, "DEU/guderian", "FROM:2", "MORALE:DEU:1:2"),
        _SEDAN,
        ("france_weygand", HARD, "FRA", "FROM:7", "SPAWN:FRA:INF:2:2:3:paris;SPAWN:FRA:ARM:3:1:2:reims"),
        ("france_dynamo", EASY, "GBR", "HELD:DEU:dunkirk", "MORALE:GBR:-1:3;MORALE:FRA:-1:3"),
        ("france_italy", EASY, "ITA", "FROM:12", "JOIN:ITA:AXIS:BALANCED;SPAWN:ITA:MTN:1:1:3:turin;FUNDS:ITA:300"),
    ]},
    "campaign_ww2_02_france_allies": {"events": [
        _SEDAN,
        ("france_italy", HARD, "ITA", "FROM:12", "JOIN:ITA:AXIS:BALANCED;SPAWN:ITA:MTN:1:1:3:turin;FUNDS:ITA:300"),
        ("france_reynaud", EASY, "FRA", "FROM:14", "SPAWN:FRA:INF:1:1:3:paris;MORALE:FRA:1:3"),
    ]},
    "campaign_ww2_03_desert_axis": {"reserve": ["USA"], "events": [
        ("desert_rommel", EASY, "DEU/rommel", "FROM:2", "MORALE:DEU:1:2"),
        ("desert_alamein", EASY, "GBR", "HELD:DEU:el_alamein", "MORALE:GBR:-1:4"),
        ("desert_fuel", EASY, "ITA", "FROM:9", "FUNDS:DEU:-300;FUNDS:ITA:-200"),
        ("desert_torch", HARD, "USA", "FROM:15", _TORCH),
        ("desert_won", EASY, "DEU", "WON", ""),
    ]},
    "campaign_ww2_03_desert": {"reserve": ["USA"], "events": [
        ("desert_montgomery", EASY, "GBR/montgomery", "FROM:4", "FUNDS:GBR:300;MORALE:GBR:1:3"),
        ("desert_torch", EASY, "USA", "FROM:12", _TORCH),
    ]},
    "campaign_ww2_05_east_front": {"events": [
        ("east_citadel", OFFICER, "DEU", "FROM:3", "SPAWN:DEU:ARM:3:1:2:orel;SPAWN:DEU:ARM:3:1:1:kharkiv"),
        ("east_romania", EASY, "ROU", "HELD:RUS:dnipro", "JOIN:ROU:ALLIES:BALANCED;MORALE:DEU:-1:4"),
    ]},
    "campaign_ww2_04_south_seas": {"events": [
        ("seas_pow", EASY, "GBR/churchill", "FEWER:GBR:BATTLESHIP:1", "MORALE:GBR:-2:4"),
        ("seas_bicycle", EASY, "JPN", "FROM:5", "SPAWN:JPN:INF:2:1:2:@100.6/7.4"),
        ("seas_oil", EASY, "JPN", "HELD:JPN:medan", "FUNDS:JPN:500"),
        ("seas_won", EASY, "JPN/yamashita", "WON", ""),
        ("seas_guns", HARD, "GBR", "FROM:8", "SPAWN:GBR:ART:3:1:2:singapore;SPAWN:GBR:INF:2:1:2:singapore"),
    ]},
    "campaign_ww2_04_south_seas_allies": {"events": [
        ("seas_pow", EASY, "GBR/churchill", "FEWER:GBR:BATTLESHIP:1", "MORALE:GBR:-1:4"),
        ("seas_guns", EASY, "GBR", "FROM:8", "SPAWN:GBR:ART:2:1:2:singapore"),
        ("seas_bicycle", HARD, "JPN", "FROM:5", "SPAWN:JPN:INF:2:1:2:@100.6/7.4"),
    ]},
    "campaign_ww2_06_philippines": {"events": [
        ("phil_returned", EASY, "USA/macarthur", "HELD:USA:tacloban", "MORALE:USA:1:4;FUNDS:USA:300"),
        ("phil_yamato", HARD, "JPN", "FROM:9", "SPAWN:JPN:BB:4:1:1:cebu;SPAWN:JPN:CA:3:1:2:cebu"),
    ]},
    "campaign_cw_01_suez": {"events": [
        ("suez_blocked", EASY, "EGY", "FROM:3", "HURT:FRA:TRN:30;MORALE:EGY:1:3"),
        ("suez_superpowers", EASY, "FRA", "FROM:16", "FUNDS:FRA:-600;MORALE:FRA:-1:4;MORALE:ISR:-1:4"),
    ]},
    "campaign_cw_01_suez_west": {"events": [
        ("suez_blocked", EASY, "EGY", "FROM:3", "HURT:FRA:TRN:30;MORALE:EGY:1:3"),
        ("suez_superpowers", HARD, "FRA", "FROM:16", "FUNDS:FRA:-400;MORALE:FRA:-1:4"),
    ]},
    "campaign_cw_02_indochina": {"events": [
        ("indo_cuchi", EASY, "VNM", "FROM:2", "MORALE:USA:-1:2"),
        ("indo_trail", EASY, "VNM", "FROM:4", "FUNDS:VNM:300;SPAWN:VNM:SUP:1:1:1:vinh"),
        ("indo_tet", EASY, "VNM", "FROM:10", "SPAWN:VNM:INF:2:1:3:@106.3/11.3;SPAWN:VNM:INF:2:1:1:@107.5/16.2;MORALE:USA:-1:4;MORALE:RVN:-1:4"),
    ]},
    "campaign_cw_02_indochina_west": {"events": [
        ("indo_cuchi", EASY, "VNM", "FROM:2", "MORALE:USA:-1:2"),
        ("indo_tet", EASY, "VNM", "FROM:10", "SPAWN:VNM:INF:2:1:3:@106.3/11.3;SPAWN:VNM:INF:2:1:1:@107.5/16.2;MORALE:USA:-1:3;MORALE:RVN:-1:3"),
        ("indo_trail", HARD, "VNM", "FROM:4", "FUNDS:VNM:500;SPAWN:VNM:INF:2:1:2:vinh"),
    ]},
    "campaign_cw_03_central_front": {"events": [
        ("fulda_alarm", EASY, "RUS", "FROM:5", "MORALE:RUS:-1:2"),
        ("fulda_solidarity", EASY, "POL", "HELD:DEU:berlin", "JOIN:POL:-;MORALE:RUS:-1:4"),
        ("fulda_second", HARD, "RUS", "FROM:12", "SPAWN:RUS:ARM:3:2:3:poznan"),
    ]},
    "campaign_cw_03_central_front_pact": {"events": [
        ("fulda_alarm", EASY, "RUS", "FROM:5", "MORALE:RUS:-1:2"),
        ("fulda_reforger", HARD, "DEU", "FROM:10", "SPAWN:DEU:ARM:3:1:3:frankfurt;SPAWN:DEU:AA:3:1:1:cologne"),
    ]},
}


# ----------------------------------------------------------------------
# 新關卡。
# ----------------------------------------------------------------------
def attack(limit, *cities):
    """攻佔這些城。三星要在回合上限的五成五之內，二星七成五。"""
    return dict(turn_limit=limit, stars=(limit * 55 // 100, limit * 75 // 100), capture=cities)


def hold(turn, *cities):
    """守到第 [turn] 回合。勝利只會發生在那一回合，所以三星門檻就是它。"""
    return dict(turn_limit=turn + 5, stars=(turn, turn + 3), hold=(cities, turn))


NEW = []


def mission(id, chapter, route, order, map, year, player, goal, blocs, roster, **extra):
    NEW.append(dict(goal, id="campaign_" + id, chapter=chapter, route=route, order=order, map=map,
                    year=year, player=player, blocs=blocs, roster=roster, **extra))


# ---- 二戰 · 歐洲 · 軸心 ----
mission("ww2_norway", "ww2_europe", "AXIS", 102, "norway_1940", 1940, "DEU",
        attack(42, "oslo", "trondheim", "narvik"),
        {"AXIS": ["DEU"], "ALLIES": ["NOR", "DNK"]},
        {"DEU": "HQ 2 1, MAR 3 7 2, INF 2 6 2, MTN 3 4 2, ARM 2 3, ART 2 2, SUP 1 2, TRN 2 6, DD 3 5, CA 3 3, BB 3 1",
         "NOR": "HQ 1 1, INF 1 9, MTN 2 4, ART 2 3, DD 1 2, CA 1 1", "DNK": "INF 1 3"},
        reserve=["GBR"], funds={"DEU": 2000, "NOR": 600, "DNK": 200}, tech={"DEU": "332222", "NOR": "111000", "GBR": "222322"},
        ai={"NOR": "TURTLE", "DNK": "TURTLE"},
        fleet={"DEU": {"TRANSPORT_SHIP": [(10.6, 58.4), (8.0, 63.9), (15.0, 67.9)], "DESTROYER": [(14.6, 68.1), (7.4, 63.8), (10.2, 58.2)],
                       "*": [(10.9, 58.2), (7.2, 64.2)]}},
        events=[
            ("nor_oscarsborg", EASY, "NOR", "FROM:2", "HURT:DEU:CA:50"),
            ("nor_denmark", EASY, "DNK", "HELD:DEU:copenhagen", "JOIN:DNK:-"),
            ("nor_king", EASY, "NOR", "HELD:DEU:oslo", "MORALE:NOR:1:4;SPAWN:NOR:INF:1:1:3:lillehammer"),
            ("nor_narvik", EASY, "GBR", "FROM:5",
             "JOIN:GBR:ALLIES:AGGRESSIVE;SPAWN:GBR:BB:3:1:1:@14.0/68.0;SPAWN:GBR:DD:3:1:2:@14.0/68.0;SPAWN:GBR:INF:2:1:3:@16.4/68.7;SPAWN:GBR:SUP:1:1:1:@16.4/68.7;FUNDS:GBR:300"),
            ("nor_aandalsnes", HARD, "GBR", "FROM:8", "SPAWN:GBR:INF:2:2:3:andalsnes;SPAWN:GBR:ART:2:1:1:andalsnes"),
            ("nor_leave", EASY, "GBR", "FROM:15", "JOIN:GBR:-;MORALE:NOR:-1:4"),
            ("nor_won", EASY, "DEU", "WON", ""),
        ])
mission("ww2_balkans", "ww2_europe", "AXIS", 104, "balkans_1941", 1941, "DEU",
        attack(40, "belgrade", "athens", "chania"),
        {"AXIS": ["DEU", "ITA", "BGR", "HUN"], "ALLIES": ["SRB", "GRC", "GBR"]},
        {"DEU": "HQ 2 1, INF 3 7 2, MTN 3 4, ARM 3 6 2, ART 3 3, REC 2 2, SUP 1 3, MAR 3 6, TRN 2 4, CA 2 2, DD 2 3",
         "ITA": "INF 1 5, MTN 1 2, ART 1 1, DD 1 1", "BGR": "INF 1 2", "HUN": "INF 1 2",
         "SRB": "HQ 1 1, INF 1 10, ART 1 2, AT 1 2, MTN 1 2", "GRC": "INF 1 5, MTN 2 4, ART 2 2, AA 1 1",
         "GBR": "INF 2 4, ARM 2 1, ART 2 1, AA 2 2, CA 2 2, DD 2 3"},
        renames=dict(WW2, SRB="nation_yug"), flags={"SRB": "@yug"},
        funds={"DEU": 2300, "ITA": 500, "BGR": 200, "HUN": 200, "SRB": 500, "GRC": 600, "GBR": 600},
        tech={"DEU": "332202", "GBR": "222222"},
        ai={"ITA": "BALANCED", "BGR": "TURTLE", "HUN": "TURTLE", "SRB": "TURTLE", "GRC": "TURTLE", "GBR": "TURTLE"},
        sector={"GBR": ["chania"]}, fleet={"DEU": (25.6, 39.6)},
        events=[
            ("bal_coup", EASY, "SRB", "FROM:1", "MORALE:SRB:1:2"),
            ("bal_zagreb", EASY, "SRB", "HELD:DEU:zagreb", "MORALE:SRB:-2:5"),
            ("bal_metaxas", HARD, "GRC", "FROM:3", "SPAWN:GRC:MTN:3:2:2:thessaloniki;SPAWN:GRC:ART:2:1:2:thessaloniki"),
            ("bal_acropolis", EASY, "GRC", "HELD:DEU:athens", "MORALE:GRC:1:4;FUNDS:DEU:-200"),
            ("bal_crete", EASY, "GBR", "HELD:DEU:chania", "HURT:DEU:MAR:30"),
            ("bal_won", EASY, "DEU", "WON", ""),
        ])
mission("ww2_barbarossa", "ww2_europe", "AXIS", 106, "barbarossa_1941", 1941, "DEU",
        attack(32, "minsk", "kyiv", "smolensk"),
        {"AXIS": ["DEU", "ROU", "HUN"], "ALLIES": ["RUS"]},
        {"DEU": "HQ 2 1, ARM 3 8 2, INF 3 9 2, ART 2 4, REC 2 3, SUP 1 3",
         "ROU": "INF 1 3, ART 1 1", "HUN": "INF 1 2",
         "RUS": "HQ 1 1, INF 1 10 2, INF 1 5, ARM 1 5, AT 1 4, ART 2 4, AA 1 2"},
        funds={"DEU": 3000, "ROU": 400, "HUN": 300, "RUS": 900}, tech={"DEU": "332202", "RUS": "111001"},
        ai={"RUS": "TURTLE", "ROU": "BALANCED", "HUN": "TURTLE"},
        events=[
            ("barb_dawn", EASY, "RUS", "FROM:1", "HURT:RUS:*:20;MORALE:RUS:-1:3"),
            ("barb_minsk", EASY, "DEU", "HELD:DEU:minsk", "HURT:RUS:INF:25;MORALE:RUS:-1:2"),
            ("barb_t34", HARD, "RUS", "FROM:8", "SPAWN:RUS:ARM:3:1:3:smolensk;SPAWN:RUS:ARM:3:1:2:kyiv"),
            ("barb_mud", EASY, "DEU", "FROM:16", "MORALE:DEU:-1:3;FUNDS:DEU:-200"),
        ])
mission("ww2_leningrad", "ww2_europe", "AXIS", 107, "leningrad_1941", 1941, "DEU",
        attack(30, "leningrad"),
        {"AXIS": ["DEU"], "ALLIES": ["RUS"]},
        {"DEU": "HQ 2 1, ARM 3 5 2, INF 3 8 2, ART 3 5, REC 2 1, SUP 1 2",
         "RUS": "HQ 1 1, INF 1 9 2, INF 2 3, ARM 2 2, AT 2 3, ART 2 3, AA 1 1, CA 2 1, DD 1 1"},
        funds={"DEU": 1700, "RUS": 1100, "FIN": 400}, tech={"DEU": "332202", "RUS": "112001"},
        ai={"RUS": "TURTLE"},
        events=[
            ("len_finland", EASY, "FIN", "FROM:3", "JOIN:FIN:AXIS:BALANCED;SPAWN:FIN:INF:3:1:4:vyborg;SPAWN:FIN:ART:2:1:1:vyborg"),
            ("len_aurora", EASY, "RUS", "HELD:DEU:gatchina", "SPAWN:RUS:ART:3:1:2:leningrad"),
            ("len_ring", EASY, "DEU", "HELD:DEU:shlisselburg", "FUNDS:RUS:-500;MORALE:RUS:-1:4"),
            ("len_road", HARD, "RUS", "FROM:14", "FUNDS:RUS:500;SPAWN:RUS:INF:2:2:3:leningrad;MORALE:RUS:1:4"),
        ])
mission("ww2_stalingrad", "ww2_europe", "AXIS", 108, "stalingrad_1942", 1942, "DEU",
        attack(28, "stalingrad", "kamyshin"),
        {"AXIS": ["DEU", "ROU"], "ALLIES": ["RUS"]},
        {"DEU": "HQ 2 1, ARM 3 6 2, INF 3 8 2, ART 3 4, REC 2 2, SUP 1 3, AA 2 1",
         "ROU": "INF 1 5, ART 1 1, AT 1 1",
         "RUS": "HQ 2 1, INF 2 9 2, INF 1 4, ARM 2 3, AT 2 3, ART 2 3, ROC 2 1, AA 1 1"},
        funds={"DEU": 1900, "ROU": 400, "RUS": 1300}, tech={"DEU": "332202", "RUS": "221002"},
        ai={"RUS": "BALANCED", "ROU": "TURTLE"},
        events=[
            ("stal_house", EASY, "RUS", "HELD:DEU:kalach", "SPAWN:RUS:INF:3:2:2:stalingrad;MORALE:RUS:1:3"),
            ("stal_chuikov", EASY, "RUS/chuikov", "FROM:5", "MORALE:RUS:1:2"),
            ("stal_uranus", EASY, "RUS", "FROM:10", "SPAWN:RUS:ARM:2:2:3:serafimovich;SPAWN:RUS:ARM:2:2:2:@44.9/47.7;SPAWN:RUS:INF:2:2:2:serafimovich;MORALE:ROU:-2:5"),
            ("stal_airlift", HARD, "DEU", "FROM:11", "FUNDS:DEU:-600;MORALE:DEU:-1:3"),
            ("stal_storm", EASY, "DEU", "FROM:14", "SPAWN:DEU:ARM:3:2:3:kotelnikovo"),
            ("stal_won", EASY, "DEU", "WON", ""),
        ])
mission("ww2_moscow", "ww2_europe", "AXIS", 109, "moscow", 1942, "DEU",
        attack(36, "moscow", "tula", "kalinin"),
        {"AXIS": ["DEU"], "ALLIES": ["RUS"]},
        {"DEU": "HQ 3 1, ARM 3 8 2, INF 3 10 2, ART 3 5, ROC 2 2, REC 2 2, AA 2 2, SUP 1 3",
         "RUS": "HQ 2 1, INF 2 13 2, INF 1 5, ARM 2 6, AT 2 6 2, ART 2 4, ROC 2 2, AA 2 2"},
        funds={"DEU": 2200, "RUS": 1700}, tech={"DEU": "333202", "RUS": "221102"}, ai={"RUS": "BALANCED"},
        events=[
            ("mos_workers", EASY, "RUS", "HELD:DEU:mozhaisk", "SPAWN:RUS:INF:1:1:4:moscow"),
            ("mos_kremlin", EASY, "DEU/bock", "HELD:DEU:klin", "MORALE:DEU:1:3"),
            ("mos_zhukov", EASY, "RUS/zhukov", "FROM:4", "FUNDS:RUS:200"),
            ("mos_siberia", EASY, "RUS", "FROM:7", "SPAWN:RUS:INF:3:2:4:vladimir;SPAWN:RUS:ARM:2:2:2:ryazan"),
            ("mos_winter", EASY, "RUS", "FROM:12", "HURT:DEU:*:12;MORALE:DEU:-1:3"),
            ("mos_parade", HARD, "RUS", "FROM:10", "MORALE:RUS:1:5;SPAWN:RUS:ARM:3:1:3:moscow"),
            ("mos_won", EASY, "DEU", "WON", ""),
        ])
mission("ww2_sealion", "ww2_europe", "AXIS", 110, "channel", 1943, "DEU",
        attack(38, "london"),
        {"AXIS": ["DEU"], "ALLIES": ["GBR"]},
        {"DEU": "HQ 2 1, MAR 3 8 2, INF 3 7 2, ARM 3 6 2, ART 2 3, SUP 1 2, TRN 2 9, DD 3 5, CA 3 3, BB 3 2, SS 3 4",
         "GBR": "HQ 2 1, INF 2 5 2, ARM 2 2, AT 2 2, ART 2 2, AA 3 2, DD 3 3, CA 2 2, BB 3 1"},
        owners={k: "DEU" for k in ("dunkirk calais lille amiens paris rouen le_havre caen cherbourg saint_lo "
                                   "rennes brest chartres reims brussels ostend antwerp").split()},
        funds={"DEU": 2600, "GBR": 1300}, tech={"DEU": "332332", "GBR": "222332"}, ai={"GBR": "TURTLE"},
        events=[
            ("sea_eagle", EASY, "DEU", "FROM:2", "HURT:GBR:AA:30;HURT:GBR:DD:20"),
            ("sea_churchill", EASY, "GBR/churchill", "FROM:4", "MORALE:GBR:1:2"),
            ("sea_fleet", HARD, "GBR", "FROM:7", "SPAWN:GBR:BB:3:1:2:norwich;SPAWN:GBR:DD:3:1:2:norwich"),
            ("sea_beach", EASY, "DEU", "HELD:DEU:dover", "MORALE:DEU:1:4;SPAWN:GBR:INF:1:1:4:london"),
            ("sea_won", EASY, "GBR", "WON", ""),
        ])

# ---- 二戰 · 歐洲 · 同盟 ----
mission("ww2_dunkirk", "ww2_europe", "ALLIES", 113, "channel", 1940, "GBR",
        hold(14, "dunkirk"),
        {"AXIS": ["DEU"], "ALLIES": ["GBR", "FRA"]},
        {"GBR": "HQ 1 1, INF 2 6 2, ARM 2 2, AT 2 3, ART 2 2, AA 2 2, TRN 1 4, DD 2 4, CA 2 1",
         "FRA": "INF 2 7 2, AT 1 3, ART 2 2, ARM 1 2",
         "DEU": "HQ 2 1, ARM 3 4 2, INF 2 6 2, ART 2 3, REC 2 2, SUP 1 2"},
        owners=dict({k: "DEU" for k in "brussels antwerp ostend reims".split()}, dunkirk="GBR", calais="GBR"),
        funds={"GBR": 1000, "FRA": 700, "DEU": 1000}, tech={"DEU": "332102", "GBR": "111211"},
        ai={"DEU": "AGGRESSIVE", "FRA": "TURTLE"},
        events=[
            ("dun_boats", EASY, "GBR", "FROM:3", "SPAWN:GBR:TRN:1:1:3:dover;MORALE:GBR:1:3"),
            ("dun_halt", EASY, "DEU", "FROM:5", "MORALE:DEU:-1:2"),
            ("dun_lille", EASY, "FRA", "HELD:DEU:lille", "MORALE:FRA:1:3"),
            ("dun_belgium", HARD, "DEU", "FROM:8", "SPAWN:DEU:ARM:3:2:2:ostend;SPAWN:DEU:ART:3:1:2:ostend"),
            ("dun_won", EASY, "FRA/degaulle", "WON", ""),
        ])
mission("ww2_london", "ww2_europe", "ALLIES", 114, "channel", 1940, "GBR",
        hold(20, "london"),
        {"AXIS": ["DEU"], "ALLIES": ["GBR"]},
        {"GBR": "HQ 2 1, INF 2 6 2, INF 1 4, ARM 2 2, AT 2 2, ART 2 2, AA 3 3, DD 2 4, CA 2 2, BB 3 1",
         "DEU": "HQ 2 1, MAR 3 5, INF 3 6, ARM 3 3, ART 2 2, TRN 2 6, DD 2 4, CA 2 2, BB 2 1, SS 2 3"},
        owners={k: "DEU" for k in ("dunkirk calais lille amiens paris rouen le_havre caen cherbourg saint_lo "
                                   "rennes brest chartres reims brussels ostend antwerp").split()},
        reserve=["POL"], funds={"GBR": 1200, "DEU": 1900}, tech={"DEU": "332222", "GBR": "221321"}, ai={"DEU": "AGGRESSIVE"},
        events=[
            ("lon_blitz", EASY, "DEU", "FROM:3", "HURT:GBR:*:10;FUNDS:GBR:-150"),
            ("lon_radar", EASY, "GBR", "FROM:5", "SPAWN:GBR:AA:3:1:2:dover"),
            ("lon_landing", EASY, "DEU", "FROM:8", "SPAWN:DEU:MAR:3:2:3:@-2.0/50.72;SPAWN:DEU:ARM:3:1:2:@-2.0/50.72"),
            ("lon_east", HARD, "DEU", "FROM:12", "SPAWN:DEU:MAR:3:2:3:@1.6/52.4;SPAWN:DEU:ARM:3:1:2:@1.6/52.4"),
            ("lon_poles", EASY, "POL", "FROM:10",
             "JOIN:POL:ALLIES:TURTLE;SPAWN:POL:AA:4:1:2:london;SPAWN:POL:INF:3:1:1:london;SPAWN:POL:SUP:1:1:1:london;MORALE:GBR:1:5"),
            ("lon_dowding", EASY, "GBR/dowding", "FROM:15", "MORALE:GBR:1:5;MORALE:DEU:-1:2"),
            ("lon_won", EASY, "GBR/churchill", "WON", ""),
        ])
mission("ww2_italy", "ww2_europe", "ALLIES", 117, "italy_1943", 1943, "USA",
        attack(42, "rome"),
        {"AXIS": ["DEU", "ITA"], "ALLIES": ["USA", "GBR"]},
        {"USA": "HQ 2 1, MAR 3 4, INF 2 5 2, ARM 2 4, ART 2 3, SUP 1 2, TRN 2 6, DD 3 3, CA 3 2",
         "GBR": "MAR 2 2, INF 2 2, TRN 2 2, DD 2 2, BB 2 1",
         "DEU": "HQ 2 1, INF 3 5 2, ARM 3 3, AT 3 2, ART 3 2, AA 2 1",
         "ITA": "INF 1 9, ART 1 2, AA 1 1, DD 1 2"},
        owners={"rome": "DEU"}, fleet={"USA": (13.4, 36.6), "GBR": (15.9, 36.4)},
        # 登陸從西西里開始：義大利是在那裡動搖的。
        reserve=["POL"], funds={"USA": 2200, "GBR": 900, "DEU": 1100, "ITA": 500}, tech={"USA": "222323", "DEU": "332102"},
        ai={"DEU": "TURTLE", "ITA": "TURTLE", "GBR": "BALANCED"},
        events=[
            ("ita_mussolini", EASY, "ITA", "HELD:USA:syracuse,palermo",
             "JOIN:ITA:ALLIES:TURTLE;MORALE:DEU:-1:3;SPAWN:DEU:INF:3:1:2:rome"),
            ("ita_cassino", HARD, "DEU", "HELD:USA:naples", "SPAWN:DEU:INF:4:2:2:cassino;SPAWN:DEU:ART:3:1:2:cassino"),
            ("ita_anzio", EASY, "GBR/churchill", "FROM:16", "SPAWN:USA:MAR:3:2:2:@12.7/41.5"),
            ("ita_bear", EASY, "POL", "HELD:USA:cassino", "JOIN:POL:ALLIES:AGGRESSIVE;SPAWN:POL:ART:3:2:1:cassino;SPAWN:POL:INF:3:2:2:cassino;SPAWN:POL:SUP:1:1:1:cassino;MORALE:USA:1:4"),
        ])
mission("ww2_normandy", "ww2_europe", "ALLIES", 118, "channel", 1944, "USA",
        attack(36, "paris"),
        {"AXIS": ["DEU"], "ALLIES": ["USA", "GBR"]},
        {"USA": "HQ 3 1, MAR 3 5, INF 3 5 2, ARM 2 5, ART 2 3, AA 2 1, SUP 1 3, TRN 2 6, DD 3 3, BB 3 2, CV 3 1",
         "GBR": "INF 3 4 2, ARM 2 3, TRN 2 3, DD 3 2, CA 3 1",
         "DEU": "HQ 3 1, INF 2 9 2, ARM 3 4, AT 3 4, ART 3 4, AA 2 2, SS 2 2"},
        owners=dict({k: "DEU" for k in ("dunkirk calais lille amiens paris rouen le_havre caen cherbourg saint_lo "
                                        "rennes brest chartres reims brussels ostend antwerp").split()},
                    plymouth="USA", weymouth="USA", southampton="USA", bristol="USA"),
        reserve=["FRA"], fleet={"USA": (-0.95, 49.95), "GBR": (-0.35, 49.95)},
        funds={"USA": 2400, "GBR": 1200, "DEU": 1500}, tech={"USA": "333333", "GBR": "222322", "DEU": "333102"},
        ai={"DEU": "BALANCED", "GBR": "AGGRESSIVE"},
        events=[
            ("nor_dday", EASY, "USA/eisenhower", "FROM:1",
             "SPAWN:USA:MAR:3:2:3:@-1.05/49.33;SPAWN:GBR:INF:3:2:3:@-0.45/49.30;HURT:DEU:ART:30"),
            ("nor_sleep", EASY, "DEU", "FROM:2", "MORALE:DEU:-1:3"),
            ("nor_rommel", EASY, "DEU/rommel", "FROM:3", "MORALE:DEU:1:2"),
            ("nor_crossword", EASY, "GBR", "FROM:4", "FUNDS:GBR:150;FUNDS:USA:150"),
            ("nor_panzer", EASY, "DEU", "FROM:6", "SPAWN:DEU:ARM:3:1:3:chartres"),
            ("nor_tigers", HARD, "DEU", "FROM:7", "SPAWN:DEU:ARM:4:2:2:caen"),
            ("nor_paris", EASY, "FRA", "HELD:USA:chartres",
             "JOIN:FRA:ALLIES:AGGRESSIVE;SPAWN:FRA:INF:1:1:3:@2.3/48.7;SPAWN:FRA:ARM:2:1:1:chartres;SPAWN:FRA:SUP:1:1:1:chartres;MORALE:DEU:-1:4"),
            ("nor_won", EASY, "FRA/degaulle", "WON", ""),
        ])
mission("ww2_rhine", "ww2_europe", "ALLIES", 119, "rhine_1945", 1945, "USA",
        attack(34, "cologne", "essen", "frankfurt"),
        {"AXIS": ["DEU"], "ALLIES": ["USA", "GBR", "FRA"]},
        {"USA": "HQ 3 1, INF 3 9 2, ARM 3 6, ART 3 4, ROC 2 1, REC 2 2, SUP 1 3",
         "GBR": "INF 3 5 2, ARM 3 3, ART 2 2, SUP 1 1", "FRA": "INF 2 4, ARM 2 1",
         "DEU": "HQ 3 1, INF 2 13 2, ARM 3 4, AT 3 5, ART 3 4, AA 3 2"},
        funds={"USA": 2200, "GBR": 1100, "FRA": 600, "DEU": 1500}, tech={"USA": "333303", "DEU": "333102"},
        ai={"DEU": "TURTLE", "GBR": "AGGRESSIVE", "FRA": "BALANCED"},
        events=[
            ("rhi_ardennes", EASY, "DEU", "FROM:4", "SPAWN:DEU:ARM:3:2:4:@6.6/50.25;MORALE:DEU:1:4"),
            ("rhi_patton", EASY, "USA/patton", "FROM:6", "MORALE:USA:1:2"),
            ("rhi_nuts", EASY, "USA/mcauliffe", "FROM:8&HELD:USA:bastogne", "MORALE:USA:1:4;SPAWN:USA:INF:3:1:2:bastogne"),
            ("rhi_remagen", EASY, "USA", "HELD:USA:remagen", "SPAWN:USA:INF:3:2:2:remagen;MORALE:DEU:-1:4"),
            ("rhi_dams", HARD, "DEU", "FROM:10", "HURT:USA:ARM:15;HURT:GBR:ARM:15;SPAWN:DEU:INF:2:2:2:essen"),
        ])
mission("ww2_berlin", "ww2_europe", "ALLIES", 120, "berlin_1945", 1945, "RUS",
        attack(32, "berlin"),
        {"AXIS": ["DEU"], "ALLIES": ["RUS", "USA", "GBR", "FRA"]},
        {"RUS": "HQ 3 1, INF 3 9 2, ARM 3 7 2, ART 3 5, ROC 3 4, SUP 1 3, AA 2 1",
         "USA": "INF 3 5 2, ARM 3 3, ART 3 2, SUP 1 1", "GBR": "INF 3 4 2, ARM 3 2", "FRA": "INF 2 3, ARM 2 2",
         "DEU": "HQ 3 1, INF 3 12 3, INF 2 8 2, ARM 4 6 2, AT 4 7 2, ART 4 5, ROC 3 3, AA 4 5"},
        funds={"RUS": 2400, "USA": 1300, "GBR": 900, "FRA": 700, "DEU": 2600},
        tech={"RUS": "333103", "USA": "333303", "DEU": "343302"},
        ai={"DEU": "TURTLE", "USA": "BALANCED", "GBR": "BALANCED", "FRA": "BALANCED"},
        events=[
            ("ber_fortress", EASY, "DEU", "FROM:1", "SPAWN:DEU:AA:4:2:2:berlin;SPAWN:DEU:AT:4:2:2:berlin"),
            ("ber_konev", EASY, "RUS/konev", "FROM:3", "MORALE:RUS:1:2"),
            ("ber_seelow", EASY, "RUS", "HELD:RUS:seelow", "MORALE:DEU:-1:4;FUNDS:RUS:300"),
            ("ber_militia", HARD, "DEU", "FROM:7", "SPAWN:DEU:INF:1:1:6:berlin"),
            ("ber_elbe", EASY, "USA", "FROM:8", "MORALE:RUS:1:3;MORALE:USA:1:3"),
            ("ber_steiner", EASY, "DEU", "FROM:13", "MORALE:DEU:-2:4"),
            ("ber_won", EASY, "RUS", "WON", ""),
        ])

# ---- 二戰 · 太平洋 · 軸心 ----
mission("ww2_pearl", "ww2_pacific", "AXIS", 201, "hawaii_1941", 1941, "JPN",
        attack(26, "honolulu"),
        {"AXIS": ["JPN"], "ALLIES": ["USA"]},
        {"JPN": "MAR 3 9, INF 3 2 2, AA 2 1, TRN 2 4, CV 4 6, BB 3 2, CA 3 2, DD 3 5, SS 2 3",
         "USA": "INF 2 4 2, AA 2 1, ART 2 1, BB 2 4, CA 2 1, DD 2 3"},
        fleet={"JPN": (-158.4, 23.6)},
        funds={"JPN": 2400, "USA": 900}, tech={"JPN": "322432", "USA": "221222"}, ai={"USA": "TURTLE"},
        events=[
            ("pearl_tora", EASY, "JPN/fuchida", "FROM:1", "HURT:USA:BB:50;HURT:USA:DD:30;HURT:USA:AA:40;MORALE:JPN:1:3"),
            ("pearl_arizona", EASY, "USA", "FEWER:USA:BATTLESHIP:3", "MORALE:USA:-2:4"),
            ("pearl_carriers", HARD, "USA", "FROM:7", "SPAWN:USA:CV:3:1:2:@-159.0/19.2;SPAWN:USA:CA:3:1:2:@-159.0/19.2"),
            ("pearl_won", EASY, "JPN/yamamoto", "WON", ""),
        ])
mission("ww2_philippines_1941", "ww2_pacific", "AXIS", 202, "philippines_1941", 1941, "JPN",
        attack(32, "manila", "bataan"),
        {"AXIS": ["JPN"], "ALLIES": ["USA"]},
        {"JPN": "HQ 2 1, MAR 3 6, INF 3 5 2, ARM 2 3, ART 2 2, TRN 2 7, DD 3 3, CA 3 2, CV 3 2",
         "USA": "HQ 2 1, INF 2 6, INF 1 6, ARM 1 2, ART 2 2, AA 1 2, DD 1 2, SS 2 2"},
        funds={"JPN": 1900, "USA": 700}, tech={"JPN": "322332", "USA": "111111"}, ai={"USA": "TURTLE"},
        events=[
            ("phi_clark", EASY, "JPN", "FROM:1", "HURT:USA:AA:50;MORALE:USA:-1:2"),
            ("phi_open_city", EASY, "USA", "HELD:JPN:manila", "SPAWN:USA:INF:2:2:2:bataan;MORALE:USA:-1:3"),
            ("phi_guns", HARD, "USA", "FROM:9", "SPAWN:USA:ART:4:1:2:bataan;SPAWN:USA:INF:2:1:2:bataan"),
            ("phi_return", EASY, "USA/macarthur", "WON", ""),
        ])
mission("ww2_coral_sea_axis", "ww2_pacific", "AXIS", 204, "coral_sea_1942", 1942, "JPN",
        attack(36, "port_moresby", "tulagi"),
        {"AXIS": ["JPN"], "ALLIES": ["USA", "AUS"]},
        {"JPN": "HQ 2 1, MAR 3 5, INF 3 3, MTN 2 2, TRN 2 5, CV 4 3, CA 3 3, DD 3 4, SS 3 2",
         "USA": "MAR 2 2, CV 3 2, CA 3 2, DD 3 3, INF 2 1",
         "AUS": "INF 2 5, INF 1 4, ART 1 2, AA 1 1, DD 1 1"},
        funds={"JPN": 2000, "USA": 1000, "AUS": 700}, tech={"JPN": "322432", "USA": "222332"},
        ai={"USA": "BALANCED", "AUS": "TURTLE"},
        events=[
            ("cor_codes", HARD, "USA", "FROM:3", "SPAWN:USA:CV:3:1:1:@156.0/-13.5;SPAWN:USA:CA:3:1:1:@156.0/-13.5"),
            ("cor_flattop", EASY, "USA", "FEWER:JPN:CARRIER:3", "MORALE:JPN:-1:3"),
            ("cor_lady", EASY, "USA", "FEWER:USA:CARRIER:2", "MORALE:USA:-1:4"),
            ("cor_kokoda", EASY, "AUS", "FROM:7", "SPAWN:AUS:MTN:2:1:2:port_moresby"),
            ("cor_won", EASY, "JPN", "WON", ""),
        ])
mission("ww2_nomonhan", "ww2_pacific", "AXIS", 205, "nomonhan", 1942, "JPN",
        attack(34, "nomonhan", "tamsag", "choibalsan", "borzya"),
        {"AXIS": ["JPN"], "ALLIES": ["MNG", "RUS"]},
        {"JPN": "HQ 3 1, INF 3 10 2, ARM 2 6 2, ART 3 4, AT 2 3, REC 2 2, AA 2 1, SUP 1 3",
         "MNG": "INF 1 5, REC 2 4", "RUS": "HQ 2 1, INF 2 9 2, ARM 2 6 2, ART 2 4, AT 2 4, SUP 1 1"},
        funds={"JPN": 2200, "MNG": 500, "RUS": 1800}, tech={"JPN": "332302", "RUS": "221102"},
        ai={"MNG": "TURTLE", "RUS": "BALANCED"},
        events=[
            ("nom_river", EASY, "JPN", "HELD:JPN:nomonhan", "MORALE:JPN:1:3"),
            ("nom_trucks", HARD, "RUS", "FROM:5", "SPAWN:RUS:ART:3:1:3:tamsag;SPAWN:RUS:SUP:1:1:1:tamsag"),
            ("nom_zhukov", EASY, "RUS/zhukov", "FROM:6", "SPAWN:RUS:ARM:2:2:3:choibalsan;MORALE:RUS:1:4"),
            ("nom_won", EASY, "JPN", "WON", ""),
        ])
mission("ww2_west_coast", "ww2_pacific", "AXIS", 206, "west_coast", 1943, "JPN",
        attack(34, "san_francisco", "los_angeles"),
        {"AXIS": ["JPN"], "ALLIES": ["USA", "CAN"]},
        {"JPN": "HQ 3 1, MAR 4 5, INF 3 8 2, ARM 3 5, ART 3 4, AA 2 2, SUP 1 3, TRN 2 5, CV 4 2, BB 3 1, CA 3 2, DD 3 3",
         "USA": "HQ 2 1, INF 2 7 2, INF 1 4, ARM 2 4, AT 2 3, ART 2 3, AA 2 3, CA 2 1, DD 2 2, SS 2 2",
         "CAN": "INF 2 2"},
        funds={"JPN": 3200, "USA": 1100, "CAN": 300}, tech={"JPN": "333432", "USA": "222222"},
        ai={"USA": "TURTLE", "CAN": "TURTLE"},
        events=[
            ("wc_searchlights", EASY, "USA", "FROM:3", "HURT:USA:AA:25"),
            ("wc_balloons", EASY, "JPN", "FROM:7", "HURT:USA:INF:10"),
            ("wc_farthest", EASY, "JPN/yamamoto", "HELD:JPN:san_francisco", "MORALE:JPN:1:5;FUNDS:JPN:400"),
            ("wc_rockies", HARD, "USA", "FROM:10", "SPAWN:USA:ARM:3:2:3:salt_lake;SPAWN:USA:INF:3:2:2:reno"),
        ])
_BETRAYAL = ("JOIN:DEU:REICH:AGGRESSIVE;JOIN:ITA:REICH:BALANCED;SPAWN:DEU:ARM:4:2:3:boston;SPAWN:DEU:INF:3:2:3:charleston;"
             "FUNDS:DEU:1200;GOAL:CAPTURE_PROVINCES:halifax,charleston;EXTEND:24")
mission("ww2_high_castle", "ww2_pacific", "AXIS", 207, "north_america", 1946, "JPN",
        attack(42, "new_york", "washington", "ottawa"),
        {"AXIS": ["JPN", "DEU", "ITA"], "ALLIES": ["USA", "CAN"]},
        {"JPN": "HQ 4 1, INF 3 9 2, MTN 3 3, ARM 3 8 2, ART 3 4, ROC 3 2, AA 3 2, REC 2 3, SUP 1 4",
         "DEU": "HQ 3 1, INF 3 6 2, ARM 4 5 2, ART 3 3, SUP 1 2, CA 3 2, BB 3 1, SS 3 2",
         "ITA": "INF 2 4 2, ARM 2 2, CA 2 1",
         "USA": "HQ 3 1, INF 3 12 2, INF 2 8, ARM 3 6, AT 3 8 2, ART 3 6, AA 3 4, DD 2 3",
         "CAN": "INF 2 5 2, AT 2 2, ART 2 2"},
        owners=dict({k: "JPN" for k in "denver santa_fe rapid_city amarillo".split()},
                    boston="DEU", halifax="DEU", charleston="DEU", miami="ITA"),
        funds={"JPN": 2800, "DEU": 1600, "ITA": 700, "USA": 2200, "CAN": 700},
        tech={"JPN": "333433", "DEU": "343333", "USA": "333323"},
        ai={"DEU": "AGGRESSIVE", "ITA": "BALANCED", "USA": "TURTLE", "CAN": "TURTLE"},
        events=[
            ("hc_bunkers", EASY, "USA", "FROM:1", "SPAWN:USA:AT:4:3:2:washington;SPAWN:USA:ART:4:2:2:new_york"),
            ("hc_film", EASY, "USA", "FROM:9", "MORALE:JPN:-1:2;MORALE:USA:1:3"),
            ("hc_washington", EASY, "USA", "HELD:JPN:washington", "MORALE:USA:-2:5"),
            ("hc_betrayal", HARD, "DEU", "WON", _BETRAYAL),
            ("hc_won", EASY, "JPN", "WON", ""),
        ])

# ---- 二戰 · 太平洋 · 同盟 ----
mission("ww2_pearl_allies", "ww2_pacific", "ALLIES", 211, "hawaii_1941", 1941, "USA",
        hold(16, "honolulu"),
        {"AXIS": ["JPN"], "ALLIES": ["USA"]},
        {"USA": "INF 2 4 2, AA 2 1, ART 2 1, BB 2 4, CA 2 2, DD 2 4, SS 2 2",
         "JPN": "MAR 3 5, TRN 2 5, CV 3 3, BB 3 1, CA 3 2, DD 3 3, SS 2 2"},
        funds={"JPN": 1800, "USA": 1100}, tech={"JPN": "322432", "USA": "221222"}, ai={"JPN": "AGGRESSIVE"}, fleet={"JPN": (-158.4, 23.6)},
        events=[
            ("pearl_dawn", EASY, "JPN", "FROM:1", "HURT:USA:BB:50;HURT:USA:DD:30;HURT:USA:AA:40"),
            ("pearl_arizona", EASY, "USA", "FEWER:USA:BATTLESHIP:3", "MORALE:USA:-1:3"),
            ("pearl_infamy", EASY, "USA/roosevelt", "FROM:2", "MORALE:USA:1:2"),
            ("pearl_carriers", EASY, "USA", "FROM:7", "SPAWN:USA:CV:3:1:2:@-159.0/19.2"),
            ("pearl_second", HARD, "JPN", "FROM:9", "SPAWN:JPN:CV:4:1:1:@-160.5/24.8;SPAWN:JPN:DD:3:1:2:@-160.5/24.8"),
        ])
mission("ww2_coral_sea", "ww2_pacific", "ALLIES", 213, "coral_sea_1942", 1942, "USA",
        hold(20, "port_moresby", "townsville"),
        {"AXIS": ["JPN"], "ALLIES": ["USA", "AUS"]},
        {"USA": "MAR 3 3, INF 2 2, TRN 2 2, CV 3 2, CA 3 2, DD 3 4, SS 2 2",
         "AUS": "INF 2 8, INF 1 3, ART 2 3, AA 2 2, MTN 2 2, DD 2 1",
         "JPN": "HQ 2 1, MAR 3 5, INF 3 4, MTN 2 2, TRN 2 5, CV 4 2, CA 3 3, DD 3 4, SS 3 2"},
        funds={"JPN": 1900, "USA": 1300, "AUS": 800}, tech={"JPN": "322432", "USA": "222332"},
        ai={"JPN": "AGGRESSIVE", "AUS": "TURTLE"},
        events=[
            ("cor_codes", EASY, "USA", "FROM:3", "SPAWN:USA:CV:3:1:1:@156.0/-13.5"),
            ("cor_flattop", EASY, "USA", "FEWER:JPN:CARRIER:2", "MORALE:JPN:-1:4;MORALE:USA:1:3"),
            ("cor_lady", EASY, "USA", "FEWER:USA:CARRIER:2", "MORALE:USA:-1:3"),
            ("cor_kokoda", EASY, "AUS", "FROM:7", "SPAWN:AUS:MTN:3:1:2:port_moresby"),
            ("cor_track", HARD, "JPN", "FROM:8", "SPAWN:JPN:MTN:3:2:3:lae"),
        ])
mission("ww2_guadalcanal", "ww2_pacific", "ALLIES", 214, "coral_sea_1942", 1942, "USA",
        attack(40, "tulagi", "bougainville", "lae"),
        {"AXIS": ["JPN"], "ALLIES": ["USA", "AUS"]},
        {"USA": "HQ 2 1, MAR 3 8, INF 2 4 2, ART 2 2, AA 2 1, SUP 1 1, TRN 2 6, CV 3 2, BB 3 1, CA 3 3, DD 3 5, SS 2 2",
         "AUS": "INF 2 7, MTN 2 3, ART 2 2, DD 2 1",
         "JPN": "HQ 2 1, INF 2 8, MAR 2 3, MTN 2 2, ART 2 2, AA 2 2, CV 3 1, CA 3 3, DD 3 4, SS 3 2"},
        owners={"tulagi": "JPN"},
        funds={"USA": 2100, "AUS": 700, "JPN": 1200}, tech={"USA": "222332", "JPN": "322332"},
        ai={"JPN": "TURTLE", "AUS": "BALANCED"},
        fleet={"USA": {"CARRIER": [(161.6, -11.6), (158.6, -10.8)], "TRANSPORT_SHIP": (161.2, -10.9), "SUBMARINE": (156.4, -8.8),
                       "*": [(160.6, -11.0), (158.9, -10.4)]}},
        events=[
            ("gua_airfield", EASY, "USA", "HELD:USA:tulagi", "FUNDS:USA:500;MORALE:USA:1:3"),
            ("gua_savo", EASY, "JPN", "FROM:3", "HURT:USA:CA:45"),
            ("gua_express", EASY, "JPN", "FROM:6", "SPAWN:JPN:INF:2:1:3:@159.7/-9.3;SPAWN:JPN:DD:3:1:2:@159.2/-8.6"),
            ("gua_kokoda", EASY, "AUS", "FROM:7", "SPAWN:AUS:MTN:3:1:2:port_moresby;MORALE:AUS:1:3"),
            ("gua_battleships", HARD, "JPN", "FROM:10", "SPAWN:JPN:BB:4:1:2:@157.8/-7.6"),
            ("gua_yamamoto", EASY, "JPN", "HELD:USA:bougainville", "MORALE:JPN:-2:5"),
            ("gua_won", EASY, "USA", "WON", ""),
        ])
mission("ww2_okinawa", "ww2_pacific", "ALLIES", 216, "okinawa_1945", 1945, "USA",
        attack(28, "naha", "itoman", "nago"),
        {"AXIS": ["JPN"], "ALLIES": ["USA", "GBR"]},
        {"USA": "HQ 3 1, MAR 4 7, INF 3 5 2, ARM 3 4, ART 3 3, SUP 1 2, TRN 3 7, CV 4 2, BB 3 3, CA 3 2, DD 3 6",
         "GBR": "TRN 2 1, INF 2 1, CV 3 1, DD 3 2",
         "JPN": "HQ 3 1, INF 3 10 2, INF 1 4 2, AT 3 3, ART 3 5, AA 2 2, ARM 2 1, SS 2 1"},
        funds={"USA": 2400, "GBR": 400, "JPN": 1100}, tech={"USA": "333433", "GBR": "222332", "JPN": "322211"},
        ai={"JPN": "TURTLE", "GBR": "BALANCED"},
        fleet={"USA": {"TRANSPORT_SHIP": (127.45, 26.45), "CARRIER": (128.7, 26.1), "*": [(127.4, 26.55), (127.5, 26.3), (128.3, 26.2)]},
               "GBR": (127.3, 25.85)},
        events=[
            ("oki_easter", EASY, "USA", "FROM:1", "MORALE:USA:1:2"),
            ("oki_kamikaze", EASY, "JPN", "FROM:3", "HURT:USA:DD:35;HURT:USA:CV:15"),
            ("oki_yamato", EASY, "JPN", "FROM:5", "SPAWN:JPN:BB:5:2:1:@128.6/28.2;SPAWN:JPN:DD:3:1:3:@128.6/28.2"),
            ("oki_yamato_sunk", EASY, "JPN", "FROM:6&FEWER:JPN:BATTLESHIP:1", "MORALE:JPN:-2:5"),
            ("oki_ridge", HARD, "JPN", "FROM:7", "SPAWN:JPN:INF:4:2:2:kunigami;MORALE:JPN:1:4;FUNDS:JPN:300"),
            ("oki_doss", EASY, "USA", "HELD:USA:naha", "MORALE:USA:1:4"),
            ("oki_won", EASY, "USA", "WON", ""),
        ])
mission("ww2_downfall", "ww2_pacific", "ALLIES", 217, "japan_1945", 1945, "USA",
        attack(42, "kagoshima", "tokyo", "sapporo"),
        {"AXIS": ["JPN"], "ALLIES": ["USA", "GBR"]},
        {"USA": "MAR 4 6, INF 3 6 2, ARM 3 1, SUP 1 1, TRN 3 6, CV 4 3, BB 3 2, CA 3 3, DD 3 4",
         "GBR": "INF 3 2, TRN 2 2, CV 3 1, CA 3 1, DD 3 2",
         "JPN": "HQ 2 1, INF 2 12 2, INF 1 8, ARM 2 4, AT 2 5, ART 2 5, AA 2 4, DD 2 2, SS 2 3"},
        funds={"USA": 3000, "GBR": 800, "JPN": 1300, "RUS": 900},
        tech={"USA": "333433", "GBR": "222332", "JPN": "222211", "RUS": "333202"},
        ai={"JPN": "TURTLE", "GBR": "AGGRESSIVE"},
        events=[
            ("dow_landing", EASY, "USA/macarthur", "FROM:1",
             "SPAWN:USA:INF:3:2:4:@131.1/31.35;SPAWN:USA:ARM:3:1:3:@131.1/31.35;SPAWN:USA:ART:3:1:2:@131.1/31.35;"
             "SPAWN:USA:HQ:3:1:1:@131.1/31.35;SPAWN:USA:SUP:1:1:2:@131.1/31.35;MORALE:USA:1:3"),
            ("dow_scorched", EASY, "JPN/anami", "FROM:2", "MORALE:JPN:1:4;SPAWN:JPN:INF:1:1:3:kumamoto"),
            ("dow_burnt", EASY, "USA", "HELD:USA:kagoshima", "FUNDS:USA:-300"),
            ("dow_ketsugo", HARD, "JPN", "FROM:4", "HURT:USA:TRN:35;HURT:USA:CV:25;SPAWN:JPN:INF:2:2:3:kagoshima"),
            ("dow_ike", EASY, "USA/eisenhower", "FROM:5", ""),
            ("dow_bomb", EASY, "USA/truman", "FROM:6", "CHOICE;BLAST:hiroshima;MORALE:JPN:-1:4"),
            ("dow_hiroshima", EASY, "JPN", "CHOSE:dow_bomb", ""),
            ("dow_second", EASY, "USA/truman", "CHOSE:dow_bomb&FROM:8", "CHOICE;BLAST:nagasaki;MORALE:JPN:-1:4"),
            ("dow_nagasaki", EASY, "JPN", "CHOSE:dow_second", ""),
            ("dow_soviets", EASY, "RUS", "FROM:9",
             "JOIN:RUS:ALLIES:AGGRESSIVE;SPAWN:RUS:INF:3:2:4:@141.8/44.2;SPAWN:RUS:ARM:3:2:2:@141.8/44.2;SPAWN:RUS:ART:3:1:2:@141.8/44.2;SPAWN:RUS:SUP:1:1:1:@141.8/44.2"),
            ("dow_broadcast", EASY, "JPN", "CHOSE:dow_second&FROM:10", "MORALE:JPN:-2:6;FUNDS:JPN:-800"),
            ("dow_cabinet", EASY, "JPN", "HELD:USA:osaka,fukuoka", "MORALE:JPN:-2:5;FUNDS:JPN:-500"),
            ("dow_coronet", EASY, "USA", "FROM:13&HELD:USA:kagoshima",
             "SPAWN:USA:MAR:4:2:3:@140.5/35.4;SPAWN:USA:ARM:3:2:3:@140.5/35.4;SPAWN:USA:ART:3:1:2:@140.5/35.4;"
             "SPAWN:USA:SUP:1:1:1:@140.5/35.4"),
            ("dow_matsushiro", HARD, "JPN/anami", "WON",
             "SPAWN:JPN:INF:3:2:3:nagano;SPAWN:JPN:ART:3:1:2:nagano;GOAL:CAPTURE_PROVINCES:nagano;EXTEND:10"),
            # 目標城市是蘇聯佔走的：它不交出來。翻臉之後那座城不再算「我方」，原本的目標自己就變回未完成。
            ("dow_curtain", EASY, "RUS/vasilevsky", "WON&OWNSGOAL:RUS",
             "JOIN:RUS:EAST:AGGRESSIVE;FUNDS:RUS:600;SPAWN:RUS:ARM:3:1:3:vladivostok;SPAWN:RUS:INF:3:2:2:@141.8/44.2;"
             "SPAWN:USA:MAR:4:2:4:@140.6/42.0;SPAWN:USA:ARM:3:2:3:@140.6/42.0;SPAWN:USA:ART:3:1:2:@140.6/42.0;"
             "SPAWN:USA:SUP:1:1:1:@140.6/42.0;EXTEND:16"),
            ("dow_won", EASY, "USA/macarthur", "WON", ""),
            ("dow_divided", EASY, "RUS", "WON&OWNS:RUS:wakkanai", ""),
        ])

# ---- 冷戰 · 東方 ----
_KINMEN = {"funds": {"CHN": 1300, "TWN": 900}, "tech": {"CHN": "221001", "TWN": "221111"}}
mission("cw_kinmen", "cold_war", "EAST", 301, "kinmen_1949", 1949, "CHN",
        attack(28, "kinmen", "taiwushan"),
        {"EAST": ["CHN"], "WEST": ["TWN"]},
        {"CHN": "HQ 2 1, INF 3 10 2, MAR 3 6, ART 3 5, SUP 1 2, TRN 2 8",
         "TWN": "HQ 2 1, INF 2 4 2, ARM 1 2, ART 2 2, AA 1 1, DD 2 1"},
        ai={"TWN": "TURTLE"},
        events=[
            ("kin_tide", EASY, "CHN", "FROM:4", "HURT:CHN:TRN:40"),
            ("kin_bears", EASY, "TWN", "HELD:CHN:guningtou", "SPAWN:TWN:ARM:2:1:2:shamei"),
            ("kin_reinforce", HARD, "TWN", "FROM:8", "SPAWN:TWN:INF:2:2:3:kinmen"),
        ], **_KINMEN)
_UN_KOREA = "JOIN:USA:WEST:BALANCED;SPAWN:USA:HQ:2:1:1:busan;SPAWN:USA:INF:2:2:3:busan;SPAWN:USA:ARM:2:1:2:busan;FUNDS:USA:700"
mission("cw_korea", "cold_war", "EAST", 302, "korea_1950", 1950, "PRK",
        attack(30, "seoul", "daegu", "busan"),
        {"EAST": ["PRK"], "WEST": ["KOR"]},
        {"PRK": "HQ 2 1, INF 3 9 2, ARM 2 6 2, ART 2 4, REC 2 2, SUP 1 3",
         "KOR": "HQ 1 1, INF 1 9 2, AT 1 2, ART 1 2"},
        reserve=["USA"],
        funds={"PRK": 1600, "KOR": 700}, tech={"PRK": "222002", "USA": "222322"}, ai={"KOR": "TURTLE"},
        events=[
            ("kor_un", EASY, "USA", "FROM:6", _UN_KOREA),
            ("kor_inchon", EASY, "USA/macarthur", "FROM:14", "SPAWN:USA:MAR:3:2:3:@126.7/37.35;SPAWN:USA:ARM:2:1:1:@126.7/37.35"),
            ("kor_jets", HARD, "USA", "FROM:9", "SPAWN:USA:CV:3:1:1:gangneung;HURT:PRK:SUP:50"),
            ("kor_yalu", EASY, "CHN", "HELD:KOR:pyongyang", "JOIN:CHN:EAST:AGGRESSIVE;SPAWN:CHN:INF:2:2:5:dandong;FUNDS:CHN:500"),
        ])
_BERLIN_OWNERS = {}
_BERLIN_BLOCS = {"EAST": ["DDR", "RUS"], "WEST": ["USA", "GBR", "FRA"]}
mission("cw_berlin_wall", "cold_war", "EAST", 304, "berlin_1961", 1961, "RUS",
        attack(26, "charlottenburg", "tempelhof", "tegel"),
        _BERLIN_BLOCS,
        {"RUS": "HQ 3 1, ARM 3 5 2, INF 3 6 2, ART 3 3, ROC 2 1, SUP 1 2",
         "DDR": "INF 2 7, ARM 2 2, AT 2 2",
         "USA": "HQ 3 1, INF 3 6 3, ARM 3 3, AT 3 4 2, ART 3 2, AA 2 1", "GBR": "INF 3 5 2, ARM 3 2, AT 3 2",
         "FRA": "INF 3 4 2, AT 3 2"},
        funds={"RUS": 1800, "DDR": 700, "USA": 1500, "GBR": 1000, "FRA": 900},
        tech={"RUS": "333303", "USA": "333303"},
        ai={"DDR": "BALANCED", "USA": "TURTLE", "GBR": "TURTLE", "FRA": "TURTLE"},
        events=[
            ("wall_night", EASY, "DDR", "FROM:1", "FUNDS:DDR:300;MORALE:USA:-1:2"),
            ("wall_leap", EASY, "DDR", "FROM:3", "HURT:DDR:INF:10"),
            ("wall_charlie", EASY, "RUS", "HELD:RUS:checkpoint_charlie", "MORALE:USA:-1:3"),
            ("wall_airlift", HARD, "USA", "FROM:7", "FUNDS:USA:500;SPAWN:USA:INF:3:2:2:tempelhof;SPAWN:USA:AT:3:1:2:tegel"),
        ])
_EUROPE_86_FUNDS = {"RUS": 2600, "POL": 700, "CZE": 500, "HUN": 400, "DDR": 600, "DEU": 900, "FRA": 1500,
                    "GBR": 1300, "NLD": 500, "BEL": 500, "DNK": 400, "CHE": 500, "AUT": 400, "SWE": 500}
mission("cw_conquest_europe", "cold_war", "EAST", 307, "europe_1985", 1986, "RUS",
        attack(38, "paris", "brussels", "london"),
        {"NATO": ["DEU", "FRA", "GBR", "NLD", "BEL", "DNK"], "PACT": ["RUS", "POL", "CZE", "HUN", "DDR"]},
        {"RUS": "HQ 4 1, ARM 4 9 2, INF 3 8 2, MAR 3 3, ART 3 4, ROC 3 3, AA 3 3, SUP 1 4, TRN 2 4, CA 3 2, SS 3 2",
         "POL": "INF 2 4, ARM 2 2", "CZE": "INF 2 2, ART 2 1", "HUN": "INF 2 1", "DDR": "INF 2 3, ARM 2 2",
         "DEU": "HQ 3 1, INF 3 4 2, ARM 3 3, AT 3 4", "FRA": "HQ 3 1, INF 3 6 2, ARM 3 4, AT 3 3, ART 3 2, AA 3 2",
         "GBR": "INF 3 5 2, ARM 3 2, AA 3 2, DD 3 3, CA 3 1", "NLD": "INF 2 2, AT 2 1", "BEL": "INF 2 3, AT 2 1",
         "DNK": "INF 2 2"},
        owners=dict({k: "RUS" for k in "hamburg munich frankfurt hanover nuremberg".split()}),
        reserve=["USA"], funds=_EUROPE_86_FUNDS, tech={"RUS": "443333", "FRA": "333303", "GBR": "333323", "DEU": "333303"},
        ai={"POL": "BALANCED", "CZE": "BALANCED", "HUN": "TURTLE", "DDR": "BALANCED", "DEU": "BALANCED",
            "FRA": "BALANCED", "GBR": "BALANCED", "NLD": "TURTLE", "BEL": "TURTLE", "DNK": "TURTLE"},
        events=[
            ("eur_rhine", EASY, "DEU", "HELD:RUS:cologne", "MORALE:DEU:-1:4"),
            ("eur_reforger", HARD, "USA", "FROM:9",
             "JOIN:USA:NATO:AGGRESSIVE;SPAWN:USA:HQ:3:1:1:paris;SPAWN:USA:ARM:4:1:4:paris;SPAWN:USA:INF:3:1:2:brussels;SPAWN:USA:SUP:1:1:1:paris;FUNDS:USA:900"),
            ("eur_paris", EASY, "FRA", "HELD:RUS:paris", "MORALE:FRA:-2:6;FUNDS:RUS:500"),
            ("eur_banksy", EASY, "GBR", "HELD:RUS:dover", "SPAWN:GBR:INF:1:1:3:london"),
        ])
mission("cw_red_empire", "cold_war", "EAST", 308, "north_america", 1987, "RUS",
        attack(36, "washington", "new_york"),
        {"PACT": ["RUS", "CUB"], "NATO": ["USA", "CAN"]},
        {"RUS": "HQ 4 1, MAR 4 5, INF 3 8 2, ARM 4 8 2, ART 3 4, ROC 3 3, AA 3 3, SUP 1 4, TRN 2 4, CA 3 3, SS 4 3, CV 3 1",
         "CUB": "INF 2 3, AA 2 1",
         "USA": "HQ 3 1, INF 3 8 2, INF 2 4, ARM 3 5, AT 3 4, ART 3 4, ROC 3 2, AA 3 4, DD 3 3, CV 3 1",
         "CAN": "INF 2 4 2, AT 2 2"},
        owners=dict({k: "RUS" for k in "miami atlanta charleston new_orleans houston halifax".split()}),
        funds={"RUS": 3800, "CUB": 500, "USA": 1600, "CAN": 700}, tech={"RUS": "443433", "USA": "443433"},
        ai={"CUB": "TURTLE", "USA": "TURTLE", "CAN": "TURTLE"},
        events=[
            ("red_school", EASY, "USA", "FROM:4", "SPAWN:USA:MTN:2:1:3:denver"),
            ("red_mexico", EASY, "MEX", "HELD:RUS:dallas", "FUNDS:RUS:400"),
            ("red_guard", HARD, "USA", "FROM:10", "SPAWN:USA:INF:2:2:4:washington;SPAWN:USA:ARM:4:1:3:pittsburgh"),
            ("red_washington", EASY, "USA", "HELD:RUS:washington", "MORALE:USA:-2:5"),
            ("red_won", EASY, "RUS", "WON", ""),
        ])

# ---- 冷戰 · 西方 ----
mission("cw_kinmen_west", "cold_war", "WEST", 311, "kinmen_1949", 1949, "TWN",
        hold(16, "kinmen", "taiwushan"),
        {"EAST": ["CHN"], "WEST": ["TWN"]},
        {"CHN": "HQ 2 1, INF 3 9 2, MAR 2 3, ART 3 4, SUP 1 1, TRN 2 7",
         "TWN": "HQ 2 1, INF 2 6 2, ARM 1 2, ART 2 2, AA 1 1, DD 2 1"},
        ai={"CHN": "AGGRESSIVE"},
        events=[
            ("kin_crossing", EASY, "CHN", "FROM:3", "SPAWN:CHN:INF:3:2:3:@118.31/24.49"),
            ("kin_tide", EASY, "CHN", "FROM:4", "HURT:CHN:TRN:50"),
            ("kin_second", HARD, "CHN", "FROM:8", "SPAWN:CHN:INF:3:2:3:@118.44/24.51"),
            ("kin_knives", EASY, "TWN", "WON", ""),
        ], **_KINMEN)
mission("cw_korea_west", "cold_war", "WEST", 312, "korea_1950", 1950, "USA",
        attack(32, "seoul", "pyongyang"),
        {"EAST": ["PRK"], "WEST": ["USA", "KOR"]},
        {"USA": "HQ 3 1, INF 3 7 2, MAR 3 5, ARM 3 6, ART 3 4, SUP 1 3, TRN 2 3, DD 3 3, CV 3 2",
         "KOR": "INF 2 5 2, ART 1 1",
         "PRK": "HQ 2 1, INF 2 6 2, ARM 2 2 2, AT 2 2, ART 2 2, AA 2 2"},
        owners=dict({k: "PRK" for k in "seoul incheon chuncheon gangneung wonju".split()},
                    busan="USA", fukuoka="USA", daejeon="USA"),
        funds={"USA": 2800, "KOR": 900, "PRK": 700}, tech={"USA": "333323", "PRK": "222102"},
        ai={"PRK": "TURTLE", "KOR": "BALANCED"},
        events=[
            ("kor_inchon", EASY, "USA/macarthur", "FROM:6", "SPAWN:USA:MAR:3:2:3:@126.7/37.35;SPAWN:USA:ARM:3:1:1:@126.7/37.35;MORALE:PRK:-1:3"),
            ("kor_yalu", EASY, "CHN", "FROM:15",
             "JOIN:CHN:EAST:AGGRESSIVE;SPAWN:CHN:INF:2:2:5:dandong;SPAWN:CHN:INF:2:2:2:tonghua;FUNDS:CHN:200"),
            ("kor_chosin", HARD, "CHN", "HELD:USA:hamhung", "SPAWN:CHN:INF:3:2:4:kanggye;HURT:USA:*:10"),
        ])
mission("cw_berlin_wall_west", "cold_war", "WEST", 314, "berlin_1961", 1961, "USA",
        hold(18, "charlottenburg", "tempelhof"),
        _BERLIN_BLOCS,
        {"RUS": "HQ 3 1, ARM 3 3 2, INF 3 4 2, ART 3 2, ROC 2 1, SUP 1 2",
         "DDR": "INF 2 7, ARM 2 2, AT 2 2",
         "USA": "HQ 3 1, INF 3 6 2, ARM 3 3, AT 3 4 2, ART 3 3, AA 2 1", "GBR": "INF 3 4 2, ARM 3 1, AT 3 2",
         "FRA": "INF 3 3 2, AT 2 2"},
        funds={"RUS": 500, "DDR": 300, "USA": 2200, "GBR": 1000, "FRA": 900},
        tech={"RUS": "333303", "USA": "333303"},
        ai={"RUS": "AGGRESSIVE", "DDR": "TURTLE", "GBR": "TURTLE", "FRA": "TURTLE"},
        events=[
            ("wall_night", EASY, "DDR", "FROM:1", "FUNDS:DDR:300"),
            ("wall_airlift", EASY, "USA", "FROM:5", "FUNDS:USA:700;SPAWN:USA:INF:3:2:2:tempelhof;MORALE:USA:1:3"),
            ("wall_hotline", EASY, "USA", "FROM:11", "MORALE:RUS:-1:4;FUNDS:USA:400;FUNDS:GBR:400;FUNDS:FRA:400"),
            ("wall_tunnel", EASY, "DDR", "FROM:8", "HURT:DDR:*:10;SPAWN:USA:INF:2:1:2:kreuzberg"),
            ("wall_guards", HARD, "RUS", "FROM:9", "SPAWN:RUS:ARM:4:2:3:potsdam"),
        ])
mission("cw_moscow", "cold_war", "WEST", 317, "moscow", 1986, "USA",
        attack(38, "moscow", "ryazan", "yaroslavl"),
        {"NATO": ["USA", "DEU", "GBR"], "PACT": ["RUS"]},
        {"USA": "HQ 4 1, ARM 4 8 2, INF 4 7 2, ART 3 4, ROC 3 3, AA 3 3, REC 3 2, SUP 1 4",
         "DEU": "ARM 3 3, INF 3 3 2", "GBR": "ARM 3 2, INF 3 3 2",
         "RUS": "HQ 3 1, INF 3 11 2, ARM 3 4 2, AT 3 5 2, ART 3 5, ROC 3 3, AA 3 5"},
        owners=dict({k: "USA" for k in "smolensk vyazma rzhev velikiye_luki".split()}, bryansk="DEU", orel="DEU",
                    roslavl="GBR"),
        funds={"USA": 2600, "DEU": 800, "GBR": 800, "RUS": 1700}, tech={"USA": "443403", "RUS": "333303"},
        ai={"RUS": "BALANCED", "DEU": "BALANCED", "GBR": "BALANCED"},
        events=[
            ("mos86_plane", EASY, "RUS", "FROM:4", "HURT:RUS:AA:30;MORALE:RUS:-1:2"),
            ("mos86_reserves", EASY, "RUS", "FROM:6", "SPAWN:RUS:ARM:3:2:3:nizhny"),
            ("mos86_metro", HARD, "RUS", "HELD:USA:mozhaisk", "SPAWN:RUS:ARM:4:1:3:moscow;SPAWN:RUS:INF:4:2:2:moscow"),
            ("mos86_won", EASY, "RUS", "WON", ""),
        ])
mission("cw_antarctica", "cold_war", "WEST", 318, "antarctica", 1987, "USA",
        attack(42, "pole", "vostok"),
        {"NATO": ["USA", "GBR"], "PACT": ["RUS"]},
        {"USA": "HQ 4 1, INF 4 7 2, MTN 3 3, ARM 4 6 2, ART 3 3, AA 3 2, REC 3 2, SUP 1 4, TRN 2 2, CV 3 1, DD 3 2",
         "GBR": "INF 3 3 2, MTN 3 2, CA 3 1",
         "RUS": "HQ 3 1, INF 3 10 2, ARM 3 5, AT 3 4, ART 3 3, ROC 3 2, AA 3 4, SS 3 2"},
        funds={"USA": 2800, "GBR": 800, "RUS": 1900}, tech={"USA": "443433", "RUS": "333323"},
        ai={"RUS": "TURTLE", "GBR": "BALANCED"},
        events=[
            ("ant_penguins", EASY, "USA", "FROM:3", "MORALE:USA:1:2"),
            ("ant_base", EASY, "RUS", "FROM:7", "SPAWN:RUS:ARM:4:2:3:vostok;SPAWN:RUS:ROC:4:1:2:vostok;FUNDS:RUS:600"),
            ("ant_night", EASY, "RUS", "FROM:13", "HURT:USA:*:10;HURT:GBR:*:10;HURT:RUS:*:5"),
            ("ant_silos", HARD, "RUS", "HELD:USA:pole", "HURT:USA:ARM:25;SPAWN:RUS:INF:4:2:3:dome_a"),
            ("ant_won", EASY, "USA", "WON", ""),
        ])

# ---- 灰燼戰爭 ----
def ashen(id, order, map, year, player, goal, allies, roster, **extra):
    """灰燼戰爭只有聯合國軍一條路線。蘇聯在這條時間線上沒有解體，國名與國旗照舊。"""
    mission("ash_" + id, "ashen_war", "UN", order, map, year, player, goal,
            {"UN": allies, "LEGION": ["LGN"]}, roster, flags={"RUS": "@su"}, renames=dict(COLD, DEU="nation_deu"),
            **extra)


ashen("middle_east", 401, "middle_east", 1993, "FRA",
      attack(36, "damascus", "baghdad"), ["FRA", "EGY", "GBR"],
      {"FRA": "HQ 4 1, INF 4 6 2, MAR 3 3, ARM 4 5 2, ART 3 3, AA 3 2, SUP 1 3, TRN 2 3, CV 3 1, DD 3 2",
       "EGY": "INF 2 5 2, ARM 2 3, AT 2 2, SUP 1 1", "GBR": "INF 3 2 2, TRN 2 1, DD 3 1",
       "LGN": "HQ 3 1, INF 3 10 2, ARM 3 4, AT 3 3, ART 3 3, ROC 2 1, AA 2 3"},
      owners={"haifa": "FRA"},
      funds={"FRA": 2800, "EGY": 900, "GBR": 700, "LGN": 1300}, tech={"FRA": "443433", "LGN": "333202"},
      ai={"EGY": "BALANCED", "GBR": "TURTLE", "LGN": "TURTLE"},
      events=[
          ("me_rise", EASY, "LGN", "FROM:1", ""),
          ("me_canal", EASY, "EGY", "HELD:FRA:suez", "FUNDS:EGY:300;FUNDS:FRA:300"),
          ("me_saudi", EASY, "SAU", "FROM:9", "JOIN:SAU:UN:AGGRESSIVE;SPAWN:SAU:ARM:3:1:3:dhahran;SPAWN:SAU:INF:2:2:2:hail;FUNDS:SAU:500"),
          ("me_wells", HARD, "LGN", "HELD:FRA:damascus", "HURT:FRA:*:12;SPAWN:LGN:ARM:4:2:3:baghdad"),
          ("me_won", EASY, "FRA", "WON", ""),
      ])
ashen("europe", 402, "europe_1985", 1994, "DEU",
      attack(38, "berlin", "prague", "warsaw"), ["DEU", "FRA", "GBR", "NLD", "BEL", "DNK", "RUS"],
      {"DEU": "HQ 4 1, INF 4 7 2, ARM 4 6 2, AT 3 3, ART 3 4, AA 3 2, SUP 1 3",
       "FRA": "INF 3 4 2, ARM 4 2", "GBR": "INF 3 2 2, ARM 4 1, TRN 2 1", "NLD": "INF 2 2", "BEL": "INF 2 2",
       "DNK": "INF 2 2", "RUS": "INF 3 5 2, ARM 3 3, ART 3 2",
       "LGN": "HQ 4 1, INF 3 16 3, ARM 3 9, AT 3 5, ART 3 5, ROC 3 3, AA 3 4"},
      owners={k: "LGN" for k in ("magdeburg leipzig dresden berlin poznan wroclaw lodz warsaw krakow gdansk "
                                 "prague brno bratislava budapest debrecen minsk").split()},
      funds={"DEU": 2300, "FRA": 1000, "GBR": 900, "NLD": 400, "BEL": 400, "DNK": 400, "RUS": 1000, "LGN": 2300,
             "CHE": 600},
      tech={"DEU": "443403", "LGN": "333303"},
      ai={"FRA": "BALANCED", "GBR": "BALANCED", "NLD": "TURTLE", "BEL": "TURTLE", "DNK": "TURTLE", "RUS": "BALANCED",
          "LGN": "BALANCED"},
      events=[
          ("eu_berlin", EASY, "DEU", "HELD:DEU:berlin", "MORALE:DEU:1:4;FUNDS:DEU:400"),
          ("eu_swiss", EASY, "CHE", "FROM:10", "JOIN:CHE:UN:AGGRESSIVE;SPAWN:CHE:MTN:4:1:4:zurich;FUNDS:CHE:500"),
          ("eu_hidden", HARD, "LGN", "FROM:7", "SPAWN:LGN:INF:4:2:3:@11.6/49.9;SPAWN:LGN:ARM:4:1:3:dresden"),
      ])
ashen("moscow", 403, "moscow", 1994, "RUS",
      hold(22, "moscow"), ["RUS"],
      {"RUS": "HQ 3 1, INF 3 9 3, ARM 3 6 2, AT 3 6 2, ART 3 4 2, ROC 3 2, AA 3 2, SUP 1 2",
       "LGN": "HQ 4 1, INF 4 10 2, ARM 4 8 2, ART 3 5, ROC 3 3, REC 3 2, SUP 1 3"},
      owners=dict({k: "LGN" for k in "smolensk vyazma bryansk velikiye_luki orel rzhev roslavl kaluga".split()}),
      reserve=["USA"], funds={"RUS": 1500, "LGN": 2400}, tech={"RUS": "333303", "LGN": "443303", "USA": "443403"},
      ai={"LGN": "AGGRESSIVE"},
      events=[
          ("mash_plinths", EASY, "RUS", "FROM:4", "SPAWN:RUS:ARM:2:1:4:moscow;MORALE:RUS:1:3"),
          ("mash_tunnel", HARD, "LGN", "FROM:9", "SPAWN:LGN:INF:4:2:3:@37.2/55.6"),
          ("mash_allies", EASY, "USA", "FROM:13",
           "JOIN:USA:UN:AGGRESSIVE;SPAWN:USA:HQ:4:1:1:yaroslavl;SPAWN:USA:ARM:4:2:3:yaroslavl;SPAWN:USA:SUP:1:1:1:yaroslavl;FUNDS:USA:800"),
      ])
ashen("siberia", 404, "siberia", 1995, "RUS",
      attack(48, "chita", "tynda", "yakutsk"), ["RUS", "JPN"],
      {"RUS": "HQ 4 1, INF 3 7 2, MTN 3 4, ARM 3 6 2, ART 3 3, ROC 3 2, AA 2 1, SUP 1 4",
       "JPN": "INF 3 3, ARM 3 1, TRN 2 2, DD 3 2",
       "LGN": "HQ 3 1, INF 3 14 2, MTN 3 3, ARM 3 5, AT 3 4, ART 3 4, AA 2 2"},
      funds={"RUS": 2300, "JPN": 700, "LGN": 1700, "CHN": 700}, tech={"RUS": "333303", "LGN": "333202"},
      ai={"JPN": "BALANCED", "LGN": "TURTLE"},
      events=[
          ("sib_train", EASY, "RUS", "FROM:4", "SPAWN:RUS:ART:4:2:1:irkutsk;SPAWN:RUS:AA:4:1:1:irkutsk;SPAWN:RUS:SUP:1:1:1:irkutsk"),
          ("sib_china", EASY, "CHN", "FROM:8", "JOIN:CHN:UN:AGGRESSIVE;SPAWN:CHN:INF:3:2:4:hailar;SPAWN:CHN:ARM:3:1:2:qiqihar;FUNDS:CHN:600"),
          ("sib_tunguska", EASY, "LGN", "FROM:11", "HURT:LGN:*:8"),
          ("sib_drill", HARD, "LGN", "HELD:RUS:tynda", "SPAWN:LGN:ARM:4:2:3:yakutsk;SPAWN:LGN:MTN:4:1:3:neryungri"),
          ("sib_won", EASY, "RUS", "WON", ""),
      ])
ashen("california", 405, "west_coast", 1995, "USA",
      attack(42, "san_francisco", "los_angeles"), ["USA", "CAN"],
      {"USA": "HQ 4 1, INF 4 8 2, ARM 4 7 2, ART 3 4, ROC 3 2, AA 3 2, REC 3 2, SUP 1 4, CV 4 1, DD 3 2",
       "CAN": "INF 3 3 2, ARM 3 1",
       "LGN": "HQ 4 1, INF 3 13 2, ARM 4 6, AT 3 5, ART 3 4, ROC 3 2, AA 3 4, SS 3 2, CA 3 1"},
      owners=dict({k: "LGN" for k in ("san_francisco sacramento fresno los_angeles san_diego las_vegas ensenada "
                                      "reno medford").split()}, vancouver="CAN", victoria="CAN"),
      funds={"USA": 2600, "CAN": 700, "LGN": 2200}, tech={"USA": "443433", "LGN": "443323"},
      ai={"CAN": "BALANCED", "LGN": "BALANCED"},
      events=[
          ("na_desert", EASY, "USA", "FROM:7", "SPAWN:USA:ARM:5:1:2:@-115.8/38.2"),
          ("na_quake", EASY, "USA", "FROM:12", "HURT:LGN:*:10;HURT:USA:*:5"),
          ("na_hollywood", EASY, "USA", "HELD:USA:los_angeles", "MORALE:USA:1:4"),
          ("na_dam", HARD, "LGN", "HELD:USA:las_vegas", "HURT:USA:*:10;SPAWN:LGN:ARM:4:2:3:los_angeles"),
      ])
ashen("greenland", 406, "greenland", 1996, "USA",
      attack(44, "nuuk", "thule"), ["USA", "CAN"],
      {"USA": "HQ 4 1, MAR 4 7, MTN 4 4, INF 4 3 2, ARM 4 3, AA 3 1, SUP 1 2, TRN 3 7, CV 4 2, BB 3 1, CA 3 2, DD 3 4",
       "CAN": "MTN 3 3, INF 3 2, TRN 2 2, DD 3 2",
       "LGN": "HQ 3 1, INF 3 9 2, MTN 3 3, AT 3 2, ART 3 3, AA 3 3, SS 4 4, DD 3 2"},
      reserve=["DNK"],
      funds={"USA": 2600, "CAN": 800, "LGN": 1500}, tech={"USA": "443443", "LGN": "333332"},
      ai={"CAN": "BALANCED", "LGN": "TURTLE"},
      events=[
          ("gr_whisky", EASY, "CAN", "FROM:4", "JOIN:DNK:UN:AGGRESSIVE;SPAWN:DNK:MTN:4:1:3:@-24.0/71.3;SPAWN:DNK:SUP:1:1:1:@-24.0/71.3;FUNDS:DNK:300"),
          ("gr_century", EASY, "USA", "HELD:USA:camp_century", "FUNDS:USA:500;MORALE:LGN:-1:4"),
          ("gr_wolfpack", HARD, "LGN", "FROM:6", "SPAWN:LGN:SS:4:1:3:@-40.0/60.5"),
          ("gr_won", EASY, "USA", "WON", ""),
      ])
ashen("south_america", 407, "south_america", 1996, "BRA",
      attack(50, "manaus", "bogota", "caracas"), ["BRA", "ARG", "USA", "FRA", "CHL"],
      {"BRA": "HQ 4 1, INF 3 8 2, MTN 3 4, MAR 3 3, ARM 3 5 2, ART 3 4, AA 3 2, SUP 1 4, TRN 2 3, DD 3 2",
       "ARG": "INF 3 3 2, ARM 3 2", "CHL": "MTN 3 3", "USA": "MAR 4 2, TRN 2 2, CV 4 1, DD 3 1", "FRA": "INF 4 1 2",
       "LGN": "HQ 5 1, INF 4 14 2, MTN 3 5, ARM 4 6, AT 3 4, ART 3 5, ROC 3 2, AA 3 4"},
      funds={"BRA": 2400, "ARG": 800, "CHL": 500, "USA": 1000, "FRA": 400, "LGN": 2200},
      tech={"BRA": "333323", "LGN": "443303"},
      ai={"ARG": "BALANCED", "CHL": "BALANCED", "USA": "AGGRESSIVE", "FRA": "TURTLE", "LGN": "TURTLE"},
      events=[
          ("sa_match", EASY, "BRA", "FROM:5", "MORALE:BRA:1:3;MORALE:ARG:1:3"),
          ("sa_river", EASY, "BRA", "HELD:BRA:belem", "SPAWN:BRA:MTN:3:1:3:belem;FUNDS:BRA:300"),
          ("sa_opera", EASY, "LGN", "HELD:BRA:manaus", "MORALE:LGN:-2:5"),
          ("sa_guard", HARD, "LGN", "FROM:12", "SPAWN:LGN:ARM:5:2:3:manaus;SPAWN:LGN:INF:5:2:2:bogota"),
          ("sa_won", EASY, "LGN", "WON", ""),
      ])
ashen("antarctica", 408, "antarctica", 1997, "USA",
      attack(46, "pole", "vostok"), ["USA", "GBR", "RUS"],
      {"USA": "HQ 5 1, INF 4 8 2, MTN 4 3, ARM 4 6 2, ART 4 3, ROC 3 2, AA 3 2, SUP 1 4, TRN 2 2, CV 4 1, DD 3 2",
       "GBR": "INF 4 3 2, MTN 4 2, CA 3 1", "RUS": "HQ 4 1, INF 4 5 2, ARM 4 3, ART 3 2, SUP 1 1",
       "LGN": "HQ 5 1, INF 4 11 2, ARM 4 7, AT 4 5, ART 4 4, ROC 4 4, AA 4 4"},
      owners={k: "LGN" for k in "pole vostok dome_a dome_c vinson russkaya dumont casey".split()},
      funds={"USA": 2800, "GBR": 900, "RUS": 1200, "LGN": 2400}, tech={"USA": "443433", "RUS": "443403", "LGN": "443303"},
      ai={"GBR": "BALANCED", "RUS": "BALANCED", "LGN": "TURTLE"},
      events=[
          ("af_door", EASY, "LGN", "FROM:1", ""),
          ("af_lights", EASY, "LGN", "FROM:9", "SPAWN:LGN:ARM:5:2:2:vostok;HURT:RUS:*:10"),
          ("af_penguins", EASY, "USA", "HELD:USA:siple&FROM:4", "FUNDS:USA:200"),
          ("af_betrayal", EASY, "RUS", "WON",
           "JOIN:RUS:EAST:AGGRESSIVE;SPAWN:RUS:ARM:4:2:3:mirny_station;SPAWN:RUS:INF:4:2:2:davis;FUNDS:RUS:900;"
           "GOAL:CAPTURE_PROVINCES:mirny_station,molodyozhnaya;EXTEND:22"),
          ("af_won", EASY, "USA", "WON", ""),
      ])


# ----------------------------------------------------------------------
# 展開成 genworld 吃的格式。
# ----------------------------------------------------------------------
def _roster(text):
    out = []
    for entry in text.split(","):
        kind, *numbers = entry.split()
        out.append((KINDS[kind],) + tuple(int(n) for n in numbers))
    return out


def expand(spec, theatre):
    """把緊湊的關卡展開成 scenarios.py 那種逐欄的字典。"""
    owners = {}
    for row in theatre["cities"]:
        key = row[0]
        code = spec.get("owners", {}).get(key[len("prov_"):], row[4])
        owners.setdefault(code, []).append(key)
    unknown = set(spec.get("owners", {})) - {row[0][len("prov_"):] for row in theatre["cities"]}
    if unknown:
        raise SystemExit("%s：owners 裡的城不在圖上：%s" % (spec["id"], "、".join(sorted(unknown))))

    sides = [code for members in spec["blocs"].values() for code in members]
    landless = [code for code in sides if code not in owners]
    if landless:
        raise SystemExit("%s：這些參戰國在圖上沒有城：%s" % (spec["id"], "、".join(landless)))
    out = {k: v for k, v in spec.items() if k not in ("owners", "capture", "hold")}
    out["forces"] = {code: owners[code] for code in sides}
    # 旁觀國的城照地圖上的主人補（genworld 用 overrides 找主人）。
    out["merge"] = {}
    out["overrides"] = {key: code for code, keys in owners.items() for key in keys}
    out["roster"] = {code: _roster(text) for code, text in spec["roster"].items()}
    out["tech"] = {code: [int(c) for c in digits] for code, digits in spec.get("tech", {}).items()}
    out.setdefault("renames", WW2 if spec["year"] < 1947 else COLD)
    if "capture" in spec:
        out["objectives"] = [("CAPTURE_PROVINCES", ["prov_" + c for c in spec["capture"]])]
    else:
        cities, turn = spec["hold"]
        out["objectives"] = [("HOLD_PROVINCES", ["prov_" + c for c in cities], turn)]
    return out
