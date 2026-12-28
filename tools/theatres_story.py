# SPDX-FileCopyrightText: 2026 AcideFluorhydrique
# SPDX-License-Identifier: GPL-3.0-or-later
"""
劇情戰役用的戰區地圖。

跟 theatres.py 裡的地圖是同一種東西、同一套規則，只是城市改用比較緊湊的寫法：一行一座城，

    鍵 經度 緯度 等級 歸屬; English; 正體; 简体

鍵已經在 places.PROVINCES 或 theatres.py 裡出現過的城市不必寫譯名。歸屬是這張圖
「預設」的歸屬；同一張圖常常給好幾關用（英吉利海峽就有四關），各關不同的地方寫在
scenarios.py 那一關的 owners 裡。

- `detail` 是 "10m" 的用 1:10m 的海岸線：範圍小的圖需要。
- `lakes` 列出要當成水域的湖。Natural Earth 的陸地多邊形把湖也算成陸地。
- `islets` 是小到海岸線資料裡沒有、或小過一格的島，直接在那裡放一格陸地。
- `polar` 是南極：座標先投影成以極點為原點的平面（見 naturalearth.to_polar），
  城市與地勢仍然寫經緯度。
"""


def road(points, kind=".", half=0.85):
    """沿著 [points] 畫一條走廊：公路穿過叢林的地方，車輛才開得進去。[half] 是半寬（度）。"""
    strips = []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        dx, dy = (x1 - x0) / length * half, (y1 - y0) / length * half
        strips.append((kind, [(x0 - dx - dy, y0 - dy + dx), (x1 + dx - dy, y1 + dy + dx),
                              (x1 + dx + dy, y1 + dy - dx), (x0 - dx + dy, y0 - dy - dx)]))
    return strips


def cities(text):
    rows = []
    for line in text.strip().splitlines():
        head, *names = [part.strip() for part in line.split(";")]
        key, lon, lat, tier, owner = head.split()
        rows.append(tuple(["prov_" + key, float(lon), float(lat), int(tier), owner] + names))
    return rows


# 1941 年 6 月 22 日的東線。從波蘭總督府到斯摩棱斯克，莫斯科不在圖上。
BARBAROSSA_1941 = {
    "id": "barbarossa_1941", "cols": 46,
    "lon_min": 18.5, "lon_max": 36.8, "lat_min": 46.0, "lat_max": 58.6,
    "rivers": ["Bug", "Narew", "Neman", "Daugava", "Dnipro", "Dnepr", "Pripyat", "Desna", "Dniester",
               "Southern Bug", "Vistula", "San"],
    "cities": cities("""
        warsaw 21.01 52.23 3 DEU
        konigsberg 20.51 54.71 3 DEU
        lublin 22.57 51.25 2 DEU
        krakow 19.94 50.06 2 DEU
        suwalki 22.93 54.10 1 DEU; Suwalki; 蘇瓦烏基; 苏瓦乌基
        brest_litovsk 23.69 52.10 2 RUS
        bialystok 23.16 53.13 1 RUS
        lwow 24.03 49.84 2 RUS
        kaunas 23.90 54.90 2 RUS
        minsk 27.56 53.90 3 RUS
        riga 24.11 56.95 2 RUS
        pskov 28.33 57.82 1 RUS; Pskov; 普斯科夫; 普斯科夫
        vitebsk 30.20 55.19 1 RUS; Vitebsk; 維捷布斯克; 维捷布斯克
        smolensk 32.05 54.78 2 RUS
        gomel 30.98 52.44 1 RUS; Gomel; 戈梅利; 戈梅利
        rovno 26.25 50.62 1 RUS; Rovno; 羅夫諾; 罗夫诺
        zhitomir 28.66 50.25 1 RUS; Zhitomir; 日托米爾; 日托米尔
        kyiv 30.52 50.45 3 RUS
        odesa 30.73 46.48 2 RUS
        dnipro 35.05 48.46 2 RUS
        kharkiv 36.23 49.99 3 RUS
        iasi 27.59 47.16 2 ROU; Iasi; 雅西; 雅西
        debrecen 21.63 47.53 1 HUN
        chisinau 28.86 47.01 1 RUS; Chisinau; 基希涅夫; 基希讷乌
    """),
    "cover": [
        (":", [(23.5, 51.0), (32.0, 51.6), (37.0, 50.5), (37.0, 46.0), (29.0, 46.0), (24.0, 48.8)]),
        (":", [(18.5, 53.0), (23.0, 53.0), (22.5, 50.6), (18.5, 50.6)]),
        ("f", [(25.0, 58.0), (34.0, 58.0), (34.5, 53.0), (27.0, 53.2), (25.0, 55.0)]),
        ("s", [(24.6, 52.7), (30.4, 52.5), (30.2, 51.2), (25.0, 51.4)]),
    ],
    "relief": [("h", [(18.5, 49.8), (23.6, 49.4), (25.4, 47.6), (24.0, 46.0), (22.8, 47.4), (18.5, 48.8)]),
               ("^", [(23.2, 48.9), (25.0, 48.4), (25.4, 47.4), (24.4, 47.2), (23.4, 48.2)])],
}

LENINGRAD_1941 = {
    "id": "leningrad_1941", "cols": 46, "detail": "10m",
    "lon_min": 26.4, "lon_max": 35.6, "lat_min": 57.6, "lat_max": 61.8,
    "rivers": ["Neva", "Volkhov", "Svir", "Luga", "Narva", "Msta", "Velikaya"],
    "lakes": ["Lake Ladoga", "Lake Peipus", "Lake Onega", "Lake Il'Men'"],
    "cities": cities("""
        narva 28.19 59.37 1 DEU; Narva; 納爾瓦; 纳尔瓦
        pskov 28.33 57.82 2 DEU; Pskov; 普斯科夫; 普斯科夫
        porkhov 29.55 57.77 1 DEU; Porkhov; 波爾霍夫; 波尔霍夫
        luga 29.85 58.74 1 RUS; Luga; 盧加; 卢加
        leningrad 30.32 59.93 4 RUS; Leningrad; 列寧格勒; 列宁格勒
        kronstadt 29.77 59.99 2 RUS; Kronstadt; 喀琅施塔得; 喀琅施塔得
        shlisselburg 31.03 59.94 1 RUS; Shlisselburg; 施呂瑟爾堡; 施吕瑟尔堡
        gatchina 30.13 59.57 1 RUS; Gatchina; 加特契納; 加特契纳
        novgorod 31.27 58.52 2 RUS; Novgorod; 諾夫哥羅德; 诺夫哥罗德
        volkhov 32.33 59.92 1 RUS; Volkhov; 沃爾霍夫; 沃尔霍夫
        tikhvin 33.54 59.64 1 RUS; Tikhvin; 季赫溫; 季赫温
        staraya_russa 31.35 57.99 1 RUS; Staraya Russa; 舊魯薩; 旧鲁萨
        kingisepp 28.61 59.37 1 RUS; Kingisepp; 金吉謝普; 金吉谢普
        bologoye 34.06 57.88 1 RUS; Bologoye; 博洛戈耶; 博洛戈耶
        vyborg 28.75 60.71 2 FIN; Viipuri; 維堡; 维堡
        sortavala 30.69 61.70 1 FIN; Sortavala; 索爾塔瓦拉; 索尔塔瓦拉
        kotka 26.95 60.47 1 FIN; Kotka; 科特卡; 科特卡
    """),
    "cover": [("f", [(26.0, 62.0), (36.0, 62.0), (36.0, 57.4), (26.0, 57.4)]),
              (":", [(29.6, 60.0), (30.8, 60.0), (30.8, 59.4), (29.4, 59.4)]),
              (":", [(28.0, 58.2), (29.8, 58.2), (29.8, 57.6), (28.0, 57.6)]),
              (".", [(29.8, 59.4), (31.2, 59.3), (31.4, 57.9), (30.0, 58.0)]),
              ("s", [(31.2, 59.7), (32.2, 59.6), (32.2, 58.9), (31.4, 58.9)])],
    "relief": [("h", [(33.0, 59.0), (34.8, 59.2), (34.6, 57.8), (33.2, 57.8)])],
}

STALINGRAD_1942 = {
    "id": "stalingrad_1942", "cols": 46,
    "lon_min": 38.4, "lon_max": 48.6, "lat_min": 46.2, "lat_max": 51.8,
    "rivers": ["Don", "Volga", "Khopr", "Donets", "Chyr", "Medveditsa", "Sal"],
    "cities": cities("""
        millerovo 40.40 48.92 1 DEU; Millerovo; 米列羅沃; 米列罗沃
        morozovsk 41.83 48.35 1 DEU; Morozovsk; 莫羅佐夫斯克; 莫罗佐夫斯克
        tatsinskaya 41.28 48.20 1 DEU; Tatsinskaya; 塔欽斯卡亞; 塔钦斯卡亚
        rostov 39.72 47.23 3 DEU
        lugansk 39.30 48.57 2 DEU; Voroshilovgrad; 伏羅希洛夫格勒; 伏罗希洛夫格勒
        kotelnikovo 43.14 47.63 1 DEU; Kotelnikovo; 科捷利尼科沃; 科捷利尼科沃
        boguchar 40.55 49.94 1 ROU; Boguchar; 博古恰爾; 博古恰尔
        chernyshkovsky 42.23 48.42 1 ROU; Chernyshkovsky; 切爾內什科夫斯基; 切尔内什科夫斯基
        stalingrad 44.51 48.71 4 RUS; Stalingrad; 史達林格勒; 斯大林格勒
        kalach 43.53 48.68 1 RUS; Kalach; 卡拉奇; 卡拉奇
        serafimovich 42.73 49.58 1 RUS; Serafimovich; 綏拉菲莫維奇; 绥拉菲莫维奇
        kamyshin 45.40 50.08 2 RUS; Kamyshin; 卡梅申; 卡梅申
        saratov 46.03 51.53 3 RUS; Saratov; 薩拉托夫; 萨拉托夫
        novokhopersk 41.62 51.09 1 RUS; Novokhopyorsk; 新霍皮奧爾斯克; 新霍皮奥尔斯克
        frolovo 43.65 49.77 1 RUS; Frolovo; 弗羅洛沃; 弗罗洛沃
        astrakhan 48.03 46.35 2 RUS; Astrakhan; 阿斯特拉罕; 阿斯特拉罕
        elista 44.27 46.31 1 RUS; Elista; 埃利斯塔; 埃利斯塔
        akhtubinsk 46.17 48.28 1 RUS; Akhtubinsk; 阿赫圖賓斯克; 阿赫图宾斯克
    """),
    "cover": [(":", [(38.4, 51.8), (43.0, 51.8), (42.0, 48.6), (38.4, 47.0)]),
              ("d", [(45.2, 48.0), (48.6, 48.6), (48.6, 46.2), (45.0, 46.2)])],
    "relief": [("h", [(43.9, 50.6), (45.2, 50.4), (44.4, 49.0), (43.6, 49.0)]),
               ("h", [(41.2, 49.8), (42.2, 49.6), (42.2, 49.0), (41.2, 49.1)])],
}

# 莫斯科正面。1942 年的「目標莫斯科」、1986 年的「攻破莫斯科」、灰燼戰爭的「莫斯科不退」共用。
MOSCOW = {
    "id": "moscow", "cols": 50,
    "lon_min": 30.6, "lon_max": 44.6, "lat_min": 52.4, "lat_max": 58.4,
    "rivers": ["Volga", "Oka", "Dnipro", "Dnepr", "Dnepre", "Desna", "Klyazma"],
    "cities": cities("""
        smolensk 32.05 54.78 3 DEU
        vyazma 34.30 55.21 1 DEU; Vyazma; 維亞濟馬; 维亚济马
        bryansk 34.37 53.25 2 DEU; Bryansk; 布良斯克; 布良斯克
        velikiye_luki 31.00 56.34 1 DEU; Velikiye Luki; 大盧基; 大卢基
        orel 36.07 52.97 2 DEU
        rzhev 34.33 56.26 1 DEU; Rzhev; 勒熱夫; 勒热夫
        roslavl 32.86 53.95 1 DEU; Roslavl; 羅斯拉夫爾; 罗斯拉夫尔
        mozhaisk 36.02 55.50 1 RUS; Mozhaysk; 莫扎伊斯克; 莫扎伊斯克
        kaluga 36.26 54.51 1 RUS; Kaluga; 卡盧加; 卡卢加
        tula 37.62 54.20 2 RUS
        kalinin 35.91 56.86 2 RUS; Kalinin; 加里寧; 加里宁
        klin 36.73 56.33 1 RUS; Klin; 克林; 克林
        moscow 37.62 55.76 4 RUS
        kolomna 38.77 55.08 1 RUS; Kolomna; 科洛姆納; 科洛姆纳
        ryazan 39.74 54.63 2 RUS; Ryazan; 梁贊; 梁赞
        vladimir 40.41 56.13 1 RUS; Vladimir; 弗拉基米爾; 弗拉基米尔
        yaroslavl 39.89 57.63 2 RUS; Yaroslavl; 雅羅斯拉夫爾; 雅罗斯拉夫尔
        nizhny 44.01 56.33 3 RUS
        tambov 41.45 52.72 1 RUS; Tambov; 坦波夫; 坦波夫
    """),
    "cover": [("f", [(30.4, 58.6), (44.8, 58.6), (44.8, 55.0), (39.0, 55.6), (36.0, 54.0), (30.4, 54.0)]),
              (":", [(35.0, 54.2), (44.8, 54.8), (44.8, 52.2), (34.6, 52.2)]),
              (".", [(35.4, 56.4), (39.4, 56.6), (39.4, 55.0), (35.4, 54.9)]),
              ("s", [(38.6, 55.8), (40.4, 55.8), (40.4, 55.2), (38.8, 55.2)])],
    "relief": [("h", [(32.4, 57.8), (34.4, 57.6), (35.2, 55.4), (33.2, 55.0), (32.0, 56.4)])],
}

# 英吉利海峽兩岸。敦克爾克、倫敦、強渡英吉利、諾曼第四關共用。
CHANNEL = {
    "id": "channel", "cols": 56, "detail": "10m",
    "lon_min": -5.4, "lon_max": 5.2, "lat_min": 48.0, "lat_max": 52.9,
    "rivers": ["Thames", "Seine", "Somme", "Marne", "Schelde", "Maas", "Severn"],
    "cities": cities("""
        london -0.13 51.51 4 GBR
        dover 1.31 51.13 2 GBR
        portsmouth -1.09 50.80 2 GBR; Portsmouth; 樸茨茅斯; 朴茨茅斯
        southampton -1.40 50.90 2 GBR
        brighton -0.14 50.82 1 GBR; Brighton; 布萊頓; 布莱顿
        weymouth -2.46 50.61 1 GBR; Weymouth; 韋茅斯; 韦茅斯
        plymouth -4.14 50.37 2 GBR
        bristol -2.59 51.45 2 GBR
        birmingham -1.90 52.48 3 GBR
        norwich 1.30 52.63 1 GBR
        cambridge 0.12 52.21 1 GBR; Cambridge; 劍橋; 剑桥
        ipswich 1.16 52.06 1 GBR; Ipswich; 伊普斯威治; 伊普斯威奇
        dunkirk 2.38 51.03 2 FRA
        calais 1.86 50.95 1 FRA; Calais; 加萊; 加来
        lille 3.06 50.63 2 FRA
        amiens 2.30 49.89 1 FRA
        paris 2.35 48.86 4 FRA
        rouen 1.10 49.44 2 FRA; Rouen; 盧昂; 鲁昂
        le_havre 0.11 49.49 2 FRA
        caen -0.37 49.18 1 FRA; Caen; 康城; 卡昂
        cherbourg -1.62 49.64 2 FRA
        saint_lo -1.09 49.12 1 FRA; Saint-Lo; 聖洛; 圣洛
        rennes -1.68 48.11 1 FRA; Rennes; 雷恩; 雷恩
        brest -4.49 48.39 2 FRA
        chartres 1.49 48.45 1 FRA; Chartres; 夏特爾; 沙特尔
        reims 4.03 49.26 1 FRA
        brussels 4.35 50.85 3 BEL
        ostend 2.92 51.21 1 BEL; Ostend; 奧斯坦德; 奥斯坦德
        antwerp 4.40 51.22 2 BEL
    """),
    "cover": [(":", [(-5.4, 53.0), (5.4, 53.0), (5.4, 48.0), (-5.4, 48.0)]),
              ("f", [(-0.4, 51.2), (0.9, 51.2), (0.8, 50.95), (-0.4, 50.95)]),
              # 諾曼第的灌木籬牆：一塊塊田埂圍起來的小田，當作森林。
              ("f", [(-1.6, 49.4), (-0.7, 49.3), (-0.5, 48.7), (-1.6, 48.7)]),
              (".", [(0.6, 52.7), (1.8, 52.7), (1.6, 51.8), (0.2, 51.9)])],
    "relief": [("h", [(-5.0, 50.75), (-3.6, 50.9), (-3.6, 50.3), (-5.0, 50.1)]),
               ("h", [(-3.8, 52.9), (-2.9, 52.9), (-2.9, 51.8), (-3.8, 51.8)]),
               ("h", [(-4.4, 48.5), (-2.8, 48.5), (-2.8, 48.1), (-4.4, 48.1)]),
               ("h", [(4.4, 50.2), (5.4, 50.4), (5.4, 49.6), (4.4, 49.8)])],
}

ITALY_1943 = {
    "id": "italy_1943", "cols": 46, "detail": "10m",
    "lon_min": 7.2, "lon_max": 19.2, "lat_min": 35.6, "lat_max": 46.2,
    "rivers": ["Po", "Adige", "Arno", "Tevere", "Volturno"],
    "islets": [(14.51, 35.9)],   # 馬爾他
    "cities": cities("""
        valletta 14.51 35.90 2 GBR
        tunis 10.18 36.81 3 USA
        bizerte 9.87 37.27 2 USA
        kelibia 11.09 36.85 1 GBR; Kelibia; 凱利比亞; 凯利比亚
        syracuse 15.29 37.08 2 ITA
        palermo 13.36 38.12 2 ITA; Palermo; 巴勒莫; 巴勒莫
        messina 15.55 38.19 1 ITA; Messina; 美西納; 墨西拿
        catanzaro 16.59 38.91 1 ITA; Catanzaro; 卡坦扎羅; 卡坦扎罗
        taranto 17.24 40.47 2 ITA; Taranto; 塔蘭托; 塔兰托
        bari 16.87 41.12 1 ITA; Bari; 巴里; 巴里
        salerno 14.77 40.68 1 ITA; Salerno; 薩萊諾; 萨莱诺
        naples 14.27 40.85 3 ITA
        cassino 13.83 41.49 1 DEU; Cassino; 卡西諾; 卡西诺
        rome 12.50 41.90 4 ITA
        anzio 12.63 41.45 1 ITA; Anzio; 安濟奧; 安齐奥
        pescara 14.21 42.46 1 DEU; Pescara; 佩斯卡拉; 佩斯卡拉
        ancona 13.52 43.62 1 ITA; Ancona; 安科納; 安科纳
        florence 11.26 43.77 2 DEU; Florence; 佛羅倫斯; 佛罗伦萨
        bologna 11.34 44.49 2 DEU; Bologna; 波隆那; 博洛尼亚
        genoa 8.93 44.41 2 ITA
        milan 9.19 45.46 3 DEU
        verona 10.99 45.44 2 DEU; Verona; 維羅納; 维罗纳
        cagliari 9.11 39.22 1 ITA; Cagliari; 卡利亞里; 卡利亚里
        ajaccio 8.74 41.92 1 ITA; Ajaccio; 阿雅克肖; 阿雅克肖
        split 16.44 43.51 1 DEU; Split; 斯普利特; 斯普利特
    """),
    "cover": [(":", [(7.6, 45.6), (12.6, 45.8), (12.4, 44.4), (8.4, 44.7)]),
              (":", [(15.2, 41.8), (18.6, 40.6), (18.4, 39.8), (15.6, 41.0)])],
    "relief": [("h", [(8.4, 44.6), (11.4, 44.3), (13.6, 43.2), (14.8, 41.8), (16.4, 40.4), (16.6, 38.4),
                      (15.8, 38.2), (15.4, 40.2), (13.6, 41.6), (11.6, 43.2), (9.6, 44.1)]),
               ("^", [(12.9, 42.9), (13.9, 42.6), (14.3, 41.8), (13.7, 41.7), (13.0, 42.4)]),
               ("^", [(7.2, 46.2), (13.4, 46.2), (12.0, 45.95), (9.6, 45.95), (7.4, 45.6)]),
               ("h", [(13.0, 38.0), (15.2, 38.0), (14.8, 37.4), (13.2, 37.5)]),
               ("h", [(8.6, 42.9), (9.4, 42.7), (9.2, 41.6), (8.8, 41.8)]),
               ("h", [(15.2, 45.0), (17.6, 43.6), (19.2, 43.2), (19.2, 45.0)])],
}

RHINE_1945 = {
    "id": "rhine_1945", "cols": 44,
    "lon_min": 3.6, "lon_max": 11.4, "lat_min": 48.2, "lat_max": 53.4,
    "rivers": ["Rhine", "Rhin", "Mosel", "Main", "Maas", "Waal", "Weser", "Ruhr", "Schelde"],
    "cities": cities("""
        brussels 4.35 50.85 3 GBR
        antwerp 4.40 51.22 2 GBR
        eindhoven 5.47 51.44 1 GBR
        nijmegen 5.87 51.84 1 GBR; Nijmegen; 奈美根; 奈梅亨
        liege 5.57 50.63 2 USA
        bastogne 5.72 50.00 1 USA; Bastogne; 巴斯通; 巴斯托涅
        luxembourg 6.13 49.61 1 USA
        aachen 6.08 50.78 1 USA
        metz 6.18 49.12 2 USA
        reims 4.03 49.26 1 USA
        strasbourg 7.75 48.58 2 FRA
        nancy 6.18 48.69 1 FRA; Nancy; 南錫; 南锡
        arnhem 5.91 51.98 1 DEU; Arnhem; 安恆; 阿纳姆
        amsterdam 4.90 52.37 3 DEU
        cologne 6.96 50.94 3 DEU
        remagen 7.23 50.58 1 DEU; Remagen; 雷馬根; 雷马根
        koblenz 7.59 50.36 1 DEU
        dusseldorf 6.78 51.23 2 DEU; Dusseldorf; 杜塞道夫; 杜塞尔多夫
        essen 7.01 51.46 3 DEU
        munster 7.63 51.96 1 DEU
        saarbrucken 6.99 49.24 1 DEU
        mainz 8.25 50.00 2 DEU; Mainz; 美因茲; 美因茨
        frankfurt 8.68 50.11 3 DEU
        mannheim 8.47 49.49 2 DEU; Mannheim; 曼海姆; 曼海姆
        stuttgart 9.18 48.78 2 DEU
        kassel 9.50 51.31 1 DEU; Kassel; 卡塞爾; 卡塞尔
        hanover 9.73 52.37 2 DEU
        bremen 8.80 53.08 2 DEU
        nuremberg 11.08 49.45 2 DEU
    """),
    "cover": [(":", [(3.6, 53.4), (11.4, 53.4), (11.4, 52.0), (7.0, 51.4), (6.8, 50.7), (3.6, 50.4)]),
              (":", [(7.7, 50.1), (8.8, 50.1), (8.8, 48.6), (7.8, 48.4)]),
              ("f", [(5.9, 50.8), (6.5, 50.75), (6.5, 50.4), (5.9, 50.4)])],
    "relief": [("h", [(4.6, 50.3), (6.4, 50.7), (7.3, 50.5), (7.0, 49.8), (5.0, 49.6)]),
               ("h", [(7.4, 51.3), (9.4, 51.5), (9.4, 50.3), (7.8, 50.4)]),
               ("h", [(7.7, 48.9), (8.6, 48.9), (8.5, 48.2), (7.9, 48.2)]),
               ("h", [(9.0, 50.4), (10.8, 50.8), (10.6, 49.9), (9.2, 49.7)])],
}

BERLIN_1945 = {
    "id": "berlin_1945", "cols": 50,
    "lon_min": 9.8, "lon_max": 16.4, "lat_min": 50.6, "lat_max": 54.0,
    "rivers": ["Elbe", "Oder", "Spree", "Luzicka Nisa", "Saale", "Warta"],
    "cities": cities("""
        berlin 13.40 52.52 4 DEU
        potsdam 13.06 52.40 2 DEU; Potsdam; 波茨坦; 波茨坦
        oranienburg 13.24 52.75 2 DEU; Oranienburg; 奧拉寧堡; 奥拉宁堡
        zossen 13.45 52.22 2 DEU; Zossen; 措森; 措森
        seelow 14.38 52.53 2 DEU; Seelow Heights; 澤洛高地; 泽洛高地
        eberswalde 13.82 52.83 1 DEU; Eberswalde; 埃伯斯瓦爾德; 埃伯斯瓦尔德
        brandenburg 12.55 52.41 1 DEU; Brandenburg; 布蘭登堡; 勃兰登堡
        frankfurt_oder 14.55 52.34 1 DEU
        cottbus 14.33 51.76 1 DEU; Cottbus; 科特布斯; 科特布斯
        stettin 14.55 53.43 2 DEU
        neubrandenburg 13.26 53.56 1 DEU; Neubrandenburg; 新布蘭登堡; 新勃兰登堡
        wittenberg 12.65 51.87 1 DEU; Wittenberg; 維滕貝格; 维滕贝格
        dresden 13.74 51.05 3 DEU
        rostock 12.10 54.00 1 DEU; Rostock; 羅斯托克; 罗斯托克
        kustrin 14.65 52.59 1 RUS; Kustrin; 屈斯特林; 屈斯特林
        schwedt 14.62 53.02 1 RUS; Schwedt; 施韋特; 施韦特
        landsberg 15.24 52.73 2 RUS; Landsberg; 蘭茨貝格; 兰茨贝格
        guben 14.95 51.90 1 RUS; Guben; 古本; 古本
        sagan 15.31 51.62 2 RUS; Sagan; 薩根; 萨根
        magdeburg 11.63 52.13 2 USA
        leipzig 12.37 51.34 2 USA
        erfurt 11.03 50.98 1 USA; Erfurt; 艾福特; 埃尔福特
        hamburg 9.99 53.55 3 GBR
        luneburg 10.41 53.25 1 GBR; Luneburg; 呂訥堡; 吕讷堡
        hanover 9.85 52.37 2 FRA
    """),
    "cover": [(":", [(9.8, 54.0), (16.4, 54.0), (16.4, 50.6), (9.8, 50.6)]),
              ("f", [(13.4, 53.4), (14.4, 53.3), (14.3, 52.8), (13.4, 52.8)]),
              ("f", [(13.2, 52.2), (14.4, 52.2), (14.4, 51.8), (13.2, 51.8)]),
              ("f", [(14.8, 53.6), (16.4, 53.6), (16.4, 52.9), (14.9, 53.0)]),
              ("s", [(13.6, 52.05), (14.2, 52.05), (14.1, 51.85), (13.6, 51.85)])],
    "relief": [("h", [(14.2, 52.75), (14.5, 52.75), (14.5, 52.35), (14.2, 52.35)]),
               ("h", [(10.2, 52.0), (11.3, 51.9), (11.3, 51.5), (10.3, 51.5)]),
               ("h", [(9.8, 51.2), (13.2, 50.9), (16.4, 51.0), (16.4, 50.6), (9.8, 50.6)])],
}

# 只畫主群島與它北邊的海：機動部隊就是從那裡放飛機的。中途島太遠，畫進來的話
# 日本艦隊開局要先趕三四個回合的路。日本在圖上的據點是法國軍艦暗沙 ——
# 1942 年日本的飛行艇真的在那裡由潛艇加過油，再去炸檀香山（K 作戰）。尼華島是架空的前進據點。
HAWAII_1941 = {
    "id": "hawaii_1941", "cols": 46, "detail": "10m",
    "lon_min": -167.2, "lon_max": -154.0, "lat_min": 18.4, "lat_max": 25.6,
    "rivers": [],
    # 環礁：一格站不下一支登陸部隊，所以給幾格。
    "islets": [(-166.28, 23.87), (-165.95, 23.87), (-166.10, 23.62), (-166.40, 23.62), (-166.10, 24.10),
               (-165.80, 24.10), (-165.80, 23.62),
               (-161.92, 23.06), (-161.63, 23.06), (-162.20, 23.06), (-161.78, 22.80)],
    "cities": cities("""
        honolulu -157.86 21.31 4 USA
        hilo -155.09 19.72 1 USA; Hilo; 希洛; 希洛
        kahului -156.47 20.89 1 USA; Kahului; 卡胡盧伊; 卡胡卢伊
        lihue -159.37 21.98 1 USA; Lihue; 利胡埃; 利胡埃
        nihoa -161.92 23.06 1 JPN; Nihoa; 尼華島; 尼华岛
        french_frigate -166.28 23.87 2 JPN; French Frigate Shoals; 法國軍艦暗沙; 法国军舰暗沙
    """),
    "cover": [("j", [(-160.6, 22.4), (-154.0, 22.4), (-154.0, 18.4), (-160.6, 18.4)]),
              (".", [(-158.3, 21.7), (-157.6, 21.7), (-157.6, 21.2), (-158.3, 21.2)])],
    "relief": [("h", [(-155.9, 20.2), (-155.2, 20.1), (-155.3, 19.2), (-155.8, 19.2)])],
}

PHILIPPINES_1941 = {
    "id": "philippines_1941", "cols": 38, "detail": "10m",
    "lon_min": 116.4, "lon_max": 127.6, "lat_min": 5.2, "lat_max": 25.6,
    "rivers": ["Cagayan"],
    "cities": cities("""
        taipei 121.52 25.05 3 JPN
        kaohsiung 120.31 22.62 3 JPN
        taitung 121.14 22.75 1 JPN; Taitung; 臺東; 台东
        aparri 121.64 18.36 1 USA; Aparri; 阿帕里; 阿帕里
        vigan 120.39 17.57 1 USA; Vigan; 維干; 维甘
        lingayen 120.23 16.02 1 USA; Lingayen; 林加延; 林加延
        manila 120.98 14.60 4 USA
        bataan 120.48 14.43 2 USA; Bataan; 巴丹; 巴丹
        legazpi 123.74 13.14 1 USA; Legazpi; 黎牙實比; 黎牙实比
        iloilo 122.56 10.70 1 USA; Iloilo; 怡朗; 怡朗
        cebu 123.90 10.32 2 USA
        tacloban 125.00 11.24 1 USA
        puerto_princesa 118.74 9.74 1 USA
        davao 125.50 7.15 2 USA
        zamboanga 122.07 6.92 1 USA
        sandakan 118.12 5.84 1 GBR; Sandakan; 山打根; 山打根
    """),
    "cover": [("f", [(116.0, 26.0), (128.0, 26.0), (128.0, 5.0), (116.0, 5.0)]),
              ("j", [(121.3, 18.4), (122.6, 18.4), (122.2, 15.2), (121.5, 15.2)]),   # 馬德雷山脈
              ("j", [(124.4, 12.8), (126.0, 12.6), (125.8, 11.2), (124.8, 11.2)]),   # 薩馬
              ("j", [(121.8, 9.0), (126.6, 9.8), (126.8, 5.6), (123.8, 6.0)]),       # 棉蘭老
              ("j", [(117.0, 11.6), (119.8, 11.6), (119.8, 8.0), (116.8, 8.0)]),     # 巴拉望
              (":", [(120.0, 16.6), (121.8, 15.9), (121.6, 14.0), (120.6, 14.2)]),   # 呂宋中央平原
              (":", [(120.0, 24.6), (120.6, 24.6), (120.6, 22.4), (120.0, 22.8)])],
    "relief": [("^", [(120.8, 24.6), (121.5, 24.4), (121.1, 22.9), (120.7, 23.2)]),
               ("^", [(120.7, 17.8), (121.3, 17.6), (121.2, 16.4), (120.7, 16.4)]),
               ("h", [(124.8, 8.2), (125.8, 8.0), (125.6, 7.4), (124.8, 7.4)])],
}

CORAL_SEA_1942 = {
    "id": "coral_sea_1942", "cols": 50,
    "lon_min": 140.6, "lon_max": 163.2, "lat_min": -24.4, "lat_max": -1.0,
    "rivers": ["Sepik", "Fly", "Ramu", "Burdekin"],
    "cities": cities("""
        rabaul 152.17 -4.20 3 JPN; Rabaul; 拉包爾; 拉包尔
        kavieng 150.80 -2.57 1 JPN; Kavieng; 卡維恩; 卡维恩
        lae 147.00 -6.73 1 JPN; Lae; 萊城; 莱城
        wewak 143.63 -3.55 1 JPN; Wewak; 威瓦克; 韦瓦克
        bougainville 155.60 -6.30 1 JPN; Bougainville; 布干維爾; 布干维尔
        port_moresby 147.18 -9.48 2 AUS
        milne_bay 150.45 -10.31 1 AUS; Milne Bay; 米爾恩灣; 米尔恩湾
        daru 143.21 -9.08 1 AUS; Daru; 達魯; 达鲁
        tulagi 160.10 -9.45 1 USA; Guadalcanal; 瓜達康納爾; 瓜达尔卡纳尔
        cooktown 145.25 -15.47 1 AUS; Cooktown; 庫克敦; 库克敦
        cairns 145.77 -16.92 2 AUS; Cairns; 凱恩斯; 凯恩斯
        townsville 146.82 -19.26 3 AUS; Townsville; 湯斯維爾; 汤斯维尔
        mackay 149.19 -21.14 1 AUS; Mackay; 麥凱; 麦凯
        rockhampton 150.51 -23.38 2 AUS; Rockhampton; 洛坎普頓; 罗克汉普顿
        new_caledonia 163.0 -20.1 1 USA; New Caledonia; 新喀里多尼亞; 新喀里多尼亚
    """),
    "islets": [(150.8, -2.57), (151.2, -2.9), (163.0, -20.1), (162.66, -20.1), (162.8, -20.4)],
    "cover": [("j", [(140.0, 0.0), (163.5, 0.0), (163.5, -12.0), (140.0, -12.0)]),
              ("j", [(142.0, -10.4), (146.4, -15.0), (146.2, -18.6), (145.0, -18.0), (142.4, -13.0)]),
              ("d", [(140.0, -19.0), (144.0, -19.0), (144.0, -24.6), (140.0, -24.6)]),
              (".", [(146.9, -9.2), (147.5, -9.2), (147.5, -9.8), (146.9, -9.7)])],
    "relief": [("^", [(141.0, -4.8), (145.0, -5.6), (147.8, -8.2), (148.4, -9.4), (146.8, -8.6),
                      (143.6, -6.6), (141.0, -5.8)]),
               ("h", [(144.6, -17.0), (147.6, -21.0), (150.0, -24.4), (147.6, -24.4), (145.4, -20.0)])],
}

NOMONHAN = {
    "id": "nomonhan", "cols": 48,
    "lon_min": 111.6, "lon_max": 126.0, "lat_min": 44.0, "lat_max": 52.8,
    "rivers": ["Argun’", "Hailar", "Herlen", "Onon", "Shilka", "Nen", "Songhua", "Heilong Jiang"],
    "lakes": ["Hulun Nuur"],
    "cities": cities("""
        hailar 119.73 49.21 2 JPN; Hailar; 海拉爾; 海拉尔
        arxan 119.94 47.18 1 JPN; Arxan; 阿爾山; 阿尔山
        ganjur 118.17 48.32 1 JPN; Ganjur Temple; 甘珠爾廟; 甘珠尔庙
        qiqihar 123.92 47.35 3 JPN; Tsitsihar; 齊齊哈爾; 齐齐哈尔
        baicheng 122.84 45.62 1 JPN; Paicheng; 白城; 白城
        changchun 125.32 43.99 3 JPN; Hsinking; 新京; 新京
        manzhouli 117.38 49.60 1 JPN; Manchouli; 滿洲里; 满洲里
        nomonhan 118.65 47.75 1 MNG; Nomonhan; 諾門罕; 诺门罕
        tamsag 117.30 47.25 2 MNG; Tamsagbulag; 塔木察格布拉格; 塔木察格布拉格
        choibalsan 114.53 48.07 3 MNG; Bayan Tumen; 巴彥圖門; 巴彦图门
        baruun_urt 113.28 46.68 1 MNG; Baruun-Urt; 西烏爾特; 西乌尔特
        borzya 116.52 50.39 2 RUS; Borzya; 博爾賈; 博尔贾
        chita 113.50 52.03 3 RUS; Chita; 赤塔; 赤塔
        nerchinsk 116.58 51.98 1 RUS; Nerchinsk; 尼布楚; 尼布楚
        mogocha 119.77 52.73 1 RUS; Mogocha; 莫戈恰; 莫戈恰
        nenjiang 125.20 49.18 1 JPN; Nunkiang; 嫩江; 嫩江
        genhe 121.50 50.78 1 JPN; Genhe; 根河; 根河
        xilinhot 116.07 44.10 1 JPN; Silinhot; 錫林浩特; 锡林浩特
        dashbalbar 114.40 49.55 1 MNG; Dashbalbar; 達希巴勒巴爾; 达希巴勒巴尔
    """),
    "cover": [("d", [(111.0, 46.4), (116.4, 46.6), (116.4, 43.8), (111.0, 43.8)]),
              (":", [(122.4, 48.6), (126.4, 48.6), (126.4, 43.8), (122.0, 43.8)]),
              ("f", [(119.8, 53.0), (125.0, 53.0), (124.2, 49.6), (120.6, 48.6)]),
              ("f", [(111.0, 53.0), (117.0, 53.0), (117.0, 51.6), (111.0, 50.4)])],
    "relief": [("h", [(119.8, 52.4), (123.4, 52.0), (122.4, 48.0), (120.4, 46.4), (119.6, 47.0), (120.8, 49.4)]),
               ("h", [(111.0, 52.6), (115.4, 52.8), (115.0, 51.0), (111.0, 50.2)])],
}

WEST_COAST = {
    "id": "west_coast", "cols": 44,
    "lon_min": -128.4, "lon_max": -110.8, "lat_min": 31.0, "lat_max": 50.4,
    "rivers": ["Columbia", "Sacramento", "San Joaquin", "Snake", "Colorado", "Willamette"],
    "lakes": ["Great Salt Lake"],
    "cities": cities("""
        vancouver -123.12 49.28 3 JPN
        victoria -123.75 48.55 1 JPN; Victoria; 維多利亞; 维多利亚
        ensenada -116.60 31.87 1 JPN; Ensenada; 恩瑟納達; 恩塞纳达
        seattle -122.33 47.61 3 USA
        portland -122.68 45.52 2 USA; Portland; 波特蘭; 波特兰
        spokane -117.43 47.66 1 USA; Spokane; 斯波坎; 斯波坎
        boise -116.20 43.62 1 USA; Boise; 博伊西; 博伊西
        medford -122.88 42.33 1 USA; Medford; 梅德福; 梅德福
        sacramento -121.49 38.58 2 USA; Sacramento; 沙加緬度; 萨克拉门托
        san_francisco -122.42 37.77 3 USA
        fresno -119.79 36.74 1 USA; Fresno; 弗雷斯諾; 弗雷斯诺
        los_angeles -118.24 34.05 4 USA
        san_diego -117.16 32.72 2 USA; San Diego; 聖地牙哥; 圣迭戈
        las_vegas -115.14 36.17 1 USA; Las Vegas; 拉斯維加斯; 拉斯维加斯
        reno -119.81 39.53 1 USA; Reno; 雷諾; 里诺
        salt_lake -111.89 40.76 2 USA; Salt Lake City; 鹽湖城; 盐湖城
        phoenix -112.07 33.45 2 USA
        kamloops -120.33 50.30 1 CAN; Kamloops; 坎盧普斯; 坎卢普斯
        lethbridge -112.84 49.70 1 CAN; Lethbridge; 萊斯布里奇; 莱斯布里奇
        nogales -111.00 31.10 1 MEX; Nogales; 諾加萊斯; 诺加莱斯
        great_falls -111.30 47.50 1 USA; Great Falls; 大瀑布城; 大瀑布城
    """),
    "cover": [("f", [(-125.0, 50.6), (-117.0, 50.6), (-121.4, 42.0), (-124.6, 39.4)]),
              (":", [(-122.4, 40.4), (-121.2, 40.2), (-118.8, 35.2), (-119.8, 35.2)]),
              ("d", [(-120.0, 42.0), (-110.6, 42.0), (-110.6, 31.0), (-116.6, 32.4), (-118.0, 35.6)])],
    "relief": [("^", [(-120.4, 40.0), (-119.6, 39.6), (-118.0, 36.2), (-118.8, 36.0), (-120.6, 38.8)]),
               ("^", [(-121.8, 49.0), (-120.8, 49.0), (-121.4, 44.0), (-122.0, 44.0)]),
               ("h", [(-124.2, 41.8), (-122.8, 41.8), (-121.0, 36.0), (-121.8, 36.0)]),
               ("^", [(-116.6, 47.8), (-114.0, 47.8), (-113.0, 44.4), (-115.4, 44.0)]),
               ("h", [(-113.6, 42.0), (-110.8, 43.0), (-110.8, 38.0), (-112.6, 37.6)])],
}

# 從洛磯山到大西洋。「高堡」與「紅色帝國」共用。
NORTH_AMERICA = {
    "id": "north_america", "cols": 68,
    "lon_min": -108.6, "lon_max": -62.6, "lat_min": 22.6, "lat_max": 50.4,
    "rivers": ["Mississippi", "Missouri", "Ohio", "Arkansas", "Rio Grande", "St. Lawrence", "Hudson",
               "Red", "Platte", "Tennessee"],
    "lakes": ["Lake Superior", "Lake Michigan", "Lake Huron", "Lake Erie", "Lake Ontario"],
    "cities": cities("""
        washington -77.04 38.91 4 USA
        new_york -74.01 40.71 4 USA
        philadelphia -75.17 39.95 2 USA; Philadelphia; 費城; 费城
        boston -71.06 42.36 2 USA
        norfolk -76.29 36.85 2 USA; Norfolk; 諾福克; 诺福克
        pittsburgh -80.00 40.44 2 USA; Pittsburgh; 匹茲堡; 匹兹堡
        detroit -83.05 42.33 2 USA
        chicago -87.63 41.88 3 USA
        st_louis -90.20 38.63 2 USA; St. Louis; 聖路易; 圣路易斯
        nashville -86.78 36.16 1 USA; Nashville; 納許維爾; 纳什维尔
        atlanta -84.39 33.75 2 USA
        charleston -79.93 32.78 1 USA; Charleston; 查爾斯頓; 查尔斯顿
        miami -80.19 25.76 2 USA
        new_orleans -90.07 29.95 2 USA; New Orleans; 紐奧良; 新奥尔良
        houston -95.37 29.76 2 USA
        dallas -96.80 32.78 2 USA
        kansas_city -94.58 39.10 1 USA; Kansas City; 堪薩斯城; 堪萨斯城
        minneapolis -93.27 44.98 2 USA
        omaha -95.93 41.26 1 USA; Omaha; 奧馬哈; 奥马哈
        denver -104.99 39.74 2 USA
        santa_fe -105.94 35.69 1 USA; Santa Fe; 聖塔菲; 圣菲
        rapid_city -103.23 44.08 1 USA; Rapid City; 拉皮德城; 拉皮德城
        amarillo -101.83 35.20 1 USA; Amarillo; 阿馬里洛; 阿马里洛
        ottawa -75.70 45.42 3 CAN; Ottawa; 渥太華; 渥太华
        toronto -79.38 43.65 2 CAN
        montreal -73.57 45.50 2 CAN
        halifax -63.58 44.65 2 CAN
        winnipeg -97.14 49.90 1 CAN
        sudbury -80.99 46.49 1 CAN; Sudbury; 薩德伯里; 萨德伯里
        havana -82.37 23.11 2 CUB
        monterrey -100.32 25.67 1 MEX
        fargo -96.79 46.88 1 USA; Fargo; 法戈; 法戈
        san_antonio -98.49 29.42 2 USA; San Antonio; 聖安東尼奧; 圣安东尼奥
    """),
    "cover": [(":", [(-102.0, 49.0), (-82.0, 43.0), (-81.0, 39.0), (-90.0, 36.0), (-101.0, 36.0)]),
              ("f", [(-96.0, 50.6), (-62.0, 50.6), (-66.0, 43.0), (-80.0, 45.2)]),
              ("f", [(-94.0, 34.6), (-77.0, 36.4), (-81.4, 30.4), (-94.0, 30.4)]),
              ("d", [(-108.8, 34.0), (-101.6, 33.0), (-100.0, 26.0), (-108.8, 26.0)]),
              ("s", [(-81.6, 26.8), (-80.4, 26.6), (-80.6, 25.2), (-81.2, 25.2)])],
    "relief": [("^", [(-108.6, 44.8), (-105.6, 44.4), (-105.2, 36.0), (-108.6, 36.0)]),
               ("h", [(-73.0, 44.6), (-71.0, 44.8), (-75.6, 41.0), (-79.0, 38.2), (-83.6, 34.8),
                      (-85.4, 34.8), (-81.6, 38.4), (-77.4, 41.8)]),
               ("h", [(-94.4, 37.4), (-91.0, 37.4), (-91.4, 34.8), (-94.8, 34.8)])],
}

# 廈門灣。一格兩公里，是所有戰區裡最小的一張。
KINMEN_1949 = {
    "id": "kinmen_1949", "cols": 48, "detail": "10m",
    "lon_min": 117.86, "lon_max": 118.84, "lat_min": 24.22, "lat_max": 24.82,
    "rivers": [],
    "cities": cities("""
        kinmen 118.32 24.43 3 TWN; Kinmen; 金門城; 金门城
        guningtou 118.30 24.48 1 TWN; Guningtou; 古寧頭; 古宁头
        taiwushan 118.41 24.46 2 TWN; Mount Taiwu; 太武山; 太武山
        shamei 118.42 24.50 1 TWN; Shamei; 沙美; 沙美
        lieyu 118.23 24.43 1 TWN; Lieyu; 烈嶼; 烈屿
        xiamen 118.10 24.47 3 CHN; Xiamen; 廈門; 厦门
        jimei 118.10 24.58 1 CHN; Jimei; 集美; 集美
        dadeng 118.33 24.56 1 CHN; Dadeng; 大嶝; 大嶝
        lianhe 118.44 24.60 1 CHN; Lianhe; 蓮河; 莲河
        weitou 118.57 24.53 1 CHN; Weitou; 圍頭; 围头
        tongan 118.15 24.73 2 CHN; Tong'an; 同安; 同安
        shijing 118.44 24.66 1 CHN; Shijing; 石井; 石井
        zhangzhougang 118.03 24.40 1 CHN; Songyu; 嵩嶼; 嵩屿
        shenhu 118.66 24.63 1 CHN; Shenhu; 深滬; 深沪
    """),
    "islets": [(118.23, 24.43), (118.33, 24.56), (118.24, 24.43), (118.30, 24.48)],
    "cover": [(":", [(117.8, 24.9), (118.9, 24.9), (118.9, 24.2), (117.8, 24.2)])],
    "relief": [("h", [(118.39, 24.475), (118.44, 24.475), (118.44, 24.445), (118.39, 24.445)]),
               ("h", [(117.86, 24.82), (118.08, 24.82), (118.02, 24.66), (117.86, 24.6)]),
               ("h", [(117.86, 24.42), (118.0, 24.38), (117.98, 24.22), (117.86, 24.22)])],
}

KOREA_1950 = {
    "id": "korea_1950", "cols": 40, "detail": "10m",
    "lon_min": 123.6, "lon_max": 131.6, "lat_min": 33.0, "lat_max": 42.8,
    "rivers": ["Yalu", "Han", "Namhan", "Nakdong", "Tumen"],
    "cities": cities("""
        pyongyang 125.75 39.02 3 PRK
        kaesong 126.55 37.97 1 PRK; Kaesong; 開城; 开城
        wonsan 127.44 39.15 2 PRK; Wonsan; 元山; 元山
        hamhung 127.54 39.83 2 PRK
        haeju 125.71 38.04 1 PRK; Haeju; 海州; 海州
        sinuiju 124.40 40.10 2 PRK; Sinuiju; 新義州; 新义州
        kanggye 126.60 40.97 1 PRK; Kanggye; 江界; 江界
        chongjin 129.78 41.80 1 PRK; Chongjin; 清津; 清津
        cheorwon 127.22 38.25 1 PRK; Cheorwon; 鐵原; 铁原
        seoul 126.98 37.57 3 KOR
        incheon 126.63 37.46 1 KOR; Incheon; 仁川; 仁川
        chuncheon 127.73 37.88 1 KOR; Chuncheon; 春川; 春川
        gangneung 128.88 37.75 1 KOR; Gangneung; 江陵; 江陵
        wonju 127.95 37.34 1 KOR; Wonju; 原州; 原州
        daejeon 127.38 36.35 2 KOR; Daejeon; 大田; 大田
        gunsan 126.74 35.97 1 KOR; Gunsan; 群山; 群山
        gwangju 126.85 35.16 1 KOR; Gwangju; 光州; 光州
        daegu 128.60 35.87 2 KOR; Daegu; 大邱; 大邱
        pohang 129.37 36.03 1 KOR; Pohang; 浦項; 浦项
        busan 129.08 35.18 3 KOR
        dandong 124.35 40.16 1 CHN; Andong; 安東; 安东
        fukuoka 130.40 33.59 2 JPN
        tonghua 125.94 41.73 1 CHN; Tonghua; 通化; 通化
        linjiang 126.92 41.95 1 CHN; Linjiang; 臨江; 临江
        yanji 129.51 42.80 1 CHN; Yanji; 延吉; 延吉
        fushun 123.95 41.88 1 CHN; Fushun; 撫順; 抚顺
    """),
    "cover": [(":", [(126.0, 37.8), (127.4, 37.6), (127.2, 34.8), (126.0, 34.8)]),
              (":", [(124.6, 40.0), (126.0, 39.6), (126.0, 38.4), (124.8, 38.4)]),
              (":", [(128.2, 36.2), (129.0, 36.0), (129.0, 35.0), (128.2, 35.2)])],
    "relief": [("h", [(126.4, 41.8), (129.4, 42.0), (128.4, 39.6), (129.6, 37.0), (129.2, 36.2),
                      (128.0, 36.4), (127.2, 38.6), (126.0, 40.0)]),
               ("^", [(126.8, 41.6), (128.8, 41.8), (128.4, 40.4), (127.0, 40.2)]),
               ("^", [(128.0, 38.6), (128.7, 38.0), (129.0, 37.0), (128.6, 37.0), (128.0, 38.0)]),
               ("h", [(127.4, 35.8), (128.0, 35.8), (127.9, 35.2), (127.4, 35.2)])],
}

# 柏林市區與近郊，一格不到一公里半。柏林圍牆兩邊各一關。
BERLIN_1961 = {
    "id": "berlin_1961", "cols": 48,
    "lon_min": 12.80, "lon_max": 14.00, "lat_min": 52.24, "lat_max": 52.80,
    "rivers": ["Spree"],
    "cities": cities("""
        checkpoint_charlie 13.391 52.508 1 USA; Checkpoint Charlie; 查理檢查哨; 查理检查站
        kreuzberg 13.40 52.485 2 USA; Kreuzberg; 克羅伊茨貝格; 克罗伊茨贝格
        tempelhof 13.38 52.455 2 USA; Tempelhof; 滕珀爾霍夫; 滕珀尔霍夫
        zehlendorf 13.25 52.43 1 USA; Zehlendorf; 策倫多夫; 策伦多夫
        charlottenburg 13.30 52.515 3 GBR; Charlottenburg; 夏洛滕堡; 夏洛滕堡
        spandau 13.20 52.535 2 GBR; Spandau; 施潘道; 施潘道
        tegel 13.29 52.575 2 FRA; Tegel; 泰格爾; 泰格尔
        wedding 13.36 52.55 1 FRA; Wedding; 威丁; 威丁
        mitte 13.42 52.525 3 DDR; Mitte; 米特; 米特
        pankow 13.41 52.575 2 DDR; Pankow; 潘科; 潘科
        treptow 13.48 52.485 1 DDR; Treptow; 特雷普托; 特雷普托
        kopenick 13.58 52.445 1 DDR; Kopenick; 科佩尼克; 科佩尼克
        schonefeld 13.50 52.38 1 DDR; Schonefeld; 舍訥費爾德; 舍讷费尔德
        karlshorst 13.54 52.49 2 RUS; Karlshorst; 卡爾斯霍斯特; 卡尔斯霍斯特
        bernau 13.59 52.68 2 RUS; Bernau; 貝爾瑙; 贝尔瑙
        potsdam 13.06 52.40 2 RUS; Potsdam; 波茨坦; 波茨坦
        wunsdorf 13.47 52.27 2 RUS; Wunsdorf; 溫斯多夫; 温斯多夫
        oranienburg 13.24 52.75 1 DDR; Oranienburg; 奧拉寧堡; 奥拉宁堡
        nauen 12.88 52.61 1 DDR; Nauen; 瑙恩; 瑙恩
        strausberg 13.88 52.58 1 DDR; Strausberg; 施特勞斯貝格; 施特劳斯贝格
    """),
    "cover": [(":", [(12.8, 52.8), (14.0, 52.8), (14.0, 52.24), (12.8, 52.24)]),
              ("f", [(13.18, 52.52), (13.27, 52.52), (13.25, 52.44), (13.17, 52.44)]),
              ("f", [(13.55, 52.45), (13.8, 52.47), (13.8, 52.36), (13.6, 52.36)]),
              ("f", [(13.2, 52.72), (13.55, 52.72), (13.5, 52.62), (13.25, 52.61)]),
              (".", [(13.26, 52.57), (13.52, 52.57), (13.52, 52.46), (13.26, 52.46)])],
    "relief": [],
}

MIDDLE_EAST = {
    "id": "middle_east", "cols": 52,
    "lon_min": 29.4, "lon_max": 52.4, "lat_min": 27.0, "lat_max": 38.4,
    "rivers": ["Euphrates", "Tigris", "Nile", "Suez Canal", "Damietta Branch", "Rosetta Branch", "Jordan"],
    "cities": cities("""
        beirut 35.50 33.89 2 FRA
        nicosia 33.38 35.18 2 GBR
        port_said 32.30 31.26 2 EGY
        alexandria 29.92 31.20 2 EGY
        cairo 31.24 30.04 3 EGY
        suez 32.55 29.97 1 LGN
        haifa 34.99 32.79 1 LGN
        jerusalem 35.21 31.78 2 LGN
        damascus 36.29 33.51 2 LGN
        amman 35.93 31.95 1 LGN; Amman; 安曼; 安曼
        homs 36.72 34.73 1 LGN; Homs; 荷姆斯; 霍姆斯
        aleppo 37.16 36.20 2 LGN; Aleppo; 阿勒坡; 阿勒颇
        deir_ez_zor 40.14 35.34 1 LGN; Deir ez-Zor; 代爾祖爾; 代尔祖尔
        rutba 40.28 33.04 1 LGN; Rutba; 魯特巴; 鲁特巴
        mosul 43.13 36.34 2 LGN; Mosul; 摩蘇爾; 摩苏尔
        kirkuk 44.39 35.47 1 LGN; Kirkuk; 基爾庫克; 基尔库克
        baghdad 44.37 33.32 4 LGN
        basra 47.78 30.51 2 LGN
        kuwait 47.98 29.37 2 LGN; Kuwait City; 科威特城; 科威特城
        hail 41.69 27.52 1 SAU; Ha'il; 哈伊勒; 哈伊勒
        tabuk 36.57 28.38 1 SAU; Tabuk; 塔布克; 塔布克
        dhahran 50.10 27.10 2 SAU; Dhahran; 達蘭; 达兰
        adana 35.32 37.00 2 TUR; Adana; 阿達納; 阿达纳
        diyarbakir 40.23 37.91 1 TUR; Diyarbakir; 迪亞巴克爾; 迪亚巴克尔
        ahvaz 48.67 31.32 1 IRN; Ahvaz; 阿瓦士; 阿瓦士
        arar 41.02 30.98 1 SAU; Arar; 阿拉爾; 阿尔阿尔
        hafar 45.96 28.43 1 SAU; Hafar al-Batin; 哈費爾巴廷; 哈费尔巴廷
        kermanshah 47.07 34.31 2 IRN; Kermanshah; 克爾曼沙赫; 克尔曼沙赫
        gaziantep 37.38 37.07 1 TUR; Gaziantep; 加濟安泰普; 加济安泰普
    """),
    "cover": [("d", [(29.0, 34.8), (36.0, 33.6), (40.0, 35.2), (48.8, 30.6), (52.6, 30.0), (52.6, 26.8), (29.0, 26.8)]),
              (":", [(43.0, 34.6), (45.4, 34.2), (48.4, 30.8), (47.0, 30.6), (44.0, 32.4)]),
              (":", [(30.0, 31.6), (32.4, 31.6), (31.4, 29.8), (30.6, 30.2)]),
              (":", [(34.4, 33.2), (35.6, 33.2), (35.3, 31.4), (34.4, 31.4)])],
    "relief": [("h", [(35.6, 34.6), (36.3, 34.6), (35.9, 33.0), (35.4, 33.0)]),
               ("^", [(29.4, 37.6), (34.6, 37.6), (34.4, 36.9), (32.0, 36.6), (29.4, 36.6)]),
               ("^", [(42.6, 38.4), (46.0, 38.4), (49.6, 33.4), (51.4, 31.6), (50.4, 31.0), (46.0, 35.2), (43.4, 37.4)]),
               ("^", [(33.4, 29.2), (34.4, 29.2), (34.3, 28.0), (33.8, 28.0)])],
}

SIBERIA = {
    "id": "siberia", "cols": 54,
    "lon_min": 98.0, "lon_max": 143.4, "lat_min": 42.4, "lat_max": 64.0,
    "rivers": ["Lena", "Amur", "Aldan", "Angara", "Shilka", "Zeya", "Vitim", "Ussuri", "Songhua", "Selenga"],
    "lakes": ["Lake Baikal"],
    "cities": cities("""
        vladivostok 131.89 43.12 3 RUS
        khabarovsk 135.07 48.48 2 RUS
        komsomolsk 137.01 50.55 1 RUS; Komsomolsk; 共青城; 共青城
        sovgavan 140.25 48.97 1 RUS; Sovetskaya Gavan; 蘇維埃港; 苏维埃港
        irkutsk 104.30 52.29 3 RUS
        blagoveshchensk 127.53 50.27 1 LGN; Blagoveshchensk; 海蘭泡; 布拉戈维申斯克
        tynda 124.71 55.15 2 LGN; Tynda; 滕達; 滕达
        chita 113.50 52.03 2 LGN; Chita; 赤塔; 赤塔
        ulan_ude 107.58 51.83 1 LGN; Ulan-Ude; 烏蘭烏德; 乌兰乌德
        yakutsk 129.73 62.03 3 LGN
        bratsk 101.61 56.15 1 LGN; Bratsk; 布拉茨克; 布拉茨克
        ust_kut 105.77 56.79 1 LGN; Ust-Kut; 烏斯季庫特; 乌斯季库特
        bodaybo 114.19 57.85 1 LGN; Bodaybo; 博代博; 博代博
        neryungri 124.72 56.66 1 LGN; Neryungri; 涅留恩格里; 涅留恩格里
        okhotsk 143.10 59.38 1 LGN; Okhotsk; 鄂霍次克; 鄂霍次克
        ayan 138.17 56.46 1 LGN; Ayan; 阿揚; 阿扬
        mirny 113.96 62.54 1 LGN; Mirny; 和平城; 米尔内
        harbin 126.53 45.80 3 CHN
        qiqihar 123.92 47.35 2 CHN; Tsitsihar; 齊齊哈爾; 齐齐哈尔
        hailar 119.73 49.21 1 CHN; Hailar; 海拉爾; 海拉尔
        ulaanbaatar 106.91 47.92 2 MNG
        sapporo 141.35 43.06 2 JPN
        nenjiang 125.20 49.18 1 CHN; Nenjiang; 嫩江; 嫩江
        mudanjiang 129.60 44.58 1 CHN; Mudanjiang; 牡丹江; 牡丹江
        jiamusi 130.32 46.80 1 CHN; Jiamusi; 佳木斯; 佳木斯
        moron 100.16 49.64 1 MNG; Moron; 木倫; 木伦
        choibalsan 114.53 48.07 1 MNG; Choibalsan; 喬巴山; 乔巴山
    """),
    "cover": [("f", [(98.0, 64.0), (143.6, 64.0), (143.6, 46.0), (130.0, 43.0), (126.0, 50.0), (98.0, 50.6)]),
              ("t", [(98.0, 64.2), (143.6, 64.2), (143.6, 61.4), (98.0, 62.6)]),
              (":", [(122.6, 48.6), (131.0, 47.8), (128.0, 43.6), (123.0, 43.6)]),
              ("d", [(98.0, 47.0), (114.0, 47.0), (114.0, 42.4), (98.0, 42.4)])],
    "relief": [("h", [(108.0, 56.0), (130.0, 57.0), (134.0, 54.6), (120.0, 52.4), (108.0, 51.0)]),
               ("^", [(116.0, 57.2), (122.0, 57.4), (122.0, 56.0), (116.0, 55.8)]),
               ("^", [(134.0, 61.8), (141.0, 60.6), (138.6, 57.2), (134.4, 59.0)]),
               ("h", [(135.0, 47.6), (138.6, 49.6), (136.6, 44.6), (133.8, 43.6)])],
}

GREENLAND = {
    "id": "greenland", "cols": 50,
    "lon_min": -74.0, "lon_max": -11.6, "lat_min": 58.8, "lat_max": 79.4,
    "rivers": [],
    "cities": cities("""
        reykjavik -21.90 64.14 3 USA
        akureyri -18.09 65.68 1 USA; Akureyri; 阿克雷里; 阿克雷里
        iqaluit -68.52 63.75 2 CAN
        pangnirtung -65.71 66.15 1 CAN; Pangnirtung; 潘納唐; 庞纳唐
        nuuk -51.72 64.18 3 LGN
        qaqortoq -46.03 60.72 1 LGN; Qaqortoq; 卡科爾托克; 卡科尔托克
        paamiut -49.67 61.99 1 LGN; Paamiut; 帕繆特; 帕缪特
        kangerlussuaq -50.71 67.01 2 LGN; Kangerlussuaq; 康克魯斯瓦格; 康克鲁斯瓦格
        ilulissat -51.10 69.22 1 LGN; Ilulissat; 伊盧利薩特; 伊卢利萨特
        upernavik -56.15 72.79 1 LGN; Upernavik; 烏佩納維克; 乌佩纳维克
        thule -68.70 76.53 3 LGN; Thule Air Base; 圖勒空軍基地; 图勒空军基地
        camp_century -61.13 77.17 2 LGN; Camp Century; 世紀營; 世纪营
        tasiilaq -37.64 65.61 1 LGN; Tasiilaq; 塔西拉克; 塔西拉克
        ittoqqortoormiit -21.97 70.48 1 LGN; Ittoqqortoormiit; 伊托科爾托米特; 伊托科尔托米特
        summit -38.46 72.58 1 LGN; Summit Camp; 頂峰營地; 顶峰营地
    """),
    "cover": [("t", [(-74.5, 80.0), (-11.0, 80.0), (-11.0, 58.0), (-74.5, 58.0)]),
              # 冰蓋。
              ("*", [(-60.0, 78.6), (-26.0, 79.2), (-28.0, 72.0), (-41.0, 66.4), (-45.0, 62.0),
                     (-48.0, 64.4), (-48.6, 68.6), (-53.0, 73.6)])],
    "relief": [("h", [(-24.0, 66.0), (-14.0, 66.0), (-14.0, 64.6), (-20.0, 64.4)]),
               ("^", [(-32.0, 70.0), (-25.0, 70.6), (-25.0, 68.6), (-32.0, 67.8)])],
}

SOUTH_AMERICA = {
    "id": "south_america", "cols": 48,
    "lon_min": -82.0, "lon_max": -34.0, "lat_min": -36.0, "lat_max": 12.6,
    "rivers": ["Amazonas", "Paraná", "Orinoco", "Madeira", "Negro", "São  Francisco",
               "Tocantins", "Magdalena", "Xingu", "Tapajós"],
    "islets": [(-79.5, 8.76)],   # 巴拿馬地峽
    "cities": cities("""
        rio -43.17 -22.91 4 BRA
        sao_paulo -46.63 -23.55 3 BRA
        brasilia -47.88 -15.79 3 BRA
        salvador -38.50 -12.97 2 BRA
        recife -34.88 -8.05 2 BRA
        porto_alegre -51.23 -30.03 1 BRA
        buenos_aires -58.38 -34.60 3 ARG
        cordoba_ar -64.18 -31.42 1 ARG
        belem -48.50 -1.45 2 LGN
        manaus -60.03 -3.10 4 LGN
        porto_velho -63.90 -8.76 1 LGN; Porto Velho; 韋柳港; 韦柳港
        cuiaba -56.10 -15.60 1 LGN; Cuiaba; 庫亞巴; 库亚巴
        santarem -54.71 -2.44 1 LGN; Santarem; 聖塔倫; 圣塔伦
        iquitos -73.25 -3.75 1 LGN; Iquitos; 伊基托斯; 伊基托斯
        la_paz -68.15 -16.50 2 LGN
        asuncion -57.58 -25.26 1 LGN
        lima -77.04 -12.05 2 LGN
        cusco -71.97 -13.53 1 LGN
        quito -78.47 -0.18 2 LGN
        bogota -74.07 4.71 3 LGN
        caracas -66.90 10.49 3 LGN
        ciudad_bolivar -63.55 8.12 1 LGN; Ciudad Bolivar; 玻利瓦爾城; 玻利瓦尔城
        cayenne -52.33 4.92 1 FRA; Cayenne; 開雲; 卡宴
        panama -79.52 8.98 2 USA
        santiago -70.67 -33.45 2 CHL
        antofagasta -70.40 -23.65 1 CHL
        salta -65.41 -24.79 1 ARG; Salta; 薩爾塔; 萨尔塔
        montevideo -56.16 -34.90 2 URY; Montevideo; 蒙特維多; 蒙得维的亚
    """),
    "cover": [("j", [(-79.0, 8.0), (-60.0, 7.0), (-50.0, 3.0), (-46.0, -3.0), (-52.0, -11.0), (-64.0, -13.0), (-76.0, -10.0)]),
              # 1990 年代真的有的幾條公路：BR-163、BR-364 與 319、BR-174 往加拉加斯、貝倫—巴西利亞。
              *road([(-56.1, -15.6), (-55.5, -9.0), (-54.8, -2.6)]),
              *road([(-56.1, -15.6), (-60.5, -13.0), (-63.9, -8.8), (-60.4, -3.3)]),
              *road([(-60.0, -3.0), (-61.0, 2.8), (-61.8, 6.0), (-63.6, 8.2)]),
              *road([(-48.2, -13.0), (-47.6, -5.5), (-48.4, -1.6)]),
              (":", [(-55.0, -20.0), (-44.0, -20.0), (-50.0, -31.0), (-64.0, -36.0), (-65.0, -30.0)]),
              ("d", [(-72.0, -17.0), (-68.6, -18.0), (-69.0, -29.0), (-71.6, -29.0)])],
    "relief": [("^", [(-79.6, 2.0), (-76.0, 6.8), (-72.8, 8.0), (-74.6, 2.0), (-77.6, -5.0), (-74.0, -11.0),
                      (-66.6, -16.0), (-65.6, -24.0), (-69.4, -35.0), (-70.6, -33.0), (-68.6, -20.0),
                      (-73.6, -15.4), (-79.0, -7.0)]),
               ("h", [(-48.0, -14.0), (-41.0, -12.0), (-42.0, -21.6), (-47.0, -21.6)]),
               ("h", [(-66.0, 6.0), (-60.0, 6.4), (-60.0, 3.6), (-66.0, 3.0)])],
}

ANTARCTICA = {
    "id": "antarctica", "cols": 54, "polar": True, "islets": [(-59.5, -64.97), (-68.13, -67.57)],
    # 投影平面上的範圍：以極點為原點，單位是緯度的度數，0 度經線朝上。
    "lon_min": -35.0, "lon_max": 31.0, "lat_min": -28.0, "lat_max": 27.0,
    "rivers": [],
    "cities": cities("""
        ushuaia -68.30 -54.80 2 USA; Ushuaia; 烏斯懷亞; 乌斯怀亚
        rothera -68.13 -67.57 1 GBR; Rothera Station; 羅瑟拉站; 罗瑟拉站
        esperanza -57.00 -63.40 1 GBR; Hope Bay; 希望灣; 希望湾
        halley -26.21 -75.57 1 GBR; Halley Station; 哈雷站; 哈雷站
        mcmurdo 166.67 -77.85 3 USA; McMurdo Station; 麥克默多站; 麦克默多站
        siple -149.00 -81.65 1 USA; Siple Dome; 賽普爾冰穹; 赛普尔冰穹
        pole 0.00 -89.60 2 RUS; South Pole; 南極點; 南极点
        vostok 106.84 -78.46 4 RUS; Vostok Base; 東方站; 东方站
        dome_a 77.35 -80.37 1 RUS; Dome A; 冰穹 A; 冰穹 A
        dome_c 123.35 -75.10 1 RUS; Dome C; 冰穹 C; 冰穹 C
        mirny_station 93.01 -66.55 2 RUS; Mirny Station; 和平站; 和平站
        casey 110.53 -66.28 1 RUS; Casey Station; 凱西站; 凯西站
        davis 77.97 -68.58 1 RUS; Davis Station; 戴維斯站; 戴维斯站
        molodyozhnaya 45.85 -67.67 1 RUS; Molodyozhnaya; 青年站; 青年站
        novolazarevskaya 11.87 -70.77 1 RUS; Novolazarevskaya; 新拉扎列夫站; 新拉扎列夫站
        dumont 140.00 -66.66 1 RUS; Dumont d'Urville; 迪蒙迪爾維爾站; 迪蒙迪维尔站
        vinson -85.62 -78.53 1 RUS; Vinson Massif; 文森山; 文森山
        russkaya -136.86 -74.76 1 RUS; Russkaya; 俄羅斯站; 俄罗斯站
    """),
    "cover": [("t", [(a, -50) for a in range(0, 360, 15)]),
              # 高原上的冰隙區，車子進不去。
              ("*", [(20, -84), (50, -82), (65, -77), (40, -74), (22, -77)]),
              ("*", [(125, -84), (150, -86), (152, -80), (138, -74), (128, -78)]),
              ("*", [(-140, -86), (-105, -85), (-108, -79), (-130, -78)])],
    "relief": [("^", [(168, -72), (164, -74), (161, -78), (170, -83.5), (178, -83), (165, -80), (163, -78)]),
               ("^", [(-88, -77.5), (-82, -77.5), (-80, -80), (-88, -80)]),
               ("h", [(-66, -67), (-62, -66), (-64, -72), (-70, -72)]),
               ("h", [(60, -70), (72, -73), (68, -77), (55, -74)])],
}

# 沒落行動。美軍從奄美大島出發；朝鮮與滿洲的一角還在日本手上，海參崴是蘇聯的。
JAPAN_1945 = {
    "id": "japan_1945", "cols": 46, "detail": "10m",
    "lon_min": 128.0, "lon_max": 146.0, "lat_min": 28.0, "lat_max": 46.0,
    "rivers": ["Ishikari", "Tone", "Mogami", "Nakdong", "Ussuri"],
    "cities": cities("""
        amami 129.50 28.38 2 USA; Amami Oshima; 奄美大島; 奄美大岛
        kikaijima 130.60 28.82 1 GBR; Kikaijima; 喜界島; 喜界岛
        kagoshima 130.56 31.59 2 JPN; Kagoshima; 鹿兒島; 鹿儿岛
        miyazaki 131.42 31.91 1 JPN; Miyazaki; 宮崎; 宫崎
        kumamoto 130.71 32.80 2 JPN; Kumamoto; 熊本; 熊本
        nagasaki 129.87 32.75 2 JPN; Nagasaki; 長崎; 长崎
        fukuoka 130.40 33.59 2 JPN
        oita 131.61 33.24 1 JPN; Oita; 大分; 大分
        hiroshima 132.46 34.40 2 JPN; Hiroshima; 廣島; 广岛
        matsue 133.05 35.47 1 JPN; Matsue; 松江; 松江
        okayama 133.93 34.66 1 JPN; Okayama; 岡山; 冈山
        matsuyama 132.77 33.84 1 JPN; Matsuyama; 松山; 松山
        kochi 133.53 33.56 1 JPN; Kochi; 高知; 高知
        osaka 135.50 34.69 3 JPN
        maizuru 135.33 35.47 1 JPN; Maizuru; 舞鶴; 舞鹤
        nagoya 136.90 35.18 3 JPN; Nagoya; 名古屋; 名古屋
        kanazawa 136.66 36.56 1 JPN; Kanazawa; 金澤; 金泽
        shizuoka 138.38 34.98 1 JPN; Shizuoka; 靜岡; 静冈
        nagano 138.20 36.60 1 JPN; Nagano; 長野; 长野
        tokyo 139.69 35.69 4 JPN
        mito 140.47 36.37 1 JPN; Mito; 水戶; 水户
        niigata 139.04 37.90 2 JPN; Niigata; 新潟; 新潟
        sendai 140.87 38.27 2 JPN
        akita 140.10 39.72 1 JPN; Akita; 秋田; 秋田
        aomori 140.74 40.82 1 JPN; Aomori; 青森; 青森
        hakodate 140.73 41.77 1 JPN; Hakodate; 函館; 函馆
        sapporo 141.35 43.06 2 JPN
        kushiro 144.38 42.98 1 JPN; Kushiro; 釧路; 钏路
        wakkanai 141.67 45.41 1 JPN; Wakkanai; 稚內; 稚内
        busan 129.08 35.18 2 JPN
        gangneung 128.90 37.75 1 JPN
        chongjin 129.78 41.80 1 JPN; Chongjin; 清津; 清津
        mudanjiang 129.60 44.58 2 JPN; Mutanchiang; 牡丹江; 牡丹江
        vladivostok 131.89 43.12 3 RUS
    """),
    # 真實的奄美大島只有一格大；它要當整支登陸部隊的集結地，所以畫大一點。
    "islets": [(129.5, 28.38), (129.2, 28.38), (129.8, 28.38), (129.35, 28.6), (129.65, 28.6), (129.35, 28.16),
               (129.65, 28.16), (129.05, 28.16), (129.95, 28.6), (129.5, 28.82), (129.8, 28.82),
               (130.6, 28.82), (130.75, 29.04), (130.45, 29.04), (130.9, 28.82)],
    "cover": [("f", [(127.5, 46.5), (146.5, 46.5), (146.5, 39.0), (127.5, 39.0)]),
              (":", [(139.0, 36.4), (140.6, 36.4), (140.6, 35.4), (139.2, 35.4)]),
              (":", [(135.2, 34.9), (137.2, 35.4), (137.2, 34.7), (135.2, 34.5)]),
              (":", [(141.0, 43.6), (142.2, 43.6), (142.0, 42.8), (141.0, 42.9)]),
              (":", [(130.3, 33.5), (130.9, 33.5), (130.9, 32.7), (130.3, 32.7)])],
    "relief": [("^", [(137.2, 36.9), (138.0, 36.9), (138.6, 35.4), (137.6, 35.4)]),
               ("^", [(142.4, 43.9), (143.2, 43.8), (143.1, 42.5), (142.5, 42.6)]),
               ("h", [(138.4, 37.3), (140.4, 40.4), (141.2, 40.3), (140.2, 37.2), (139.0, 36.6)]),
               ("h", [(131.8, 35.0), (134.8, 35.4), (134.8, 34.9), (132.0, 34.6)]),
               ("h", [(133.0, 34.0), (134.4, 34.1), (134.2, 33.7), (133.0, 33.6)]),
               ("h", [(130.9, 33.0), (131.4, 33.0), (131.3, 32.0), (130.9, 32.1)]),
               ("h", [(135.5, 34.4), (136.3, 34.4), (136.0, 33.7), (135.5, 33.8)]),
               ("h", [(128.0, 38.6), (128.8, 37.4), (128.8, 36.2), (128.0, 36.2)])],
}

# 1940 年 4 月 9 日的威瑟演習：丹麥、挪威與它們旁邊的瑞典。
NORWAY_1940 = {
    "id": "norway_1940", "cols": 40,
    "lon_min": 3.4, "lon_max": 22.0, "lat_min": 53.6, "lat_max": 69.8,
    "rivers": ["Elbe", "Glomma"],
    "cities": cities("""
        kiel 10.13 54.32 2 DEU; Kiel; 基爾; 基尔
        rostock 12.13 54.09 1 DEU
        flensburg 9.43 54.78 1 DEU; Flensburg; 弗倫斯堡; 弗伦斯堡
        copenhagen 12.57 55.68 2 DNK
        aarhus 10.20 56.16 1 DNK
        aalborg 9.92 57.05 1 DNK; Aalborg; 奧爾堡; 奥尔堡
        oslo 10.75 59.91 3 NOR
        kristiansand 8.00 58.15 1 NOR; Kristiansand; 克里斯蒂安桑; 克里斯蒂安桑
        stavanger 5.73 58.97 1 NOR; Stavanger; 斯塔萬格; 斯塔万格
        bergen 5.32 60.39 2 NOR; Bergen; 卑爾根; 卑尔根
        lillehammer 10.47 61.12 1 NOR; Lillehammer; 利勒哈默爾; 利勒哈默尔
        andalsnes 7.69 62.57 1 NOR; Andalsnes; 翁達爾斯內斯; 翁达尔斯内斯
        trondheim 10.40 63.43 2 NOR
        namsos 11.50 64.47 1 NOR; Namsos; 納姆索斯; 纳姆索斯
        mosjoen 13.19 65.84 1 NOR; Mosjoen; 莫舍恩; 莫舍恩
        bodo 14.40 67.28 1 NOR; Bodo; 博德; 博德
        narvik 17.43 68.44 2 NOR
        gothenburg 11.97 57.71 2 SWE
        malmo 13.00 55.60 1 SWE; Malmo; 馬爾默; 马尔默
        stockholm 18.07 59.33 3 SWE
        ostersund 14.64 63.18 1 SWE; Ostersund; 厄斯特松德; 厄斯特松德
        sundsvall 17.31 62.39 1 SWE; Sundsvall; 松茲瓦爾; 松兹瓦尔
        kiruna 20.23 67.86 1 SWE; Kiruna; 基律納; 基律纳
    """),
    "cover": [("f", [(9.5, 58.4), (19.0, 58.4), (22.0, 66.0), (16.0, 66.0), (12.5, 61.5)]),
              ("t", [(14.0, 67.0), (22.0, 66.0), (22.0, 69.9), (15.0, 69.9)])],
    "relief": [("^", [(6.6, 59.4), (8.6, 59.6), (9.2, 61.4), (9.0, 62.4), (7.4, 62.0), (6.4, 61.0)]),
               ("^", [(13.4, 64.2), (14.6, 64.4), (17.4, 67.4), (18.6, 68.2), (17.2, 68.0), (15.0, 66.4)]),
               ("h", [(9.2, 61.6), (12.6, 61.6), (13.6, 64.4), (11.6, 64.0), (9.8, 62.8)])],
}

# 1941 年 4 月：南斯拉夫政變之後十天。希臘北邊是保加利亞，西邊的阿爾巴尼亞在義大利手上。
BALKANS_1941 = {
    "id": "balkans_1941", "cols": 48,
    "lon_min": 14.2, "lon_max": 29.4, "lat_min": 34.6, "lat_max": 47.6,
    "rivers": ["Danube", "Sava", "Maritsa", "Drina"],
    "cities": cities("""
        graz 15.44 47.07 1 DEU; Graz; 格拉茨; 格拉茨
        timisoara 21.23 45.75 2 DEU; Timisoara; 蒂米什瓦拉; 蒂米什瓦拉
        craiova 23.80 44.32 1 DEU; Craiova; 克拉約瓦; 克拉约瓦
        blagoevgrad 23.10 42.02 1 DEU; Gorna Dzhumaya; 上朱馬亞; 上朱马亚
        sofia 23.32 42.70 2 BGR
        plovdiv 24.75 42.14 1 BGR; Plovdiv; 普羅夫迪夫; 普罗夫迪夫
        varna 27.91 43.21 1 BGR; Varna; 瓦爾納; 瓦尔纳
        pecs 18.23 46.07 1 HUN; Pecs; 佩奇; 佩奇
        szeged 20.15 46.25 1 HUN; Szeged; 塞格德; 塞格德
        bucharest 26.10 44.43 2 ROU
        tirana 19.82 41.33 1 ITA; Tirana; 地拉那; 地拉那
        gjirokaster 20.14 40.08 1 ITA; Gjirokaster; 吉諾卡斯特; 吉诺卡斯特
        taranto 17.24 40.47 1 ITA
        rhodes 28.20 36.40 1 ITA; Rhodes; 羅得島; 罗得岛
        zagreb 15.98 45.81 2 SRB; Zagreb; 札格雷布; 萨格勒布
        split 16.44 43.51 1 SRB
        banja_luka 17.19 44.77 1 SRB; Banja Luka; 巴尼亞盧卡; 巴尼亚卢卡
        sarajevo 18.41 43.86 2 SRB; Sarajevo; 塞拉耶佛; 萨拉热窝
        novi_sad 19.84 45.25 1 SRB; Novi Sad; 諾維薩德; 诺维萨德
        belgrade 20.46 44.80 3 SRB
        nis 21.90 43.32 1 SRB; Nis; 尼什; 尼什
        podgorica 19.26 42.44 1 SRB; Podgorica; 波德戈里察; 波德戈里察
        skopje 21.43 42.00 1 SRB; Skopje; 斯科普里; 斯科普里
        thessaloniki 22.94 40.64 2 GRC; Thessaloniki; 塞薩洛尼基; 塞萨洛尼基
        kavala 24.40 40.94 1 GRC; Kavala; 卡瓦拉; 卡瓦拉
        ioannina 20.85 39.66 1 GRC; Ioannina; 約阿尼納; 约阿尼纳
        larissa 22.42 39.64 1 GRC; Larissa; 拉里薩; 拉里萨
        athens 23.73 37.98 3 GRC
        patras 21.73 38.25 1 GRC; Patras; 帕特雷; 帕特雷
        kalamata 22.11 37.04 1 GRC
        chania 24.02 35.51 2 GBR
        heraklion 25.13 35.34 1 GBR
        istanbul 28.98 41.01 3 TUR
        izmir 27.14 38.42 2 TUR
    """),
    "islets": [(28.1, 36.3), (23.9, 35.45), (24.3, 35.35), (24.7, 35.3), (25.1, 35.25), (25.5, 35.15)],
    "cover": [("f", [(16.0, 45.2), (19.0, 45.0), (20.2, 43.4), (18.6, 43.0), (16.6, 44.2)])],
    "relief": [("^", [(15.4, 44.6), (16.4, 44.4), (19.0, 42.9), (20.4, 42.2), (19.6, 42.3), (17.4, 43.4)]),
               ("^", [(20.7, 40.6), (21.5, 40.0), (21.8, 38.9), (21.3, 38.9), (20.9, 39.7)]),
               ("^", [(23.2, 41.6), (24.8, 41.6), (24.8, 41.9), (23.2, 41.9)]),
               ("h", [(20.4, 43.8), (23.0, 43.6), (23.0, 41.4), (20.8, 41.0)]),
               ("h", [(21.6, 38.0), (22.6, 38.0), (22.6, 37.2), (21.8, 37.2)])],
}

# 1945 年 4 月 1 日的沖繩。美軍前一週先拿下了慶良間群島，奄美群島還在日本手上。
OKINAWA_1945 = {
    "id": "okinawa_1945", "cols": 48, "detail": "10m",
    "lon_min": 126.5, "lon_max": 130.3, "lat_min": 25.7, "lat_max": 28.7,
    "cities": cities("""
        kerama 127.31 26.19 1 USA; Kerama Islands; 慶良間群島; 庆良间群岛
        kumejima 126.78 26.34 1 GBR; Kumejima; 久米島; 久米岛
        naha 127.70 26.21 3 JPN; Naha; 那霸; 那霸
        itoman 127.67 26.10 1 JPN; Itoman; 絲滿; 丝满
        kadena 127.77 26.36 1 JPN; Kadena; 嘉手納; 嘉手纳
        ishikawa 127.83 26.44 1 JPN; Ishikawa; 石川; 石川
        nago 127.98 26.59 2 JPN; Nago; 名護; 名护
        kunigami 128.20 26.77 1 JPN; Kunigami; 國頭; 国头
        ie_shima 127.79 26.72 1 JPN; Ie Shima; 伊江島; 伊江岛
        okinoerabu 128.60 27.37 1 JPN; Okinoerabu; 沖永良部島; 冲永良部岛
        tokunoshima 128.95 27.78 1 JPN; Tokunoshima; 德之島; 德之岛
        amami 129.50 28.38 2 JPN; Amami Oshima; 奄美大島; 奄美大岛
    """),
    # 慶良間要停得下一支軍隊的後勤。
    "islets": [(127.31, 26.19), (127.23, 26.19), (127.39, 26.19), (127.27, 26.25), (127.35, 26.25), (127.27, 26.12),
               (127.35, 26.12), (127.19, 26.12), (127.19, 26.25), (127.23, 26.05), (127.79, 26.72), (126.78, 26.34), (126.70, 26.34), (126.86, 26.34)],
    "cover": [("j", [(127.9, 26.55), (128.4, 26.55), (128.4, 27.0), (127.9, 27.0)]),
              ("j", [(129.1, 28.0), (130.0, 28.0), (130.0, 28.7), (129.1, 28.7)])],
    "relief": [("h", [(127.66, 26.18), (127.84, 26.18), (127.84, 26.28), (127.66, 26.28)])],
}

THEATRES = [
    BARBAROSSA_1941, LENINGRAD_1941, STALINGRAD_1942, MOSCOW, CHANNEL, ITALY_1943, RHINE_1945,
    BERLIN_1945, HAWAII_1941, PHILIPPINES_1941, CORAL_SEA_1942, NOMONHAN, WEST_COAST, NORTH_AMERICA,
    KINMEN_1949, KOREA_1950, BERLIN_1961, MIDDLE_EAST, SIBERIA, GREENLAND, SOUTH_AMERICA, ANTARCTICA,
    JAPAN_1945,
    NORWAY_1940, BALKANS_1941, OKINAWA_1945,
]
