# SPDX-FileCopyrightText: 2026 AcideFluorhydrique
# SPDX-License-Identifier: GPL-3.0-or-later
"""
戰役關卡的定義。

戰役分成四章：二戰歐洲、二戰太平洋、冷戰各有兩條陣營路線，灰燼戰爭只有聯合國軍一條。
第四章與其他劇情關卡在 campaign_story.py，每一關的劇情事件也在那裡。
同一場仗常常兩邊都能打 —— 兵力與地圖沿用，玩家、目標與星等換掉。

用真實國家而不是抽象番號，是因為識別
本來就該由旗幟承擔 —— 一張地圖上十幾個勢力，光靠顏色分不出誰是誰，
而「🇩🇪 對 🇵🇱」不需要任何說明就看得懂。

陣營就是原版的那兩邊：二戰是軸心對盟國，冷戰的代理人戰爭是西方對東方，
1985 年是北約對華約。交戰關係由陣營推導，不逐對手寫 —— 手寫的版本
遲早會出現「德國對法國宣戰但忘了對比利時宣戰」這種漏。

每一關都挑一件事來教，並且盡量讓史實本身就是那件事的最佳範例：
1939 波蘭是寡不敵眾的縱深防禦，1940 法國是裝甲突破，1942 南洋是航艦與
兩棲，1956 蘇伊士是空降加防空，1968 印度支那是拿防空吃制空。

中立國照史實擺進去（瑞士、瑞典、西班牙、土耳其、奧地利，以及各戰區邊上的旁觀國）：
它們有城市、有守軍、不宣戰，但擋在路上 —— 繞過去還是打過去是玩家的選擇。
"""


import copy

import campaign_story
import places
import theatres

# 虛構陣營。目前是空的：每一關都用真實國家，識別交給國旗。
# 這張表留著是因為 genworld 的解析路徑走它 —— 將來若要做純教學關，
# 在這裡補一筆就行，不必再改產生器。
#
# 代碼 → (English, 正體, 简体, 顏色, 開局資金, AI 性格)
FACTIONS = {}

NATO_85 = ["DEU", "FRA", "GBR", "NLD", "BEL", "DNK"]
PACT_85 = ["RUS", "POL", "CZE", "HUN", "DDR"]

CAMPAIGN = [
    # ------------------------------------------------------------------
    # 第一章：二戰。
    # ------------------------------------------------------------------
    {
        # 教「守」：兵力永遠不夠，所以要靠地形、築壕與撤退換時間。
        #
        # 用自己的戰區地圖（theatres.POLAND_1939）：只有波蘭與它四周的德國，
        # 沒有法國、蘇聯與瑞典。德軍照史實從三面來 —— 西邊的波美拉尼亞與
        # 西里西亞、北邊的東普魯士、南邊的摩拉維亞。
        "id": "campaign_ww2_01_poland",
        "chapter": "ww2_europe",
        "route": "ALLIES",
        "order": 111,
        "map": "poland_1939",
        # 戰區的城市已經是開戰當天的歸屬，不需要世界地圖的合併與例外規則。
        "merge": {},
        "overrides": {},
        "year": 1939,
        "player": "POL",
        "turn_limit": 25,
        # 守城關卡的勝利正好發生在守住的那一回合，所以三星門檻不能早於它。
        "stars": (20, 23),
        "forces": {
            "POL": ["prov_warsaw", "prov_krakow", "prov_lodz", "prov_poznan", "prov_lwow",
                    "prov_wilno", "prov_lublin", "prov_brest_litovsk", "prov_bialystok",
                    "prov_katowice", "prov_bydgoszcz", "prov_radom", "prov_przemysl",
                    "prov_grodno"],
            "DEU": ["prov_berlin", "prov_breslau", "prov_stettin", "prov_konigsberg",
                    "prov_dresden", "prov_frankfurt_oder", "prov_oppeln", "prov_allenstein",
                    "prov_schneidemuhl", "prov_stolp", "prov_danzig", "prov_prague",
                    "prov_brno", "prov_ostrava"],
        },
        "blocs": {"AXIS": ["DEU"], "ALLIES": ["POL"]},
        # 波蘭照史實是寡不敵眾，但要撐得住二十回合：多半以兩編制出場，有一個司令部。
        # 軸心路線的波蘭比較弱（見下面的 flipped）。
        "funds": {"POL": 1200, "DEU": 1800},
        "ai": {"DEU": "AGGRESSIVE"},
        "tech": {"DEU": [3, 3, 2, 1, 0, 2], "POL": [1, 1, 1, 0, 0, 1]},
        "roster": {
            "POL": [("HEADQUARTERS", 1, 1),
                    ("INFANTRY", 2, 8, 2), ("INFANTRY", 1, 5),
                    ("ANTI_TANK", 2, 4, 2), ("ARTILLERY", 2, 3, 2),
                    ("RECON", 1, 2), ("ANTI_AIR", 1, 1)],
            "DEU": [("HEADQUARTERS", 1, 1),
                    ("ARMOUR", 2, 7), ("INFANTRY", 2, 10), ("ARTILLERY", 1, 4),
                    ("RECON", 1, 3), ("SUPPLY_TRUCK", 1, 2),
                    # 開戰第一炮是停在但澤的舊戰艦打的。
                    ("CRUISER", 1, 1)],
        },
        "objectives": [("HOLD_PROVINCES", ["prov_warsaw"], 20)],
    },
    {
        # 教「攻」：裝甲突破加突擊連鎖，一回合打穿一條線。
        #
        # 戰區地圖（theatres.FRANCE_1940）：法國、低地國、萊茵蘭與英格蘭南部。
        # 波蘭、蘇聯、北歐都不在圖上 —— 這場仗跟它們無關。
        "id": "campaign_ww2_02_france",
        "chapter": "ww2_europe",
        "route": "AXIS",
        "order": 103,
        "map": "france_1940",
        "merge": {},
        "overrides": {},
        "year": 1940,
        "player": "DEU",
        "turn_limit": 30,
        "stars": (16, 22),
        "forces": {
            "DEU": ["prov_cologne", "prov_essen", "prov_frankfurt", "prov_stuttgart",
                    "prov_aachen", "prov_koblenz", "prov_saarbrucken", "prov_munster",
                    "prov_bremen", "prov_hamburg", "prov_hanover", "prov_freiburg"],
            "FRA": ["prov_paris", "prov_lyon", "prov_marseille", "prov_bordeaux", "prov_lille",
                    "prov_strasbourg", "prov_metz", "prov_reims", "prov_sedan", "prov_dunkirk",
                    "prov_amiens", "prov_le_havre", "prov_cherbourg", "prov_brest",
                    "prov_nantes", "prov_orleans", "prov_dijon", "prov_toulouse",
                    "prov_limoges", "prov_clermont", "prov_perpignan"],
            "GBR": ["prov_london", "prov_dover", "prov_southampton", "prov_bristol",
                    "prov_plymouth", "prov_birmingham", "prov_norwich", "prov_cardiff"],
            "BEL": ["prov_brussels", "prov_antwerp", "prov_liege"],
            "NLD": ["prov_amsterdam", "prov_rotterdam", "prov_groningen", "prov_eindhoven"],
            "LUX": ["prov_luxembourg"],
            "CHE": ["prov_zurich", "prov_bern", "prov_geneva"],
        },
        "blocs": {"AXIS": ["DEU"], "ALLIES": ["FRA", "GBR", "BEL", "NLD", "LUX"]},
        "funds": {"DEU": 1800, "FRA": 1400, "GBR": 1000, "BEL": 500, "NLD": 500,
                  "LUX": 150, "CHE": 500},
        "ai": {"FRA": "TURTLE", "GBR": "BALANCED", "CHE": "TURTLE"},
        "tech": {"DEU": [3, 3, 2, 1, 0, 2], "FRA": [2, 1, 2, 0, 0, 1]},
        "roster": {
            "DEU": [("HEADQUARTERS", 1, 1),
                    ("ARMOUR", 3, 7), ("INFANTRY", 2, 10), ("ARTILLERY", 2, 3),
                    ("RECON", 2, 3), ("SUPPLY_TRUCK", 1, 3)],
            "FRA": [("HEADQUARTERS", 1, 1),
                    ("INFANTRY", 2, 12), ("ANTI_TANK", 2, 5), ("ARTILLERY", 2, 4),
                    ("ARMOUR", 1, 4), ("ANTI_AIR", 1, 1)],
            "GBR": [("INFANTRY", 2, 5), ("ARMOUR", 1, 1), ("TRANSPORT_SHIP", 1, 2),
                    ("DESTROYER", 2, 2), ("CRUISER", 2, 1)],
            "BEL": [("INFANTRY", 1, 4), ("ANTI_TANK", 1, 2)],
            "NLD": [("INFANTRY", 1, 4), ("ANTI_AIR", 1, 1)],
            "LUX": [("INFANTRY", 1, 1)],
            "CHE": [("MOUNTAIN_INFANTRY", 2, 3), ("ANTI_AIR", 1, 1)],
        },
        "objectives": [("CAPTURE_PROVINCES", ["prov_paris", "prov_brussels"])],
    },
    {
        # 教「補給」：沙漠上沒有掩蔽，也沒有中途補給，距離才是敵人。
        #
        # 用自己的戰區地圖（theatres.DESERT_1942）：突尼斯到尼羅河，加上馬爾他、
        # 西西里、克里特與伯羅奔尼撒。班加西和蘇爾特之間故意不放城，補給要自己帶。
        # 城比舊的北非地圖多，編制沒有加大，原有的部隊只是散到這些城上。
        "id": "campaign_ww2_03_desert",
        "chapter": "ww2_europe",
        "route": "ALLIES",
        "order": 115,
        "map": "desert_1942",
        "year": 1942,
        "player": "GBR",
        "turn_limit": 35,
        "stars": (20, 28),
        "forces": {
            "GBR": ["prov_el_alamein", "prov_mersa_matruh", "prov_alexandria",
                    "prov_valletta", "prov_cairo", "prov_port_said"],
            "ITA": ["prov_tripoli", "prov_misrata", "prov_sirte", "prov_gabes",
                    "prov_syracuse", "prov_kalamata"],
            "DEU": ["prov_tobruk", "prov_benghazi", "prov_tunis", "prov_bizerte",
                    "prov_chania"],
            "TUR": ["prov_antalya"],
        },
        "blocs": {"AXIS": ["ITA", "DEU"], "ALLIES": ["GBR"]},
        "merge": {},
        "overrides": {},
        "funds": {"GBR": 1300, "ITA": 800, "DEU": 1000, "TUR": 500},
        "ai": {"DEU": "AGGRESSIVE", "ITA": "BALANCED", "TUR": "TURTLE"},
        "roster": {
            "GBR": [("INFANTRY", 2, 4), ("ARMOUR", 2, 3), ("SUPPLY_TRUCK", 1, 3),
                    ("ARTILLERY", 2, 2), ("RECON", 2, 2), ("DESTROYER", 2, 1)],
            "ITA": [("INFANTRY", 2, 4), ("ANTI_TANK", 2, 2), ("ARTILLERY", 1, 2)],
            "DEU": [("ARMOUR", 3, 3), ("ANTI_TANK", 2, 2), ("RECON", 2, 1),
                    ("SUPPLY_TRUCK", 1, 1)],
            "TUR": [("INFANTRY", 1, 2)],
        },
        "objectives": [("CAPTURE_PROVINCES", ["prov_tripoli", "prov_tunis"])],
    },
    {
        # 教「海空」：這裡沒有一個目標走得到，制空與航艦決定登陸能不能成立。
        #
        # 用自己的戰區地圖（theatres.SOUTH_SEAS_1942）。日本的六支陸軍對上六座
        # 出發港：臺灣、河內、西貢、海口、廣州。泰國中立，不在軸心裡。
        "id": "campaign_ww2_04_south_seas",
        "chapter": "ww2_pacific",
        "route": "AXIS",
        "order": 203,
        "map": "south_seas_1942",
        "year": 1942,
        "player": "JPN",
        "turn_limit": 40,
        "stars": (22, 30),
        "forces": {
            "JPN": ["prov_taipei", "prov_kaohsiung", "prov_hanoi", "prov_saigon",
                    "prov_haikou", "prov_guangzhou"],
            "USA": ["prov_manila", "prov_cebu", "prov_davao"],
            "GBR": ["prov_singapore", "prov_kuala_lumpur", "prov_penang",
                    "prov_hong_kong", "prov_yangon", "prov_mandalay"],
            "NLD": ["prov_jakarta", "prov_surabaya", "prov_medan"],
            "THA": ["prov_bangkok", "prov_chiang_mai"],
        },
        "blocs": {"AXIS": ["JPN"], "ALLIES": ["USA", "GBR", "NLD"]},
        "merge": {},
        "overrides": {},
        "funds": {"JPN": 1700, "USA": 1100, "GBR": 1100, "NLD": 600, "THA": 500},
        "ai": {"USA": "BALANCED", "GBR": "TURTLE", "NLD": "TURTLE", "THA": "TURTLE"},
        "tech": {"JPN": [2, 1, 3, 3, 0, 2]},
        "roster": {
            "JPN": [("CARRIER", 3, 2), ("TRANSPORT_SHIP", 2, 3), ("MARINE", 2, 4), ("DESTROYER", 2, 2),
                    ("CRUISER", 2, 1), ("INFANTRY", 2, 2)],
            "USA": [("INFANTRY", 2, 3), ("ANTI_AIR", 2, 2), ("SUBMARINE", 2, 2),
                    ("DESTROYER", 2, 1)],
            "GBR": [("INFANTRY", 2, 4), ("BATTLESHIP", 2, 1), ("DESTROYER", 2, 2),
                    ("ANTI_AIR", 1, 2)],
            "NLD": [("INFANTRY", 1, 3), ("DESTROYER", 1, 1), ("SUBMARINE", 1, 1)],
            "THA": [("INFANTRY", 1, 2)],
        },
        "objectives": [("CAPTURE_PROVINCES", ["prov_singapore", "prov_manila"])],
    },
    {
        # 教「反攻」：兵力終於夠了，但對手的品質更高 —— 用數量換包圍。
        #
        # 用自己的戰區地圖（theatres.EAST_FRONT_1943），快照是 1943 年 7 月 5 日。
        # 基輔與哈爾科夫開局在德國手上。芬蘭、羅馬尼亞、匈牙利各補一支守城步兵，
        # 跟城數一樣多，不增加打擊兵力；它們固守，勝利條件仍然只看那兩座城。
        "id": "campaign_ww2_05_east_front",
        "chapter": "ww2_europe",
        "route": "ALLIES",
        "order": 116,
        "map": "east_front_1943",
        "year": 1943,
        "player": "RUS",
        "turn_limit": 30,
        "stars": (17, 23),
        "forces": {
            "RUS": ["prov_kursk", "prov_voronezh", "prov_rostov", "prov_tula",
                    "prov_moscow", "prov_petersburg", "prov_volgograd", "prov_nizhny"],
            "DEU": ["prov_kharkiv", "prov_orel", "prov_smolensk", "prov_kyiv",
                    "prov_dnipro", "prov_minsk", "prov_riga", "prov_odesa",
                    "prov_warsaw", "prov_krakow"],
            "FIN": ["prov_helsinki", "prov_turku"],
            "ROU": ["prov_bucharest", "prov_constanta"],
            "HUN": ["prov_budapest"],
        },
        "blocs": {"AXIS": ["DEU", "FIN", "ROU", "HUN"], "ALLIES": ["RUS"]},
        "merge": {},
        "overrides": {},
        "funds": {"RUS": 1800, "DEU": 1600, "FIN": 400, "ROU": 400, "HUN": 300},
        "ai": {"DEU": "OPPORTUNIST", "FIN": "TURTLE", "ROU": "TURTLE", "HUN": "TURTLE"},
        "tech": {"RUS": [2, 2, 1, 0, 0, 2], "DEU": [3, 3, 2, 1, 0, 2]},
        "roster": {
            "RUS": [("INFANTRY", 2, 6), ("ARMOUR", 2, 4), ("ARTILLERY", 2, 3),
                    ("ROCKET", 2, 2), ("ANTI_TANK", 2, 2), ("SUPPLY_TRUCK", 1, 2),
                    ("HEADQUARTERS", 1, 1)],
            "DEU": [("ARMOUR", 3, 4), ("INFANTRY", 3, 4), ("ANTI_TANK", 3, 2),
                    ("ARTILLERY", 2, 2)],
            "FIN": [("INFANTRY", 1, 2)],
            "ROU": [("INFANTRY", 1, 2)],
            "HUN": [("INFANTRY", 1, 1)],
        },
        "objectives": [("CAPTURE_PROVINCES", ["prov_kyiv", "prov_kharkiv"])],
    },

    # ------------------------------------------------------------------
    # 第二章：冷戰。
    # ------------------------------------------------------------------
    {
        # 教「防空」：對手從天上來，地面守得再好也沒用。
        #
        # 用自己的戰區地圖（theatres.SUEZ_1956）。法國從阿爾及利亞出海，以色列
        # 從西奈打過來。西西里、克里特、馬爾他、塞浦路斯、安塔利亞與貝魯特在圖上，
        # 但這一仗沒有它們，只留一支守軍。
        "id": "campaign_cw_01_suez",
        "chapter": "cold_war",
        "route": "EAST",
        "order": 303,
        "map": "suez_1956",
        "year": 1956,
        "player": "EGY",
        "turn_limit": 30,
        "stars": (25, 28),
        "forces": {
            "EGY": ["prov_el_arish", "prov_ismailia", "prov_suez", "prov_port_said",
                    "prov_alexandria", "prov_cairo"],
            # 1956 年摩洛哥與突尼西亞已經獨立。三支海軍陸戰隊對上三座阿爾及利亞的港。
            "FRA": ["prov_algiers", "prov_oran", "prov_annaba"],
            "ISR": ["prov_beersheba", "prov_tel_aviv", "prov_haifa", "prov_jerusalem"],
        },
        "blocs": {"WEST": ["FRA", "ISR"], "EAST": ["EGY"]},
        "merge": {},
        "overrides": {},
        "renames": places.COLD_WAR_RENAMES,
        "funds": {"EGY": 1100, "FRA": 1400, "ISR": 900},
        "ai": {"FRA": "AGGRESSIVE", "ISR": "AGGRESSIVE"},
        "tech": {"FRA": [2, 2, 3, 2, 0, 2], "EGY": [1, 1, 1, 3, 0, 1]},
        "roster": {
            "EGY": [("INFANTRY", 2, 5), ("ANTI_AIR", 2, 3), ("ARMOUR", 2, 2),
                    ("ARTILLERY", 2, 2), ("ANTI_TANK", 2, 2)],
            "FRA": [("MARINE", 3, 3), ("TRANSPORT_SHIP", 2, 2), ("CRUISER", 2, 1)],
            "ISR": [("ARMOUR", 3, 3), ("INFANTRY", 2, 3), ("RECON", 2, 2)],
        },
        "objectives": [("HOLD_PROVINCES", ["prov_cairo", "prov_alexandria"], 25)],
    },
    {
        # 教「不對稱」：對手每一項數據都比你好，但他的補給線比你長。
        #
        # 用自己的戰區地圖（theatres.INDOCHINA_1968）。海岸與湄公河有能走車的
        # 平原，長山是山地。寮國卡在中間，不參戰，只有守軍。
        "id": "campaign_cw_02_indochina",
        "chapter": "cold_war",
        "route": "EAST",
        "order": 305,
        "map": "indochina_1968",
        "year": 1968,
        "player": "VNM",
        "turn_limit": 45,
        "stars": (26, 36),
        "forces": {
            "VNM": ["prov_vinh", "prov_thanh_hoa", "prov_nam_dinh", "prov_haiphong",
                    "prov_hanoi", "prov_viet_tri", "prov_tchepone", "prov_memot"],
            # 南方不另立一國：國旗只用現有的，北邊已經掛著今天的越南國旗，所以南方的城與部隊都算在美國名下。
            "USA": ["prov_saigon", "prov_bien_hoa", "prov_nha_trang", "prov_da_nang", "prov_vung_tau",
                    "prov_can_tho", "prov_hue", "prov_pleiku"],
            "THA": ["prov_bangkok", "prov_chiang_mai", "prov_udon_thani", "prov_ubon"],
            "KHM": ["prov_phnom_penh", "prov_siem_reap", "prov_stung_treng"],
        },
        # 泰國借出了空軍基地，但北越從沒打進泰國：這裡讓它中立，仗就留在越南打。
        "blocs": {"WEST": ["USA"], "EAST": ["VNM"]},
        "merge": {},
        "overrides": {},
        "renames": places.COLD_WAR_RENAMES,
        "funds": {"VNM": 1200, "USA": 2000, "THA": 600, "KHM": 400},
        "ai": {"USA": "BALANCED", "THA": "TURTLE", "KHM": "TURTLE"},
        "tech": {"USA": [3, 3, 3, 2, 0, 3], "VNM": [3, 1, 2, 3, 0, 2]},
        "roster": {
            "VNM": [("INFANTRY", 3, 5), ("ANTI_AIR", 3, 2), ("ARTILLERY", 2, 2),
                    ("ANTI_TANK", 2, 1), ("SUPPLY_TRUCK", 1, 2),
                    ("MOUNTAIN_INFANTRY", 3, 5)],
            "USA": [("ARMOUR", 3, 2), ("INFANTRY", 3, 2), ("MOUNTAIN_INFANTRY", 3, 2), ("CARRIER", 3, 1),
                    ("DESTROYER", 2, 2), ("HEADQUARTERS", 2, 1),
                    ("INFANTRY", 1, 5), ("ARMOUR", 1, 1), ("ARTILLERY", 1, 1)],
            "THA": [("INFANTRY", 1, 3)],
            "KHM": [("INFANTRY", 1, 3)],
        },
        # 南方的游擊隊開局就在敵後：古芝、鐵三角、西原，外加胡志明小徑南端的補給站。
        "placed": [("VNM", "INFANTRY", 3, 1, 2, 106.18, 11.83), ("VNM", "ANTI_AIR", 2, 1, 1, 106.0, 12.1),
                   ("VNM", "INFANTRY", 2, 2, 1, 106.3, 11.5), ("VNM", "SUPPLY_TRUCK", 1, 1, 1, 106.4, 11.9),
                   ("VNM", "INFANTRY", 2, 1, 1, 105.6, 10.2), ("VNM", "MOUNTAIN_INFANTRY", 2, 2, 1, 107.7, 14.7),
                   ("VNM", "INFANTRY", 1, 1, 1, 108.6, 14.9)],
        "fleet": {"USA": {"CARRIER": (109.4, 15.9), "*": (108.6, 16.7)}},
        "objectives": [("CAPTURE_PROVINCES", ["prov_saigon"])],
    },
    {
        # 教「聯軍」：手上有六個國家，但只有一個能建軍 —— 學會用盟友換時間。
        #
        # 用自己的戰區地圖（theatres.EUROPE_1985）。城比舊的歐洲地圖多，編制
        # 沒有加大：多出來的城只是把原有的部隊放到前線。米蘭與奧斯陸在圖邊上，
        # 不屬於北約。柏林在東德。
        "id": "campaign_cw_03_central_front",
        "chapter": "cold_war",
        "route": "WEST",
        "order": 316,
        "map": "europe_1985",
        "year": 1985,
        "player": "DEU",
        "turn_limit": 35,
        "stars": (30, 33),
        "forces": {
            "DEU": ["prov_hamburg", "prov_munich", "prov_cologne", "prov_frankfurt",
                    "prov_essen", "prov_hanover", "prov_bremen", "prov_stuttgart",
                    "prov_nuremberg"],
            "FRA": ["prov_strasbourg", "prov_paris", "prov_lyon"],
            "GBR": ["prov_london", "prov_dover"],
            "NLD": ["prov_amsterdam", "prov_rotterdam"],
            "BEL": ["prov_liege", "prov_brussels"],
            "DNK": ["prov_copenhagen", "prov_aarhus"],
            "RUS": ["prov_minsk", "prov_smolensk", "prov_moscow", "prov_petersburg"],
            "POL": ["prov_poznan", "prov_wroclaw", "prov_lodz", "prov_warsaw",
                    "prov_krakow", "prov_gdansk"],
            "CZE": ["prov_prague", "prov_brno", "prov_bratislava"],
            "HUN": ["prov_budapest", "prov_debrecen"],
            "DDR": ["prov_magdeburg", "prov_leipzig", "prov_dresden", "prov_berlin"],
            "CHE": ["prov_zurich", "prov_bern", "prov_geneva"],
            "AUT": ["prov_vienna"],
            "SWE": ["prov_stockholm", "prov_gothenburg"],
        },
        "blocs": {"NATO": NATO_85, "PACT": PACT_85},
        "merge": {},
        "overrides": {},
        "renames": places.COLD_WAR_RENAMES,
        "funds": {"DEU": 1600, "FRA": 1200, "GBR": 1200, "NLD": 500, "BEL": 500,
                  "DNK": 500, "DDR": 600, "RUS": 2200, "POL": 800, "CZE": 600, "HUN": 500,
                  "CHE": 500, "AUT": 400, "SWE": 500},
        "ai": {"RUS": "AGGRESSIVE", "POL": "AGGRESSIVE", "CZE": "BALANCED",
               "HUN": "BALANCED", "DDR": "BALANCED", "FRA": "BALANCED", "GBR": "BALANCED",
               "CHE": "TURTLE", "AUT": "TURTLE", "SWE": "TURTLE"},
        "tech": {"RUS": [3, 3, 3, 2, 0, 3], "DEU": [3, 2, 3, 3, 0, 3]},
        "roster": {
            "DEU": [("ANTI_TANK", 3, 4), ("ARMOUR", 3, 3), ("INFANTRY", 3, 3),
                    ("ARTILLERY", 3, 2), ("ANTI_AIR", 3, 2), ("HEADQUARTERS", 2, 1)],
            "FRA": [("ARMOUR", 3, 2), ("ARTILLERY", 3, 1)],
            "GBR": [("ARMOUR", 3, 2), ("DESTROYER", 3, 1)],
            "NLD": [("INFANTRY", 2, 2)],
            "BEL": [("INFANTRY", 2, 2)],
            "DNK": [("INFANTRY", 2, 1), ("ANTI_AIR", 2, 1)],
            "RUS": [("ARMOUR", 3, 6), ("INFANTRY", 3, 4), ("ROCKET", 3, 3),
                    ("ANTI_AIR", 3, 2), ("SUPPLY_TRUCK", 2, 2)],
            "POL": [("ARMOUR", 2, 3), ("INFANTRY", 2, 3)],
            "CZE": [("INFANTRY", 2, 2), ("ARTILLERY", 2, 1)],
            "HUN": [("INFANTRY", 2, 2)],
            "DDR": [("ARMOUR", 2, 2), ("INFANTRY", 2, 2)],
            "CHE": [("MOUNTAIN_INFANTRY", 3, 2), ("ANTI_AIR", 2, 1)],
            "AUT": [("INFANTRY", 2, 1)],
            "SWE": [("INFANTRY", 2, 2)],
        },
        "objectives": [("HOLD_PROVINCES", ["prov_hamburg", "prov_munich", "prov_cologne"], 30)],
    },
]


# ----------------------------------------------------------------------
# 1944 菲律賓：太平洋這一章原本每條路線只有一關。
# ----------------------------------------------------------------------
PHILIPPINES = {
    # 教「跳島」：不必把每一座島都拿下，拿下切斷敵人航線的那幾座，其餘的會自己餓死。
    #
    # 用自己的戰區地圖（theatres.PHILIPPINES_1944）。美軍 1944 年 10 月的跳板是
    # 荷蘭迪亞、摩羅泰與莫士比港，三支海軍陸戰隊各佔一座。望加錫是日軍的。
    "id": "campaign_ww2_06_philippines",
    "chapter": "ww2_pacific",
    "route": "ALLIES",
    "order": 215,
    "map": "philippines_1944",
    "year": 1944,
    "player": "USA",
    "turn_limit": 30,
    "stars": (17, 23),
    "forces": {
        "USA": ["prov_hollandia", "prov_morotai", "prov_port_moresby"],
        "JPN": ["prov_manila", "prov_cebu", "prov_tacloban", "prov_davao",
                "prov_zamboanga", "prov_puerto_princesa", "prov_kota_kinabalu",
                "prov_makassar", "prov_balikpapan", "prov_ambon"],
    },
    "blocs": {"AXIS": ["JPN"], "ALLIES": ["USA"]},
    "merge": {},
    "overrides": {},
    "funds": {"USA": 2000, "JPN": 1400},
    "ai": {"JPN": "BALANCED"},
    "tech": {"USA": [3, 3, 3, 3, 0, 3], "JPN": [2, 2, 2, 3, 0, 2]},
    "roster": {
        "USA": [("CARRIER", 3, 2), ("TRANSPORT_SHIP", 2, 3), ("MARINE", 3, 3), ("BATTLESHIP", 3, 1),
                ("DESTROYER", 2, 3), ("SUBMARINE", 2, 2)],
        "JPN": [("INFANTRY", 2, 6), ("ANTI_AIR", 2, 3), ("ARTILLERY", 2, 2),
                ("DESTROYER", 2, 2), ("CRUISER", 2, 1), ("SUBMARINE", 2, 1)],
    },
    "objectives": [("CAPTURE_PROVINCES", ["prov_manila", "prov_cebu"])],
}
CAMPAIGN.append(PHILIPPINES)


# ----------------------------------------------------------------------
# 同一場仗換邊打。
# ----------------------------------------------------------------------
BY_ID = {m["id"]: m for m in CAMPAIGN}


def flipped(base_id, **changes):
    """沿用兵力與地圖，換掉玩家、目標、星等與路線。

    AI 性格要跟著補：原本由玩家操作的那一邊現在換電腦打，而它在原關卡裡
    沒有設定性格。守城關卡的三星門檻就是守住的那一回合 —— 勝利只會在那一刻發生。
    """
    mission = copy.deepcopy(BY_ID[base_id])
    ai = changes.pop("ai", None)
    mission.update(changes)
    if ai:
        mission["ai"] = dict(mission.get("ai", {}), **ai)
    return mission


CAMPAIGN += [
    # 軸心路線的玩家是德國：波蘭維持原本較弱的兵力與資金，只有盟國路線加強。
    flipped("campaign_ww2_01_poland", id="campaign_ww2_01_poland_axis",
            route="AXIS", order=101, player="DEU", turn_limit=20, stars=(12, 16),
            objectives=[("CAPTURE_PROVINCES", ["prov_warsaw", "prov_krakow"])],
            funds={"POL": 800, "DEU": 1800},
            roster=dict(BY_ID["campaign_ww2_01_poland"]["roster"],
                        POL=[("INFANTRY", 2, 9), ("INFANTRY", 1, 4), ("ANTI_TANK", 2, 3),
                             ("ARTILLERY", 1, 3), ("RECON", 1, 1), ("ANTI_AIR", 1, 1)]),
            ai={"POL": "TURTLE"}),
    flipped("campaign_ww2_02_france", id="campaign_ww2_02_france_allies",
            route="ALLIES", order=112, player="FRA", turn_limit=26, stars=(20, 23),
            objectives=[("HOLD_PROVINCES", ["prov_paris"], 20)],
            ai={"DEU": "AGGRESSIVE"}),
    flipped("campaign_ww2_03_desert", id="campaign_ww2_03_desert_axis",
            route="AXIS", order=105, player="DEU", turn_limit=38, stars=(24, 32),
            objectives=[("CAPTURE_PROVINCES", ["prov_alexandria", "prov_cairo"])],
            ai={"GBR": "BALANCED"}),
    flipped("campaign_ww2_04_south_seas", id="campaign_ww2_04_south_seas_allies",
            route="ALLIES", order=212, player="GBR", turn_limit=28, stars=(22, 25),
            objectives=[("HOLD_PROVINCES", ["prov_singapore"], 22)],
            ai={"JPN": "AGGRESSIVE"}),
    flipped("campaign_cw_01_suez", id="campaign_cw_01_suez_west",
            route="WEST", order=313, player="FRA", turn_limit=30, stars=(18, 24),
            objectives=[("CAPTURE_PROVINCES", ["prov_alexandria", "prov_cairo"])],
            ai={"EGY": "TURTLE"}),
    flipped("campaign_cw_02_indochina", id="campaign_cw_02_indochina_west",
            route="WEST", order=315, player="USA", turn_limit=36, stars=(30, 33),
            objectives=[("HOLD_PROVINCES", ["prov_saigon"], 30)],
            ai={"VNM": "AGGRESSIVE"}),
    flipped("campaign_cw_03_central_front", id="campaign_cw_03_central_front_pact",
            route="EAST", order=306, player="RUS", turn_limit=35, stars=(22, 30),
            objectives=[("CAPTURE_PROVINCES", ["prov_hamburg", "prov_munich"])],
            ai={"DEU": "BALANCED"}),
]


# ----------------------------------------------------------------------
# 軸心路線的南洋接在 1941 年的菲律賓後面：菲律賓已經是日軍的，剩下的是新加坡與荷屬東印度。
# 同盟路線（新加坡要塞）維持原來的兵力。
# ----------------------------------------------------------------------
_SEAS = BY_ID["campaign_ww2_04_south_seas"]
_SEAS["forces"]["JPN"] = _SEAS["forces"]["JPN"] + _SEAS["forces"].pop("USA")
_SEAS["blocs"] = {"AXIS": ["JPN"], "ALLIES": ["GBR", "NLD"]}
_SEAS["roster"].pop("USA")
_SEAS["objectives"] = [("CAPTURE_PROVINCES", ["prov_singapore", "prov_jakarta"])]


# ----------------------------------------------------------------------
# 劇情：替上面的關卡補上事件，再接上 campaign_story.py 的新關卡。
# ----------------------------------------------------------------------
for _mission in CAMPAIGN:
    _mission.update(campaign_story.EXISTING.get(_mission["id"], {}))
CAMPAIGN += [campaign_story.expand(spec, theatres.THEATRE_BY_ID[spec["map"]]) for spec in campaign_story.NEW]


# ----------------------------------------------------------------------
# 開局部署的例外（規則見 genworld.Deployment）。
#
# sector：隔著海或隔著盟友領土的部隊，人已經在前線的哪一段。
# fleet：史實上艦隊的位置，或自動挑的地方說不通的（例如蘇聯的波羅的海艦隊不會開局就在英吉利海峽）。
# ----------------------------------------------------------------------
SECTOR = {
    # 英國遠征軍在法比邊境，比利時的盟友過了河。
    "campaign_ww2_02_france": {"GBR": ["lille"]}, "campaign_ww2_02_france_allies": {"GBR": ["lille"]},
    "campaign_ww2_dunkirk": {"GBR": ["dunkirk", "calais"]},
    # 英國萊茵軍團守北德平原，法軍在黑森林後面。
    "campaign_cw_03_central_front": {"GBR": ["hanover"], "FRA": ["stuttgart"], "BEL": ["cologne"], "NLD": ["bremen"]},
    "campaign_cw_03_central_front_pact": {"GBR": ["hanover"], "FRA": ["stuttgart"], "BEL": ["cologne"], "NLD": ["bremen"]},
    "campaign_cw_conquest_europe": {"GBR": ["brussels"]},
    "campaign_ww2_italy": {"ITA": ["syracuse", "palermo"]},
    "campaign_ash_europe": {"GBR": ["hanover"], "FRA": ["nuremberg"]},
}
FLEET = {
    # 第三艦隊在關東以東，第五艦隊帶著登陸部隊在九州外海。
    "campaign_ww2_downfall": {
        "USA": {"CARRIER": [(143.4, 34.6), (143.8, 36.6), (133.4, 30.4)], "BATTLESHIP": [(142.6, 35.2), (132.0, 30.6)],
                "CRUISER": [(142.8, 36.4), (132.8, 30.2)], "TRANSPORT_SHIP": (132.4, 30.5),
                "DESTROYER": [(142.6, 34.4), (132.4, 29.8)]},
        "GBR": {"CARRIER": (144.2, 35.4), "*": (133.0, 29.6)}},
    # 登陸莫士比港的船團繞過新幾內亞東端，兩邊的航艦隔著珊瑚海互相找。
    "campaign_ww2_coral_sea": {"JPN": {"CARRIER": (156.2, -11.4), "TRANSPORT_SHIP": (152.6, -9.6), "SUBMARINE": (149.6, -14.0),
                                       "*": [(153.2, -9.8), (155.6, -10.8)]},
                               "USA": {"*": [(153.0, -15.2), (154.0, -16.0)]}},
    "campaign_cw_01_suez": {"FRA": {"*": (31.4, 32.6)}}, "campaign_cw_01_suez_west": {"FRA": {"*": (31.4, 32.6)}},
    "campaign_cw_conquest_europe": {"RUS": {"*": [(7.6, 54.4), (6.6, 54.9)]}},
}
for _mission in CAMPAIGN:
    if _mission["id"] in SECTOR:
        _mission["sector"] = SECTOR[_mission["id"]]
    if _mission["id"] in FLEET:
        _mission["fleet"] = FLEET[_mission["id"]]


# ----------------------------------------------------------------------
# 兵力。上面的編制表定的是雙方的比例；有些關的地方大、部隊少，走上半天遇不到人，
# 所以雙方一起乘上同一個倍數。司令部與補給車不乘：它們是配給一支軍隊的，不是配給一塊地的。
# ----------------------------------------------------------------------
REINFORCE = {
    "campaign_cw_antarctica": {"USA": 1.3, "GBR": 1.3},
    "campaign_ww2_02_france": {"DEU": 1.35, "*": 1.25},
    "campaign_ash_greenland": {"USA": 1.2, "LGN": 0.85},
    "campaign_ww2_guadalcanal": {"USA": 1.25},
    "campaign_ww2_okinawa": {"USA": 0.9},
    "campaign_ash_antarctica": {"USA": 1.2, "GBR": 1.2},
    "campaign_ash_south_america": {"BRA": 1.4, "USA": 1.2, "LGN": 0.9},
    # 一個數字是全部國家，{國家: 倍數} 是個別調整（"*" 是其餘的國家）。
    "campaign_ww2_01_poland": {"POL": 1.9, "DEU": 0.8},
    "campaign_ww2_03_desert": 1.7, "campaign_ww2_03_desert_axis": {"DEU": 2.8, "ITA": 2.2, "*": 1.2},
    "campaign_ww2_04_south_seas": {"JPN": 2.7, "*": 1.5}, "campaign_ww2_04_south_seas_allies": 1.7,
    "campaign_ww2_05_east_front": {"DEU": 2.4, "*": 2.0}, "campaign_ww2_06_philippines": {"JPN": 2.2, "*": 1.8},
    "campaign_ww2_philippines_1941": {"JPN": 1.45, "*": 1.3}, "campaign_ww2_coral_sea": {"JPN": 1.0, "*": 1.4},
    "campaign_ww2_coral_sea_axis": {"JPN": 1.8, "*": 1.0},
    "campaign_ww2_barbarossa": 1.3, "campaign_ww2_leningrad": {"RUS": 1.5, "*": 1.3},
    "campaign_ww2_stalingrad": {"RUS": 1.6, "*": 1.2}, "campaign_ww2_moscow": {"DEU": 1.12},
    "campaign_ww2_dunkirk": {"DEU": 0.85, "*": 1.4}, "campaign_ww2_london": {"GBR": 1.7, "DEU": 1.1}, "campaign_ww2_sealion": {"DEU": 0.9, "GBR": 1.1},
    "campaign_ww2_italy": {"USA": 1.5, "GBR": 1.3, "DEU": 0.7, "ITA": 0.8}, "campaign_ww2_normandy": {"USA": 1.0, "DEU": 1.3},
    "campaign_ww2_pearl_allies": {"USA": 1.7, "JPN": 0.8},
    "campaign_ww2_norway": {"DEU": 1.2, "NOR": 0.6}, "campaign_ww2_balkans": {"DEU": 1.1, "GBR": 0.8},
    "campaign_ww2_west_coast": {"USA": 1.3},
    "campaign_cw_02_indochina": {"VNM": 2.6, "USA": 1.0, "*": 1.0}, "campaign_cw_02_indochina_west": 1.8,
    "campaign_cw_03_central_front": {"DEU": 2.0, "FRA": 2.0, "GBR": 2.0, "NLD": 1.5, "BEL": 1.5, "*": 1.2},
    "campaign_cw_03_central_front_pact": {"DEU": 1.6, "FRA": 1.6, "GBR": 1.6, "*": 1.3},
    "campaign_cw_korea": {"KOR": 1.9, "*": 1.5}, "campaign_cw_korea_west": {"PRK": 1.8, "*": 1.3},
    "campaign_cw_red_empire": {"USA": 1.4, "CAN": 1.4, "*": 1.0}, "campaign_cw_conquest_europe": {"FRA": 1.3, "GBR": 1.3},
    "campaign_cw_kinmen": 1.2, "campaign_cw_kinmen_west": {"TWN": 1.9, "CHN": 0.85}, "campaign_cw_berlin_wall_west": {"USA": 1.5, "GBR": 1.5, "FRA": 1.5},
    "campaign_ash_siberia": {"RUS": 1.4, "*": 1.2}, "campaign_ash_moscow": {"RUS": 1.45, "LGN": 0.7},
    "campaign_ash_middle_east": {"LGN": 1.3},
}
_ONE_PER_ARMY = {"HEADQUARTERS", "SUPPLY_TRUCK"}


def _reinforced(entry, factor):
    kind, level, count, *size = entry
    if kind in _ONE_PER_ARMY:
        return entry
    return (kind, level, int(count * factor + 0.5), *size)


for _mission in CAMPAIGN:
    _factor = REINFORCE.get(_mission["id"])
    if _factor:
        _each = _factor if isinstance(_factor, dict) else {"*": _factor}
        _mission["roster"] = {code: [_reinforced(e, _each.get(code, _each.get("*", 1))) for e in entries]
                              for code, entries in _mission["roster"].items()}

