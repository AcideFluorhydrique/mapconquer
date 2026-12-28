#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 AcideFluorhydrique
# SPDX-License-Identifier: GPL-3.0-or-later
"""
產生 app/src/main/assets 底下的地圖與劇本。

    python3 tools/genworld.py

輸出是可以直接 commit 的純文字，遊戲端不會在執行期做任何生成 ——
所有玩家看到的都是同一張地圖，存檔也就永遠對得起來。
"""

import heapq
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import campaign_story
import story_text
import hexraster
import naturalearth
import places
import scenarios as scn
import theatres
import topology

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAPS_DIR = os.path.join(ROOT, "app", "src", "main", "assets", "maps")
SCEN_DIR = os.path.join(ROOT, "app", "src", "main", "assets", "scenarios")

# 城市格在地圖檔裡的地形代碼，對應遊戲端的 Terrain.CITY。
CITY_TERRAIN = "c"

# 世界地圖的分段權重。權重是「每一度分到幾格」的相對值。
#
# 等距投影在遊戲上是行不通的：太平洋吃掉三分之一的寬度，而歐洲 ——
# 整個戰役與大半征服的舞台 —— 窄到英國放不下一枚城市徽章。原版遊戲也不是
# 等距的，它把歐洲與日本放大、把兩大洋壓扁。這裡照做。
#
# 代價是誠實的：巴西與北大西洋共用一個經度帶，壓掉大西洋就會一起壓到巴西。
# 選擇是把權重放在遊戲會發生的地方。
WORLD_LON_BANDS = [
    (-180.0, -170.0, 0.40),  # 太平洋東緣
    (-170.0, -125.0, 0.50),  # 太平洋、阿拉斯加
    (-125.0,  -65.0, 1.15),  # 北美
    ( -65.0,  -32.0, 0.88),  # 南美、西大西洋
    ( -32.0,  -12.0, 0.45),  # 大西洋
    ( -12.0,    3.0, 2.90),  # 不列顛群島：照歐洲的比例，英格蘭只有兩格寬
    (   3.0,   45.0, 1.95),  # 歐洲、中東西緣
    (  45.0,   72.0, 1.00),  # 中東、中亞
    (  72.0,  100.0, 1.10),  # 印度、中國西部
    ( 100.0,  146.0, 1.70),  # 東亞、日本
    ( 146.0,  180.0, 0.40),  # 太平洋西緣
]

WORLD_LAT_BANDS = [
    ( -56.0, -35.0, 0.60),  # 南半球高緯
    ( -35.0,   0.0, 0.85),  # 南美南部、南非、澳洲
    (   0.0,  30.0, 1.00),  # 熱帶
    (  30.0,  66.0, 1.75),  # 歐洲、北歐、日本、美國、中國
    (  66.0,  72.0, 1.00),  # 北極圈：拉普蘭、摩爾曼斯克、阿拉斯加北岸
    (  72.0,  78.0, 0.30),  # 極地冰原
]

MAP_DEFS = [
    dict(map_id="world", cols=124, rows=76,
         lon_min=-180.0, lon_max=180.0, lat_max=78.0, lat_min=-56.0,
         lon_bands=WORLD_LON_BANDS, lat_bands=WORLD_LAT_BANDS),
    dict(map_id="europe", cols=54, rows=42,
         lon_min=-12.0, lon_max=42.0, lat_max=62.0, lat_min=34.0),
    dict(map_id="north_africa", cols=54, rows=36,
         lon_min=-14.0, lon_max=42.0, lat_max=40.0, lat_min=6.0),
    dict(map_id="sea_asia", cols=54, rows=40,
         lon_min=94.0, lon_max=152.0, lat_max=26.0, lat_min=-12.0),
    dict(map_id="east_europe", cols=48, rows=34,
         lon_min=14.0, lon_max=50.0, lat_max=60.0, lat_min=40.0),
    dict(map_id="andes", cols=40, rows=50,
         lon_min=-84.0, lon_max=-48.0, lat_max=10.0, lat_min=-44.0),
]


class BuiltMap:
    """一張產生好的地圖，外加省份索引，讓劇本可以用鍵去查 id。"""

    def __init__(self, map_id, grid, terrain, is_land, provinces):
        self.id = map_id
        self.grid = grid
        self.terrain = terrain
        self.is_land = is_land
        self.provinces = provinces           # [(key, tier, nation, tile)]
        self.dropped = []                    # [(key, 原因)]，放不下的省份
        self.rescued = 0                     # 靠錨點才站上陸地的城市數
        self.index_by_key = {p[0]: i for i, p in enumerate(provinces)}
        self.province_of = None              # 逐格的省份 id
        self.polar = False                   # 座標是極點為中心的平面，不是經緯度


def nearest_land_tile(grid, is_land, lon, lat, allowed=None):
    """
    把一個經緯度座標吸附到最近的陸地格。找不到就回 None。

    [allowed] 過濾候選格：城市只能落在自己那塊陸地上，否則福岡會被吸到
    對岸的釜山旁邊，只因為那一格在網格上比九州近。
    """
    best = None
    best_d = None
    for row in range(grid.rows):
        for col in range(grid.cols):
            i = grid.index(col, row)
            if not is_land[i] or (allowed is not None and not allowed(i)):
                continue
            glon, glat = grid.lonlat(col, row)
            dlon = glon - lon
            # 經度差在高緯度要收縮，否則北方的城市會被吸到隔壁大陸。
            scale = max(0.2, abs(1.0 - abs(lat) / 95.0))
            d = (dlon * scale) ** 2 + (glat - lat) ** 2
            if best_d is None or d < best_d:
                best_d = d
                best = i
    return best, (best_d if best_d is not None else 1e9)


def assign_provinces(grid, is_land, seeds, no_expand=frozenset()):
    """
    多源 BFS：每個陸地格歸給「沿陸地走最近」的那顆種子。

    走陸地連通而不是直線距離，是為了讓省界看起來合理 ——
    直線 Voronoi 會讓海峽對面的島被劃進大陸的省裡。
    孤立的小島（沒有種子可以走到）最後再用直線距離補上。

    [no_expand] 裡的省份只佔種子那一格（見 places.SINGLE_TILE）。
    """
    count = grid.cols * grid.rows
    owner = [-1] * count
    frontier = []
    for pid, tile in enumerate(seeds):
        if tile is None:
            continue
        owner[tile] = pid
        frontier.append(tile)

    head = 0
    while head < len(frontier):
        tile = frontier[head]
        head += 1
        if owner[tile] in no_expand:
            continue
        col, row = tile % grid.cols, tile // grid.cols
        for c, r in grid.neighbours(col, row):
            j = grid.index(c, r)
            if not is_land[j] or owner[j] != -1:
                continue
            owner[j] = owner[tile]
            frontier.append(j)

    # 沒被走到的陸地（沒有城市的離島）整座島歸給直線最近的種子。
    # 以島為單位而不是逐格：逐格分的話，西西里這種夾在兩國之間的島會被
    # 對半切給兩邊，憑空多出一條跨海的「國界」。
    for i in range(count):
        if not is_land[i] or owner[i] != -1:
            continue
        island = [i]
        owner[i] = -2
        head = 0
        while head < len(island):
            tile = island[head]
            head += 1
            for c, r in grid.neighbours(tile % grid.cols, tile // grid.cols):
                j = grid.index(c, r)
                if is_land[j] and owner[j] == -1:
                    owner[j] = -2
                    island.append(j)
        best, best_d = -1, None
        for tile in island:
            lon, lat = grid.lonlat(tile % grid.cols, tile // grid.cols)
            for pid, seed in enumerate(seeds):
                if seed is None:
                    continue
                slon, slat = grid.lonlat(seed % grid.cols, seed // grid.cols)
                d = (slon - lon) ** 2 + (slat - lat) ** 2
                if best_d is None or d < best_d:
                    best_d, best = d, pid
        for tile in island:
            owner[tile] = best
    return owner


def run_length(values):
    """把一列整數壓成 `連續幾格:值` 的字串。"""
    out = []
    run = 1
    for i in range(1, len(values)):
        if values[i] == values[i - 1]:
            run += 1
        else:
            out.append("%d:%d" % (run, values[i - 1]))
            run = 1
    out.append("%d:%d" % (run, values[-1]))
    return " ".join(out)


def build_map(map_id, cols, rows, lon_min, lon_max, lat_max, lat_min,
              lon_bands=None, lat_bands=None):
    grid = hexraster.Grid(cols, rows, lon_min, lon_max, lat_max, lat_min,
                          lon_bands, lat_bands)

    # 只收落在這張地圖範圍內的省份。
    margin = 0.0
    candidates = [
        p for p in places.PROVINCES
        if lon_min - margin <= p[1] <= lon_max + margin
        and lat_min - margin <= p[2] <= lat_max + margin
    ]

    # 城市座標先於海岸線：每座城市所在的格子一定是陸地。
    terrain, is_land, landmass, _anchors = hexraster.build_terrain(
        grid, [(p[1], p[2]) for p in candidates]
    )

    # 有多少城市是靠錨點才站上陸地的。這個數字是海岸線品質的量尺：
    # 突然從幾十跳到幾百，代表哪個多邊形被改壞了。
    land_polys = list(hexraster.geodata.LAND.values())
    sea_polys = list(hexraster.geodata.SEA.values())
    rescued = sum(
        1 for q in candidates
        if not (hexraster.in_any(q[1], q[2], land_polys)
                and not hexraster.in_any(q[1], q[2], sea_polys))
    )

    seeds = []
    provinces = []
    used = set()
    # 放不下的省份要講出來。這件事本來是靜悄悄發生的：臺灣在世界地圖上
    # 只有一格，兩座城搶同一格，高雄就從地圖上消失了，而產出的檔案看起來
    # 完全正常。省份數少一個，沒有任何一行輸出提到它。
    dropped = []
    for key, lon, lat, tier, nation, *_names in candidates:
        home = hexraster.landmass_of(lon, lat)
        tile, dist = nearest_land_tile(grid, is_land, lon, lat,
                                       lambda i, home=home: not hexraster.apart(landmass[i], home))
        if tile is None:
            dropped.append((key, "這張地圖上沒有陸地"))
            continue
        # 吸得太遠代表這座城市在這張地圖上其實沒有陸地可放，跳過。
        if dist > 36.0:
            dropped.append((key, "離最近的陸地 %.0f 度" % dist))
            continue
        if tile in used:
            # 同一格擠了兩座城：讓給先到的那一座，另一座往外挪一格。
            moved = False
            col, row = tile % cols, tile // cols
            for c, r in grid.neighbours(col, row):
                j = grid.index(c, r)
                if is_land[j] and j not in used and not hexraster.apart(landmass[j], home):
                    tile = j
                    moved = True
                    break
            if not moved:
                dropped.append((key, "同一格已被佔用，四周也沒有空的陸地"))
                continue
        used.add(tile)
        seeds.append(tile)
        provinces.append((key, tier, nation, tile))

    single = frozenset(pid for pid, p in enumerate(provinces) if p[0] in places.SINGLE_TILE)
    province_of = assign_provinces(grid, is_land, seeds, single)
    built = BuiltMap(map_id, grid, terrain, is_land, provinces)
    built.province_of = province_of
    built.dropped = dropped
    built.rescued = rescued
    return built


def build_theatre(theatre):
    """
    一張戰區地圖：真實比例、真實海岸線與河流、自己的城市清單（見 theatres.py）。

    跟 [build_map] 產出同一種 BuiltMap，後面寫檔與擺兵的程式不必分辨兩者。
    城市找最近的陸地格落腳；兩座城擠到同一格、或範圍內根本沒有陸地時直接
    失敗 —— 戰區的城市是逐一挑過的，放不下就是表寫錯了，不該默默少一座。
    """
    grid = theatres.grid_for(theatre)
    terrain, is_land = theatres.build_terrain(theatre, grid)

    seeds = []
    provinces = []
    used = set()
    for key, lon, lat, tier, nation, *_names in theatre["cities"]:
        best, best_d = None, None
        scale = math.cos(math.radians(lat))
        for row in range(grid.rows):
            for col in range(grid.cols):
                i = grid.index(col, row)
                if not is_land[i] or i in used:
                    continue
                glon, glat = grid.lonlat(col, row)
                d = ((glon - lon) * scale) ** 2 + (glat - lat) ** 2
                if best_d is None or d < best_d:
                    best, best_d = i, d
        if best is None or best_d > 1.0:
            raise SystemExit("%s：%s 附近沒有陸地可以落腳" % (theatre["id"], key))
        used.add(best)
        theatres.settle_city(terrain, best)
        seeds.append(best)
        provinces.append((key, tier, nation, best))

    # 香港、直布羅陀、貝爾法斯特在真實比例下仍然小過一格。四周有別的城市
    # 時它們只佔種子那一格；沒有鄰城的離島不受這條影響，整座島還是歸最近的城。
    single = frozenset(
        pid for pid, (key, *_) in enumerate(theatre["cities"]) if key in places.SINGLE_TILE
    )
    built = BuiltMap(theatre["id"], grid, terrain, is_land, provinces)
    built.province_of = assign_provinces(grid, is_land, seeds, single)
    built.polar = theatre.get("polar", False)
    return built


# 輪車與履帶進不去的地形，以及開路時把它換成什麼：山口是丘陵，林道是森林，
# 堤道是平原，冰原上的路是凍原。對應遊戲端 Terrain 的 vehiclePassable。
PASS_THROUGH = {"^": "h", "j": "f", "s": ".", "*": "t"}


def carve_passes(built):
    """
    保證同一塊陸地上的每一座城，輪車都走得到；走不到就開一條路。

    山脈是照經緯度畫的線，在一格好幾百公里的地圖上，任何一條山脈都會變成兩三格厚、
    沒有缺口的牆。洛磯山把太平洋岸關在外面，阿帕拉契山把東岸關在外面，草原上的戰車
    哪一邊的港口都到不了，港口造出來的戰車也出不來 —— 而 AI 只會朝目標直線前進，
    於是整排部隊停在山腳下。

    做法：把陸地分成輪車走得通的區塊。同一塊陸地上，城市最多的那個區塊當作本體，
    其餘有城市的區塊各自沿著「要改的格子最少」的路線接上去，路上的山改成丘陵
    （其餘見 [PASS_THROUGH]）。沒有城市的區塊不管 —— 山裡的死谷就讓它是死谷。

    回傳改了幾格。結果只跟地圖本身有關，重跑會得到一樣的山口。
    """
    grid = built.grid
    count = grid.cols * grid.rows
    terrain = built.terrain
    cities = {tile: pid for pid, (_key, _tier, _nation, tile) in enumerate(built.provinces)}

    def neighbours(i):
        return [grid.index(c, r) for c, r in grid.neighbours(i % grid.cols, i // grid.cols)]

    def open_to_vehicles(i):
        return built.is_land[i] and (i in cities or terrain[i] not in PASS_THROUGH)

    def flood(start, allowed, label, into):
        stack = [start]
        into[start] = label
        while stack:
            tile = stack.pop()
            for j in neighbours(tile):
                if j not in into and allowed(j):
                    into[j] = label
                    stack.append(j)

    landmass = {}
    for i in range(count):
        if built.is_land[i] and i not in landmass:
            flood(i, lambda j: built.is_land[j], i, landmass)

    carved = 0
    for land in sorted(set(landmass.values())):
        towns = sorted((pid, tile) for tile, pid in cities.items() if landmass[tile] == land)
        if len(towns) < 2:
            continue
        region = {}
        for _pid, tile in towns:
            if tile not in region:
                flood(tile, lambda j: open_to_vehicles(j), tile, region)
        sizes = {}
        for _pid, tile in towns:
            sizes[region[tile]] = sizes.get(region[tile], 0) + 1
        # 本體：城市最多的區塊；一樣多就取省份編號最小的那座城所在的。
        main = max(sizes, key=lambda label: (sizes[label], -cities[label]))
        connected = {tile for tile, label in region.items() if label == main}

        for _pid, town in towns:
            if town in connected:
                continue
            # 0-1 最短路：走得通的格子不花錢，要改的格子花一格。
            cost = {town: 0}
            came = {}
            queue = [(0, town)]
            reached = None
            while queue:
                spent, tile = heapq.heappop(queue)
                if spent > cost.get(tile, 1 << 30):
                    continue
                if tile in connected:
                    reached = tile
                    break
                for j in neighbours(tile):
                    if not built.is_land[j]:
                        continue
                    step = spent + (0 if open_to_vehicles(j) else 1)
                    if step < cost.get(j, 1 << 30):
                        cost[j] = step
                        came[j] = tile
                        heapq.heappush(queue, (step, j))
            if reached is None:
                continue
            tile = reached
            while tile != town:
                if not open_to_vehicles(tile):
                    terrain[tile] = PASS_THROUGH[terrain[tile]]
                    carved += 1
                tile = came[tile]
            # 這座城所在的區塊（加上剛開的路）現在跟本體相通了。
            joined = {}
            flood(town, lambda j: open_to_vehicles(j), main, joined)
            connected.update(joined)
    return carved


def write_map(built):
    grid = built.grid
    lines = []
    lines.append("# SPDX-FileCopyrightText: 2026 AcideFluorhydrique")
    lines.append("# SPDX-License-Identifier: GPL-3.0-or-later")
    lines.append("# 由 tools/genworld.py 產生，請勿手動編輯。")
    lines.append("format 1")
    lines.append("id %s" % built.id)
    lines.append("cols %d" % grid.cols)
    lines.append("rows %d" % grid.rows)
    # 只有涵蓋整個經度圈的地圖才環繞。區域地圖是平面的。
    if abs((built.grid.lon_max - built.grid.lon_min) - 360.0) < 0.001:
        lines.append("wrap x")
    lines.append("")
    lines.append("[terrain]")
    # 城市所在的格子寫成「城市」地形，不沿用底下的山或叢林（見 world/Terrain.kt 的 CITY）。
    # 只改寫出去的檔案：產生器自己擺兵、分省時看的仍然是自然地形。
    cities = {tile for _key, tier, _nation, tile in built.provinces if tier > 0}
    for row in range(grid.rows):
        lines.append("".join(
            CITY_TERRAIN if grid.index(col, row) in cities else built.terrain[grid.index(col, row)]
            for col in range(grid.cols)))
    lines.append("")
    lines.append("[provinces]")
    for row in range(grid.rows):
        base = row * grid.cols
        lines.append(run_length(built.province_of[base:base + grid.cols]))
    lines.append("")
    lines.append("[meta]")
    for pid, (key, tier, _nation, tile) in enumerate(built.provinces):
        col, row = tile % grid.cols, tile // grid.cols
        lines.append("%d|%s|%d|%d,%d" % (pid, key, tier, col, row))

    path = os.path.join(MAPS_DIR, built.id + ".map")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return path


def compress_ids(ids):
    """[1,2,3,7,9,10] → '1-3,7,9-10'"""
    if not ids:
        return ""
    ids = sorted(ids)
    parts = []
    start = prev = ids[0]
    for value in ids[1:]:
        if value == prev + 1:
            prev = value
            continue
        parts.append(str(start) if start == prev else "%d-%d" % (start, prev))
        start = prev = value
    parts.append(str(start) if start == prev else "%d-%d" % (start, prev))
    return ",".join(parts)


def tech_for(funds):
    """開局科技跟著國力走，讓大國一開始就真的比較強。"""
    if funds >= 1400:
        return [2, 2, 2, 2, 2, 1]
    if funds >= 900:
        return [1, 1, 1, 1, 1, 1]
    if funds >= 500:
        return [1, 1, 0, 0, 0, 1]
    return [0, 0, 0, 0, 0, 0]


def free_land_tiles(built, province_index, occupied):
    """
    省內還沒放兵、且陸軍站得下的格子，由省會往外一圈一圈找。

    要往外找兩圈是因為很多小國只有一兩格：如果只看省會，
    第二支部隊就永遠放不下，開局的軍隊會憑空少掉一半。
    """
    grid = built.grid
    _key, _tier, _nation, capital = built.provinces[province_index]
    order = [capital]
    seen = {capital}
    frontier = [capital]
    for _ring in range(2):
        nxt = []
        for tile in frontier:
            col, row = tile % grid.cols, tile // grid.cols
            for c, r in grid.neighbours(col, row):
                j = grid.index(c, r)
                if j in seen:
                    continue
                seen.add(j)
                order.append(j)
                nxt.append(j)
        frontier = nxt
    for tile in order:
        if tile in occupied:
            continue
        if built.province_of[tile] != province_index:
            continue
        if built.terrain[tile] in "~-":
            continue
        yield tile


def adjacent_water(built, tile, occupied):
    grid = built.grid
    col, row = tile % grid.cols, tile // grid.cols
    for c, r in grid.neighbours(col, row):
        j = grid.index(c, r)
        if built.terrain[j] in "~-" and ("sea", j) not in occupied:
            return j
    return None


def garrison_lines(built, owners, nation_funds):
    """
    依國力鋪開局部隊。

    原則：每個國家一定有能守首都的東西，但不會多到讓開局變成清兵。
    大國多一支裝甲，臨海的大國多一艘驅逐艦 —— 這樣玩家第一眼就看得出
    誰是強權。強國（資金 900 以上）的首都再多一支步兵。史實上的艦隊與前線
    部隊另外由劇本的 extra_units 擺放 —— 原本 1939 年的德國整個國家只有五支
    部隊，連一艘潛艇都沒有。
    """
    lines = []
    occupied = set()
    for code, province_ids in owners.items():
        if not province_ids:
            continue
        funds = nation_funds.get(code, 300)
        # 首都取等級最高的省。
        capital_pid = max(province_ids, key=lambda pid: built.provinces[pid][1])
        wanted = [(capital_pid, "INFANTRY", 1)]
        if funds >= 400:
            wanted.append((capital_pid, "ARTILLERY", 1))
        if funds >= 700:
            wanted.append((capital_pid, "ARMOUR", 1))
        major = funds >= 900
        if major:
            wanted.append((capital_pid, "INFANTRY", 1))
        # 其他大城各留一支守備。
        for pid in province_ids:
            if pid == capital_pid:
                continue
            if built.provinces[pid][1] >= 3:
                wanted.append((pid, "INFANTRY", 1))

        for pid, kind, level in wanted:
            placed = False
            for tile in free_land_tiles(built, pid, occupied):
                occupied.add(tile)
                col, row = tile % built.grid.cols, tile // built.grid.cols
                lines.append("%s|%d,%d|%s|%d|-" % (code, col, row, kind, level))
                placed = True
                break
            if not placed:
                continue

        if funds >= 900:
            water = adjacent_water(built, built.provinces[capital_pid][3], occupied)
            if water is not None:
                occupied.add(("sea", water))
                col, row = water % built.grid.cols, water // built.grid.cols
                lines.append("%s|%d,%d|DESTROYER|1|-" % (code, col, row))
    return lines


SEA_KINDS = {"DESTROYER", "CRUISER", "BATTLESHIP", "CARRIER", "SUBMARINE", "TRANSPORT_SHIP"}


def placed_units(built, units, taken_lines, owners):
    """
    把指定經緯度的部隊放到最近的空格：軍艦找海，陸軍找陸地。

    用來擺開局不在自己領土上的部隊（1950 年滇緬邊境的國軍、外海的艦隊），
    也用來替自己的小城補守軍（1950 年拉薩的國軍）。
    已經被守軍佔用的格子從 [taken_lines] 讀出來。
    """
    grid = built.grid
    city_owner = {}
    for code, ids in owners.items():
        for pid in ids:
            city_owner[built.provinces[pid][3]] = code
    taken = set()
    for line in taken_lines:
        col, row = map(int, line.split("|")[1].split(","))
        taken.add(grid.index(col, row))
    out = []
    for code, lon, lat, kind, level in units:
        want_water = kind in SEA_KINDS
        best, best_d = None, None
        for tile in range(grid.cols * grid.rows):
            if tile in taken or (built.terrain[tile] in "~-") != want_water:
                continue
            if not want_water and city_owner.get(tile, code) != code:
                continue    # 不站在別人的城市格上；自己的城可以
            glon, glat = grid.lonlat(tile % grid.cols, tile // grid.cols)
            d = (glon - lon) ** 2 + (glat - lat) ** 2
            if best_d is None or d < best_d:
                best, best_d = tile, d
        if best is None:
            raise ValueError("放不下 %s 的 %s" % (code, kind))
        taken.add(best)
        out.append("%s|%d,%d|%s|%d|-" % (code, best % grid.cols, best // grid.cols, kind, level))
    return out


def with_formation(line, bonus):
    """
    替一行開局部隊加上編制：[bonus] 是 {國家: 多幾個編制}。

    部隊行是 `國家|欄,列|兵種|等級|指揮官`，編制寫在第六欄。運輸艦不加 —— 編制對它沒有
    意義，AI 也只造單編制的船。
    """
    extra = (bonus or {}).get(line.split("|", 1)[0], 0)
    if extra <= 0 or "|TRANSPORT_SHIP|" in line:
        return line
    return "%s|%d" % (line, 1 + extra)


def write_conquest(built, scenario_id, name_key, desc_key, order, merge,
                   start_year, turtle=None, blocs=None, overrides=None,
                   renames=None, war_turns=None, start_month=None, turn_limit=0,
                   extra_units=(), tech=None, playable=None, funds_bonus=None,
                   formation_bonus=None, aggressors=None):
    """把 places 的國家分佈展開成一份征服劇本。"""
    owners = {}
    for pid, (key, _tier, nation, _tile) in enumerate(built.provinces):
        code = merge.get(nation, nation) if merge else nation
        # 逐省覆寫排在合併之後：香港不會因為它在中國境內就跟著中國走。
        if overrides:
            code = overrides.get(key, code)
        owners.setdefault(code, []).append(pid)

    def nation_row(code):
        if code in places.NATIONS:
            return places.NATIONS[code]
        return places.EXTRA_NATIONS[code]

    nation_funds = {}
    for code, pids in owners.items():
        base = nation_row(code)[5]
        if merge:
            # 併成帝國之後，資金按吃下的省份數重算，否則母國會比殖民地還窮。
            base = int(base * (1.0 + 0.05 * len(pids)))
        base = int(base * (funds_bonus or {}).get(code, 1.0))
        nation_funds[code] = base

    lines = []
    lines.append("# SPDX-FileCopyrightText: 2026 AcideFluorhydrique")
    lines.append("# SPDX-License-Identifier: GPL-3.0-or-later")
    lines.append("# 由 tools/genworld.py 產生，請勿手動編輯。")
    lines.append("format 1")
    lines.append("id %s" % scenario_id)
    lines.append("map %s" % built.id)
    lines.append("mode CONQUEST")
    lines.append("nameKey %s" % name_key)
    lines.append("descKey %s" % desc_key)
    lines.append("order %d" % order)
    # 超過回合上限判負（docs/original-behavior.md「征服的勝利條件」）。0 = 不設限。
    lines.append("turnLimit %d" % turn_limit)
    lines.append("startYear %d" % start_year)
    if start_month:
        lines.append("startMonth %d" % start_month)
    lines.append("")
    lines.append("[nations]")
    ordered = sorted(owners.keys(), key=lambda c: (-nation_funds[c], c))
    for code in ordered:
        english, _t, _s, colour, profile, _funds = nation_row(code)
        # 中立國的性格不是國情，是年代 —— 同一個西班牙在 1900 與 1939 的
        # 意願差很多，所以由劇本指定，而不是寫死在國家表裡。
        if turtle and code in turtle:
            profile = "TURTLE"
        # 打閃電戰的國家逐年指定（places.CONQUEST_AGGRESSORS）。
        if aggressors and code in aggressors:
            profile = "AGGRESSIVE"
        funds = nation_funds[code]
        capital = max(owners[code], key=lambda pid: built.provinces[pid][1])
        lines.append("%s|%s|%s|%d|%s|%d|%s|%s|%s|%d" % (
            code, (renames or {}).get(code, "nation_" + code.lower()),
            colour, capital, profile, funds,
            ",".join(str(v) for v in (tech or {}).get(code, tech_for(funds))),
            places.flag_for(code, start_year),
            bloc_of(code, blocs),
            (war_turns or {}).get(code, 1),
        ))
    wars = bloc_wars(blocs, set(ordered), war_turns)
    if wars:
        lines.append("")
        lines.append("[relations]")
        lines.extend(wars)
    lines.append("")
    lines.append("[owners]")
    for code in ordered:
        lines.append("%s: %s" % (code, compress_ids(owners[code])))
    lines.append("")
    lines.append("[units]")
    garrison = garrison_lines(built, owners, nation_funds)
    placed = placed_units(built, extra_units, garrison, owners)
    for line in garrison + placed:
        lines.append(with_formation(line, formation_bonus))
    lines.append("")
    lines.append("[playable]")
    # 可選國家：有陣營的才能選。中立國不參戰、也沒有敵對陣營可打垮，
    # 選了它就是對著一張和平的地圖發呆。劇本沒分陣營的話才全部開放。
    # [playable] 明確指定時以它為準：有些陣營是只給電腦打的。
    belligerents = [code for code in ordered if bloc_of(code, blocs)]
    if playable is not None:
        belligerents = [code for code in ordered if code in playable]
    lines.append(",".join(belligerents or ordered))
    lines.append("")
    lines.append("[objectives]")
    lines.append("# 沒有列出目標 = 征服模式的預設條件（拿下地圖上八成的省份）")

    path = os.path.join(SCEN_DIR, scenario_id + ".scn")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return path


def unaligned(blocs):
    """不在任何陣營裡的國家。它們是旁觀國，被宣戰之後也只會固守。"""
    members = {c for group in blocs.values() for c in group}
    return (set(places.NATIONS) | set(places.EXTRA_NATIONS)) - members


def bloc_of(code, blocs):
    """一個國家屬於哪個陣營；沒列到的是中立。"""
    if not blocs:
        return ""
    for name, members in blocs.items():
        if code in members:
            return name
    return ""


def bloc_wars(blocs, present, war_turns=None):
    """開局就在打的那些：不同陣營、而且雙方都在第 1 回合參戰。

    參戰回合晚於 1 的國家不寫進關係表 —— 它們的戰爭由遊戲在那一回合
    自己開啟，劇本檔只描述開局的樣子。
    """
    if not blocs:
        return []
    war_turns = war_turns or {}
    names = [n for n in blocs]
    lines = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            for x in blocs[a]:
                for y in blocs[b]:
                    if x not in present or y not in present:
                        continue
                    if war_turns.get(x, 1) > 1 or war_turns.get(y, 1) > 1:
                        continue
                    lines.append("%s %s WAR" % (x, y))
    return lines


def campaign_profile(code, mission):
    """關卡裡一個勢力的（顏色、資金、AI 性格）。

    演習陣營來自 scn.FACTIONS，真實國家直接沿用 places 的設定 —— 兩張表的
    欄位順序不同（FACTIONS 是資金在前、places 是性格在前），所以在這裡收斂
    成同一個形狀，呼叫端不必知道這件事。關卡可以用 funds／ai 覆寫，因為
    同一個國家在 1939 與 1985 的份量差很多。
    """
    if code in scn.FACTIONS:
        _e, _t, _s, colour, funds, profile = scn.FACTIONS[code]
    else:
        row = places.NATIONS.get(code) or places.EXTRA_NATIONS[code]
        _e, _t, _s, colour, profile, funds = row
    funds = mission.get("funds", {}).get(code, funds)
    profile = mission.get("ai", {}).get(code, profile)
    return colour, funds, profile


def event_line(built, mission, event, owners):
    """
    一則劇情事件的劇本行：把城市的鍵換成省份編號、兵種縮寫換成全名、地點換成格子編號。

    寫錯的鍵、兵種與國家都讓產生器失敗。遊戲端看到的只有數字，錯了很難看出來。
    """
    name, difficulty, speaker, conditions, effects = event
    if len(conditions) == 0:
        raise SystemExit("%s / %s：事件沒有條件" % (mission["id"], name))

    def fail(what):
        raise SystemExit("%s / %s：%s" % (mission["id"], name, what))

    def nation(code):
        if code not in owners:
            fail("這一關沒有 %s" % code)
        return code

    # 說話的人寫成「國家/人物」。
    speaker_nation, _, person = speaker.partition("/")
    if person and person not in story_text.PEOPLE:
        fail("story_text.PEOPLE 裡沒有 %s" % person)
    choices = {e[0] for e in mission["events"] if "CHOICE" in e[4].split(";")}

    def ids(keys):
        out = []
        for key in keys.split(","):
            if "prov_" + key not in built.index_by_key:
                fail("%s 不在圖上" % key)
            out.append(built.index_by_key["prov_" + key])
        return compress_ids(out)

    def kind(short):
        full = campaign_story.KINDS.get(short, short)
        if full not in campaign_story.KINDS.values():
            fail("沒有這種部隊：%s" % short)
        return full

    def place(text):
        if not text.startswith("@"):
            return str(built.provinces[int(ids(text))][3])
        lon, lat = (float(v) for v in text[1:].split("/"))
        if built.polar:
            lon, lat = naturalearth.to_polar(lon, lat)
        grid = built.grid
        best = min(range(grid.cols * grid.rows), key=lambda t: sum(
            (a - b) ** 2 for a, b in zip(grid.lonlat(t % grid.cols, t // grid.cols), (lon, lat))))
        return str(best)

    def condition(text):
        a = text.split(":")
        if a[0] in ("HELD", "OWNS"):
            return "%s:%s:%s" % (a[0], nation(a[1]), ids(a[2]))
        if a[0] == "OWNSGOAL":
            nation(a[1])
        if a[0] == "CHOSE" and a[1] not in choices:
            fail("%s 不是這一關的選擇題" % a[1])
        if a[0] == "FEWER":
            return "FEWER:%s:%s:%s" % (nation(a[1]), kind(a[2]), a[3])
        return text

    def effect(text):
        a = text.split(":")
        if a[0] == "SPAWN":
            return ":".join(["SPAWN", nation(a[1]), kind(a[2])] + a[3:6] + [place(a[6])])
        if a[0] == "CEDE":
            return "CEDE:%s:%s" % (nation(a[1]), ids(a[2]))
        if a[0] == "BLAST":
            return "BLAST:" + ids(a[1])
        if a[0] == "HURT":
            return "HURT:%s:%s:%s" % (nation(a[1]), a[2] if a[2] == "*" else kind(a[2]), a[3])
        if a[0] == "GOAL" and a[1] in ("CAPTURE_PROVINCES", "HOLD_PROVINCES"):
            return ":".join(["GOAL", a[1], ids(a[2])] + a[3:])
        if a[0] in ("MORALE", "JOIN", "FUNDS"):
            nation(a[1])
        return text

    return "|".join([
        name, difficulty, nation(speaker_nation) + ("/" + person if person else ""),
        "&".join(condition(c) for c in conditions.split("&")),
        ";".join(effect(e) for e in effects.split(";") if e),
    ])


def write_campaign(built, mission):
    """戰役關卡：只有演習部隊，其餘全部中立。"""
    owners = {}
    missing = []
    for code, keys in mission["forces"].items():
        ids = []
        for key in keys:
            pid = built.index_by_key.get(key)
            if pid is None:
                missing.append(key)
                continue
            ids.append(pid)
        owners[code] = ids
    if missing:
        print("  ! %s: 這些省份不在 %s 上：%s" % (mission["id"], built.id, ", ".join(missing)))

    # 開局部隊只擺在劇本點名的省份裡。下面會把其餘省份也分出去（包括被佔領、
    # 劃給交戰國的），那些地方不該被擺上主力 —— 1940 年的德軍不在華沙集結。
    deploy = {code: list(ids) for code, ids in owners.items()}

    # 地圖上沒被劇本點名的省份，交還給它們真正的主人，而且是中立的。
    #
    # 原本這些省份沒有主人：地圖邊上一整排沒有國旗的空城，AI 走過去就白拿。
    # 那不是中立國，那是無人區 —— 而歐洲在 1939 年沒有無人區。
    bystanders = set()
    claimed = set()
    for ids in owners.values():
        claimed.update(ids)
    merge = mission.get("merge", places.WW2_MERGE)
    overrides = mission.get("overrides", places.WW2_PROVINCE_OWNERS)
    for pid, (key, _tier, nation, _tile) in enumerate(built.provinces):
        if pid in claimed:
            continue
        code = overrides.get(key, merge.get(nation, nation))
        owners.setdefault(code, []).append(pid)
        if code not in mission["forces"]:
            bystanders.add(code)

    # 開局不在圖上、由劇情事件帶進場的國家：列進國家表，但沒有省份、部隊與陣營。
    for code in mission.get("reserve", ()):
        if code in owners:
            raise SystemExit("%s：%s 在圖上有城，不能當預備國家" % (mission["id"], code))
        owners[code] = []

    lines = []
    lines.append("# SPDX-FileCopyrightText: 2026 AcideFluorhydrique")
    lines.append("# SPDX-License-Identifier: GPL-3.0-or-later")
    lines.append("# 由 tools/genworld.py 產生，請勿手動編輯。")
    lines.append("format 1")
    lines.append("id %s" % mission["id"])
    lines.append("map %s" % built.id)
    lines.append("mode CAMPAIGN")
    lines.append("nameKey %s" % ("scn_" + mission["id"]))
    lines.append("descKey %s" % ("scn_" + mission["id"] + "_desc"))
    lines.append("order %d" % mission["order"])
    lines.append("chapter %s" % mission["chapter"])
    lines.append("route %s" % mission["route"])
    lines.append("turnLimit %d" % mission["turn_limit"])
    lines.append("startYear %d" % mission.get("year", 2026))
    lines.append("starTurns %d,%d" % tuple(mission["stars"]))
    lines.append("")
    lines.append("[nations]")
    for code in owners:
        colour, funds, profile = campaign_profile(code, mission)
        # 補進來的旁觀國一律固守：它們的作用是佔著地方，不是參戰。
        if code in bystanders:
            profile = "TURTLE"
        capital = max(owners[code], key=lambda pid: built.provinces[pid][1]) if owners[code] else -1
        lines.append("%s|%s|%s|%d|%s|%d|%s|%s|%s|%d" % (
            code,
            mission.get("renames", places.WW2_RENAMES).get(code, "nation_" + code.lower()),
            colour, capital, profile, funds,
            ",".join(str(v) for v in mission.get("tech", {}).get(code, [1, 1, 1, 0, 0, 1])),
            mission.get("flags", {}).get(code) or places.flag_for(code, mission["year"], bloc_of(code, mission["blocs"])),
            bloc_of(code, mission["blocs"]),
            mission.get("entry", {}).get(code, 1),
        ))
    lines.append("")
    lines.append("[relations]")
    lines.extend(bloc_wars(mission["blocs"], set(owners), mission.get("entry")))
    lines.append("")
    lines.append("[owners]")
    for code, ids in owners.items():
        if ids:
            lines.append("%s: %s" % (code, compress_ids(ids)))
    lines.append("")
    lines.append("[units]")
    taken = set()
    lines.extend(campaign_units(built, deploy, owners, mission, taken))
    lines.extend(garrison_only(built, owners, bystanders, taken))
    lines.append("")
    lines.append("[playable]")
    lines.append(mission["player"])
    lines.append("")
    lines.append("[objectives]")
    for objective in mission["objectives"]:
        kind = objective[0]
        if kind in ("CAPTURE_PROVINCES", "HOLD_PROVINCES"):
            ids = [built.index_by_key[k] for k in objective[1] if k in built.index_by_key]
            turn = objective[2] if len(objective) > 2 else 0
            lines.append("%s|%s|%d" % (kind, compress_ids(ids), turn))
        elif kind == "ELIMINATE_NATION":
            lines.append("%s|%s" % (kind, objective[1]))
        else:
            lines.append("%s||%d" % (kind, objective[1]))
    if mission.get("events"):
        lines.append("")
        lines.append("[events]")
        for event in mission["events"]:
            lines.append(event_line(built, mission, event, owners))

    path = os.path.join(SCEN_DIR, mission["id"] + ".scn")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return path


NAVAL_KINDS = ("DESTROYER", "CRUISER", "TRANSPORT_SHIP", "SUBMARINE",
               "CARRIER", "BATTLESHIP")


def open_sea(built, minimum=60):
    """連成一片、夠大的海。艦隊不該停在湖裡或只有幾格的內灣。"""
    grid = built.grid
    sea, seen = set(), set()
    for start in range(len(built.terrain)):
        if start in seen or built.terrain[start] not in "~-":
            continue
        seen.add(start)
        body = [start]
        for tile in body:
            for c, r in grid.neighbours(tile % grid.cols, tile // grid.cols):
                j = grid.index(c, r)
                if j not in seen and built.terrain[j] in "~-":
                    seen.add(j)
                    body.append(j)
        if len(body) >= minimum:
            sea.update(body)
    return sea


def hexes_between(grid, a, b):
    """兩格之間隔幾格（奇數列偏移）。"""
    ra, rb = a // grid.cols, b // grid.cols
    qa = a % grid.cols - (ra - (ra & 1)) // 2
    qb = b % grid.cols - (rb - (rb & 1)) // 2
    return max(abs(qa - qb), abs(ra - rb), abs(qa + ra - qb - rb))


def garrison_only(built, owners, codes, taken):
    """旁觀國的守軍：每座城一支步兵。

    有城無兵的中立國等於一張邀請函 —— 玩家與 AI 都會順手拿走。給一支守軍，
    「繞過去還是打過去」才會是一個真的選擇。
    """
    lines = []
    for code in sorted(codes):
        for pid in owners.get(code, []):
            tile = built.provinces[pid][3]
            if tile in taken:
                continue
            taken.add(tile)
            col, row = tile % built.grid.cols, tile // built.grid.cols
            lines.append("%s|%d,%d|INFANTRY|1|-" % (code, col, row))
    return lines


# 站在後排的兵種：打得遠的、不能打的。其餘的面對敵人。
REAR_KINDS = {"ARTILLERY", "ROCKET", "ANTI_AIR", "SUPPLY_TRUCK", "HEADQUARTERS"}
FAST_KINDS = ("ARMOUR", "RECON")
FOOT_KINDS = {"INFANTRY", "MARINE", "MOUNTAIN_INFANTRY", "PARATROOPER"}
# 上船的先後：陸戰隊先，其次步兵、戰車。司令部與補給車留在岸上。
BOARDING = ("MARINE", "INFANTRY", "ARMOUR", "MOUNTAIN_INFANTRY", "ANTI_TANK", "ARTILLERY")
TRANSPORT_CAPACITY = 3
FAR = 10 ** 6


class Deployment:
    """關卡的開局部署。

    原本每個國家都把部隊一圈一圈排在城市四周，攻守雙方長得一樣，於是每一關都從
    枯燥的調兵開始。現在先分攻守：攻佔關是玩家在攻，守城關是對手在攻。

    進攻方
      - 每個目標在邊界上找一個最近的發起點，主力在那裡沿著邊界展開三排，裝甲在前、
        火炮與補給在後，幾支快速部隊已經越過邊界。
      - 其餘的步兵沿著整條邊界均勻警戒。
      - 隔著海的目標：部隊開局就在運輸艦上，停在目標外海；裝不下的在離目標最近的岸邊待命。
    防守方
      - 目標城市有守軍，邊界後面拉一條線，優先站在城市與難打的地形上，裝甲留在後面當預備隊。
      - 沒有陸地邊界的守海岸；軍艦貼著自己的海岸。

    「自己的地方」以陣營計：蘇軍的出發陣地在東德，不在白俄羅斯。

    關卡可以指定：
      sector = {國家: [城]}            部隊放在這幾座城附近的前線（隔著海的盟軍要靠它）。
      fleet  = {國家: (經, 緯) 或 {兵種: (經, 緯)}}  艦隊的位置，"*" 是其餘的艦種。
      placed = [(國家, 兵種, 等級, 支數, 編制, 經, 緯)]  另外多給的部隊，例如敵後的游擊隊。

    放不下的部隊會讓產生器直接失敗，不會默默消失 —— 這件事發生過。
    """

    def __init__(self, built, owners, everyone, mission, taken):
        self.built, self.grid, self.owners, self.mission, self.taken = built, built.grid, owners, mission, taken
        self.lines, self.missing = [], []
        self.sea = open_sea(built)
        self.city = {row[3]: pid for pid, row in enumerate(built.provinces)}
        self.owner_of = {pid: code for code, ids in everyone.items() for pid in ids}
        self.keys = {row[0]: pid for pid, row in enumerate(built.provinces)}
        kinds = [o for o in mission["objectives"] if o[0] in ("CAPTURE_PROVINCES", "HOLD_PROVINCES")]
        self.goals = [self.tile(self.keys[k]) for o in kinds for k in o[1]]
        ours = self.side(mission["player"])
        capture = any(o[0] == "CAPTURE_PROVINCES" for o in kinds)
        aligned = {c for members in mission["blocs"].values() for c in members}
        self.attackers = {c for c in mission["roster"] if c in aligned and (c in ours) == capture}

    # ---- 查詢 ----
    def tile(self, pid):
        return self.built.provinces[pid][3]

    def side(self, code):
        return next((m for m in self.mission["blocs"].values() if code in m), [code])

    def land(self, t):
        return self.built.terrain[t] not in "~-"

    def holder(self, t):
        return self.owner_of.get(self.built.province_of[t]) if self.land(t) else None

    def around(self, t):
        return [self.grid.index(c, r) for c, r in self.grid.neighbours(t % self.grid.cols, t // self.grid.cols)]

    def gap(self, a, b):
        return hexes_between(self.grid, a, b)

    def nearest(self, tiles, spot):
        """[tiles] 裡離經緯度最近的排前面。"""
        lon, lat = spot
        scale = math.cos(math.radians(lat)) if not getattr(self.built, "polar", False) else 1.0

        def key(t):
            x, y = self.grid.lonlat(t % self.grid.cols, t // self.grid.cols)
            return ((x - lon) * scale) ** 2 + (y - lat) ** 2, t
        return sorted(tiles, key=key)

    def field(self, seeds, enter):
        """從 [seeds] 出發、只走 [enter] 收下的格子的步數。"""
        dist = {t: 0 for t in seeds}
        queue = list(dist)
        for t in queue:
            for j in self.around(t):
                if j not in dist and enter(j):
                    dist[j] = dist[t] + 1
                    queue.append(j)
        return dist

    def fits(self, unit, t):
        """車開不進去的地形不放車。"""
        return unit[0] in FOOT_KINDS or t in self.city or self.built.terrain[t] not in PASS_THROUGH

    # ---- 放置 ----
    def put(self, code, unit, t, aboard=False):
        kind, level, size = unit
        if not aboard:
            self.taken.add(t)
        line = "%s|%d,%d|%s|%d|-" % (code, t % self.grid.cols, t // self.grid.cols, kind, level)
        self.lines.append(line + "|%d" % size if size > 1 else line)

    def fill(self, code, units, tiles):
        """照順序把部隊放進照順序的格子，回傳放不下的。"""
        left = []
        pool = [t for t in tiles if t not in self.taken]
        for unit in units:
            spot = next((t for t in pool if self.fits(unit, t)), None)
            if spot is None:
                left.append(unit)
                continue
            pool.remove(spot)
            self.put(code, unit, spot)
        return left

    def spaced(self, tiles, count, start):
        """從 [tiles] 挑 [count] 格，彼此盡量離得遠：一條均勻的線，不是一團。"""
        pool = [t for t in tiles if t not in self.taken]
        if not pool or count <= 0:
            return []
        chosen = [min(pool, key=lambda t: (self.gap(t, start), t))]
        space = {t: self.gap(t, chosen[0]) for t in pool}
        while len(chosen) < min(count, len(pool)):
            pick = max(pool, key=lambda t: (space[t], -t))
            chosen.append(pick)
            for t in pool:
                space[t] = min(space[t], self.gap(t, pick))
        return chosen

    # ---- 一個國家 ----
    def run(self):
        for code, kind, level, count, size, lon, lat in self.mission.get("placed", ()):
            spots = [t for t in range(len(self.built.terrain)) if self.land(t) and t not in self.city]
            units = [(kind, level, size)] * count
            if self.fill(code, units, self.nearest(spots, (lon, lat))):
                self.missing.append("%s 的 placed" % code)
        # 防守方先放：城市與難打的地形歸他們。
        order = sorted(self.mission["roster"], key=lambda c: c in self.attackers)
        for code in order:
            if self.owners.get(code):
                self.nation(code)
        if self.missing:
            raise SystemExit("%s：以下部隊放不下，請縮小編制或多給幾座城 ——\n  %s"
                             % (self.mission["id"], "\n  ".join(self.missing)))
        return self.lines

    def nation(self, code):
        # (兵種, 等級, 支數) 或 (兵種, 等級, 支數, 編制)；編制省略就是一個編制。
        units = [(e[0], e[1], e[3] if len(e) > 3 else 1) for e in self.mission["roster"][code] for _ in range(e[2])]
        army = [u for u in units if u[0] not in NAVAL_KINDS]
        navy = [u for u in units if u[0] in NAVAL_KINDS]
        friends = set(self.side(code))
        # 名單裡沒有陣營的是中立國（瑞士、土耳其），不是敵人。
        foes = {c for members in self.mission["blocs"].values() if code in friends for c in members if c not in friends} \
            if any(code in m for m in self.mission["blocs"].values()) else set()
        ids = self.owners[code]
        cities = [self.tile(p) for p in ids]
        mine = lambda t: self.holder(t) == code
        ours = lambda t: self.holder(t) in friends
        hostile = [t for t in range(len(self.built.terrain)) if self.holder(t) in foes]

        # 離敵境幾格（只走我方的土地）；走不到的陸塊不在裡面。
        threat = self.field(hostile, ours)
        for t in hostile:
            threat.pop(t, None)
        home = self.field(cities, ours)
        sector = [self.tile(self.keys["prov_" + k]) for k in self.mission.get("sector", {}).get(code, ())]
        if sector:
            home = self.field(sector, ours)
        reach = [t for t in threat if t in home]
        own_front = [t for t in reach if mine(t) and threat[t] <= 2]
        if own_front and not sector:
            reach = [t for t in reach if mine(t) or home[t] <= 2]

        attacking = code in self.attackers
        if attacking:
            army = self.attack(code, army, navy, cities, threat, home, reach, hostile, friends, foes)
        else:
            army = self.defend(code, army, cities, threat, home, reach, hostile, sector)
        # 還沒放完的：從前線往後找，再不行就放在自己的城市附近。
        rest = sorted(reach, key=lambda t: (threat[t], t)) + sorted(home, key=lambda t: (home[t], t))
        army = self.fill(code, army, rest)
        if army:
            # 自己的島擺滿了：借駐盟友的地方。
            near = [self.tile(p) for c in friends for p in self.owners.get(c, ())]
            near = self.field(sorted(near, key=lambda t: min(self.gap(t, c) for c in cities)), ours)
            army = self.fill(code, army, sorted(near, key=lambda t: (min(self.gap(t, c) for c in cities), t)))
        if army:
            self.missing.append("%s 還有 %d 支陸軍" % (code, len(army)))
        self.navy(code, navy, cities, hostile, attacking)

    def guards(self, code, army, cities, near, share):
        """後方的城各留一支最弱的步兵。"""
        rear = [t for t in cities if t not in near and t not in self.taken]
        rear.sort(key=lambda t: (-self.built.provinces[self.city[t]][1], t))
        weak = sorted((u for u in army if u[0] == "INFANTRY"), key=lambda u: (u[1], u[2]))
        for unit, t in list(zip(weak, rear))[:int(len(army) * share)]:
            army.remove(unit)
            self.put(code, unit, t)

    def attack(self, code, army, navy, cities, threat, home, reach, hostile, friends, foes):
        army = list(army)
        goals = [g for g in self.goals if self.holder(g) in foes] or \
                sorted((t for t in self.city if self.holder(t) in foes), key=lambda t: min(self.gap(t, c) for c in cities))[:2]
        self.guards(code, army, cities, [t for t in cities if threat.get(t, FAR) <= 3], 0.2)

        # 上船。船的位置由 [navy] 決定，這裡只先挑好誰上船。
        ships = sum(1 for u in navy if u[0] == "TRANSPORT_SHIP")
        room = min(ships * TRANSPORT_CAPACITY, int(len(army) * (0.4 if reach else 0.7) + 0.5))
        boarding = sorted((u for u in army if u[0] in BOARDING), key=lambda u: BOARDING.index(u[0]))
        if reach:
            boarding = [u for u in boarding if u[0] == "MARINE"]
        self.aboard = boarding[:room]
        for unit in self.aboard:
            army.remove(unit)

        if not reach:
            # 對岸待命：離目標最近的岸邊。
            shore = sorted(home, key=lambda t: (min(self.gap(t, g) for g in goals) + 0.5 * home[t], t))
            return self.fill(code, sorted(army, key=lambda u: u[0] in REAR_KINDS), shore)

        # 發起點：每個目標在我方邊界上最近的一格（走陸路，不經過中立國）。
        closest = min(threat[t] for t in reach)
        edge = [t for t in reach if threat[t] == closest]
        passable = lambda t: self.holder(t) in friends or self.holder(t) in foes
        axes = []
        for goal in goals:
            way = self.field([goal], passable)
            start = min(edge, key=lambda t: (way.get(t, FAR), self.gap(t, goal), t))
            if way.get(start, FAR) < FAR and all(self.gap(start, a[0]) > 3 for a in axes):
                axes.append((start, way))
        if not axes:
            axes = [(min(edge, key=lambda t: (min(self.gap(t, g) for g in goals), t)), {})]

        picket = [u for u in army if u[0] == "INFANTRY"]
        picket = sorted(picket, key=lambda u: (u[1], u[2]))[:int(len(army) * 0.3)]
        for unit in picket:
            army.remove(unit)
        army.sort(key=lambda u: (u[0] in REAR_KINDS, u[0] not in FAST_KINDS, -u[1], -u[2]))
        groups = [army[i::len(axes)] for i in range(len(axes))]
        left = []
        for (start, way), group in zip(axes, groups):
            # 已經越過邊界的：目標方向上、敵境一兩格深的地方，不貼著敵人的城。
            deep = self.field([start], lambda t: self.holder(t) in foes)
            ahead = sorted((t for t in deep if 1 <= deep[t] <= 2 and t not in self.city and self.holder(t) in foes),
                           key=lambda t: (way.get(t, FAR), deep[t], t))
            vanguard = [u for u in group if u[0] in FAST_KINDS][:max(1, len(group) // 5)]
            stay = self.fill(code, vanguard, ahead)
            for unit in vanguard:
                group.remove(unit)
            group = stay + group
            # 其餘沿著邊界展開三排。
            band = sorted((t for t in reach if threat[t] <= 3),
                          key=lambda t: (self.gap(t, start) + 0.4 * threat[t], t))
            band = [t for t in band if t not in self.taken][:len(group) + 2]
            band.sort(key=lambda t: (threat[t], self.gap(t, start), t))
            left += self.fill(code, group, band)
        left += self.fill(code, picket, self.spaced(edge, len(picket), axes[0][0]))
        return left

    def defend(self, code, army, cities, threat, home, reach, hostile, sector):
        army = list(army)
        vital = [g for g in self.goals if self.holder(g) in self.side(code) and (g in cities or g in home)]
        line = [t for t in reach if threat[t] <= 3]
        if not line:
            # 沒有陸地邊界：防線就是海岸，重點在目標附近。
            focus = vital or sector or sorted(cities, key=lambda t: (min([self.gap(t, h) for h in hostile] or [0]), t))[:2]
            line = [t for t in home if any(j in self.sea for j in self.around(t))
                    ]
            nearest = min([self.gap(t, f) for t in line for f in focus] or [0])
            line = [t for t in line if min(self.gap(t, f) for f in focus) <= max(7, nearest + 5)] or list(home)
        elif not any(self.holder(t) == code for t in line):
            # 在盟友的土地上協防：守離自己最近的那一段。
            line = sorted(line, key=lambda t: (home[t], t))[:max(8, 3 * len(army))]
        near = set(line)
        self.guards(code, army, cities, near | set(vital), 0.25)

        # 目標城市：城裡一支步兵，外圍是司令部、防空與兩三支能打的。
        infantry = sorted((u for u in army if u[0] == "INFANTRY"), key=lambda u: (-u[1], -u[2]))
        others = [u for u in army if u[0] in ("HEADQUARTERS", "ANTI_AIR")]
        for i, goal in enumerate(vital):
            ring = [goal] + sorted((t for t in self.around(goal) if t in home), key=lambda t: (threat.get(t, FAR), t))
            quota = max(1, int(len(army) * 0.28 / len(vital)))
            group = infantry[i::len(vital)][:quota] + others[i::len(vital)][:2]
            for unit in group:
                army.remove(unit)
            army += self.fill(code, group, ring)
        front = [u for u in army if u[0] not in REAR_KINDS and u[0] not in FAST_KINDS]
        rear = [u for u in army if u not in front]

        # 防線：均勻分佈，每個點再往旁邊挪到最好守的那一格。
        def worth(t):
            return (3 if t in self.city else 0) + {"h": 2, "^": 2, "f": 1, "j": 1}.get(self.built.terrain[t], 0)
        middle = min(line, key=lambda t: (min([self.gap(t, g) for g in vital or cities]), t))
        second = [t for t in line if threat.get(t, 2) == 2] or line
        posts = []
        for post in self.spaced(second, len(front), middle):
            options = [t for t in [post] + self.around(post) if t in near and t not in self.taken and t not in posts]
            if options:
                posts.append(max(options, key=lambda t: (worth(t), t == post, -t)))
        left = self.fill(code, front, posts)
        # 火炮在防線後面一格，裝甲是防線與目標之間的預備隊。
        behind = [t for t in home if t not in near or threat.get(t, 0) == 3]
        anchor = posts[:] or [middle]
        close = lambda t: min(self.gap(t, p) for p in anchor)
        guns = [u for u in rear if u[0] not in FAST_KINDS]
        spots = self.spaced([t for t in behind if close(t) <= 2] or behind, len(guns), middle)
        left += self.fill(code, guns, spots)
        fast = [u for u in rear if u[0] in FAST_KINDS]
        focus = vital or [middle]
        reserve = sorted(behind, key=lambda t: (min(self.gap(t, middle) + self.gap(t, f) for f in focus), close(t), t))
        left += self.fill(code, fast, reserve[::2] + reserve[1::2])
        return left

    # ---- 海軍 ----
    def navy(self, code, navy, cities, hostile, attacking):
        if not navy:
            return
        shore = [t for t in self.sea if any(self.holder(j) == code for j in self.around(t))]
        water = self.field(shore, lambda t: t in self.sea)
        fleet = self.mission.get("fleet", {}).get(code)
        if fleet and not isinstance(fleet, dict):
            fleet = {"*": fleet}
        free = lambda: [t for t in self.sea if t not in self.taken]
        if attacking or fleet:
            coast = self.field([t for t in hostile if any(j in self.sea for j in self.around(t))], lambda t: t in self.sea)
            targets = [g for g in self.goals if self.holder(g) not in self.side(code)] or self.goals
            stations = []
            for goal in targets:
                spots = [t for t in water if coast.get(t, FAR) >= 4]
                if spots:
                    spot = min(spots, key=lambda t: (self.gap(t, goal) + 0.3 * min(water[t], 40), t))
                    if all(self.gap(spot, s) > 5 for s in stations):
                        stations.append(spot)
            stations = stations or shore[:1]
        # 運輸艦先放，讓船上的部隊跟著它。
        groups = {}
        for unit in navy:
            groups.setdefault(unit[0], []).append(unit)
        passengers = list(getattr(self, "aboard", ())) if attacking else []
        for kind in sorted(groups, key=lambda k: (k != "TRANSPORT_SHIP", k != "CARRIER", k)):
            for i, unit in enumerate(groups[kind]):
                pool = free()
                if not pool:
                    self.missing.append("%s 的%s沒有海可以放" % (code, kind))
                    return
                if fleet:
                    where = fleet.get(kind) or fleet.get("*")
                    where = where if isinstance(where, list) else [where]
                    spot = self.nearest(pool, where[i % len(where)])[0]
                elif attacking:
                    base = stations[i % len(stations)]
                    depth = {"CARRIER": 5, "TRANSPORT_SHIP": 4}.get(kind, 3)
                    good = [t for t in pool if t in water and coast.get(t, FAR) >= depth] or pool
                    spot = min(good, key=lambda t: (self.gap(t, base), t))
                else:
                    # 守方的船貼著自己的海岸，從目標與大港開始輪流停。
                    ports = [c for c in self.goals if self.holder(c) in self.side(code)] + \
                        sorted((c for c in cities if any(j in self.sea for j in self.around(c))),
                               key=lambda c: (-self.built.provinces[self.city[c]][1], c))
                    port = (ports or cities)[i % len(ports or cities)]
                    good = [t for t in pool if t in water and water[t] <= (3 if kind == "SUBMARINE" else 1)] or pool
                    spot = min(good, key=lambda t: (self.gap(t, port), t))
                self.put(code, unit, spot)
                if kind == "TRANSPORT_SHIP":
                    # 平均分到每一艘。
                    ships = len(groups[kind])
                    for passenger in passengers[i::ships][:TRANSPORT_CAPACITY]:
                        self.put(code, passenger, spot, aboard=True)


def campaign_units(built, owners, everyone, mission, taken):
    return Deployment(built, owners, everyone, mission, taken).run()


def _write_theatre(theatre):
    built = build_theatre(theatre)
    passes = carve_passes(built)
    path = write_map(built)
    built.grid = None       # 裡面有 lambda，不能跨行程傳；主行程自己再算一份
    return built, passes, path


def main():
    os.makedirs(MAPS_DIR, exist_ok=True)
    os.makedirs(SCEN_DIR, exist_ok=True)

    built_maps = {}
    for definition in MAP_DEFS:
        built = build_map(**definition)
        built_maps[built.id] = built
        passes = carve_passes(built)
        path = write_map(built)
        land = sum(1 for t in built.terrain if t not in "~-")
        print("map %-13s %3dx%-3d  provinces %3d  land %4d  -> %s"
              % (built.id, built.grid.cols, built.grid.rows,
                 len(built.provinces), land, os.path.relpath(path, ROOT)))
        if built.rescued:
            print("    海岸線內縮，靠城市錨點補救 %d 座城" % built.rescued)
        if passes:
            print("    替輪車開路，改了 %d 格" % passes)
        for key, reason in built.dropped:
            print("    - %s 放不下：%s" % (key, reason))

    # 戰區彼此獨立，分給幾個行程一起算；map 保留順序，所以輸出每次都一樣。
    with ProcessPoolExecutor() as pool:
        results = list(pool.map(_write_theatre, theatres.THEATRES))
    for theatre, (built, passes, path) in zip(theatres.THEATRES, results):
        built.grid = theatres.grid_for(theatre)
        built_maps[built.id] = built
        land = sum(1 for t in built.terrain if t not in "~-")
        print("map %-13s %3dx%-3d  provinces %3d  land %4d  -> %s"
              % (built.id, built.grid.cols, built.grid.rows,
                 len(built.provinces), land, os.path.relpath(path, ROOT)))

    world = built_maps["world"]
    errors = topology.check(world)
    if errors:
        print("世界地圖的拓撲檢查失敗（見 tools/topology.py）：", file=sys.stderr)
        for line in errors:
            print("    " + line, file=sys.stderr)
        sys.exit(1)

    print(write_conquest(world, "conquest_1939", "scn_conquest_1939",
                         "scn_conquest_1939_desc", 10, places.WW2_MERGE, 1939,
                         turtle=places.WW2_NEUTRALS, blocs=places.WW2_BLOCS,
                         overrides=places.WW2_PROVINCE_OWNERS,
                         renames=places.WW2_RENAMES,
                         war_turns=places.WW2_WAR_TURNS, start_month=9,
                         turn_limit=places.CONQUEST_TURN_LIMIT,
                         extra_units=places.CONQUEST_EXTRA_UNITS.get(1939, ()),
                         aggressors=places.CONQUEST_AGGRESSORS[1939],
                         funds_bonus=places.WW2_1939_FUNDS_BONUS))
    print(write_conquest(world, "conquest_1943", "scn_conquest_1943",
                         "scn_conquest_1943_desc", 20, places.WW2_MERGE, 1943,
                         turtle=places.WW2_NEUTRALS, blocs=places.WW2_1943_BLOCS,
                         overrides=places.WW2_1943_PROVINCE_OWNERS,
                         renames=places.WW2_RENAMES, start_month=3,
                         turn_limit=places.CONQUEST_TURN_LIMIT,
                         extra_units=places.CONQUEST_EXTRA_UNITS.get(1943, ()),
                         aggressors=places.CONQUEST_AGGRESSORS[1943]))
    print(write_conquest(world, "conquest_1950", "scn_conquest_1950",
                         "scn_conquest_1950_desc", 30, places.COLD_WAR_1950_MERGE, 1950,
                         turtle=unaligned(places.COLD_WAR_1950_BLOCS),
                         blocs=places.COLD_WAR_1950_BLOCS,
                         overrides=places.COLD_WAR_1950_PROVINCE_OWNERS,
                         renames=places.COLD_WAR_RENAMES, start_month=1,
                         turn_limit=places.CONQUEST_TURN_LIMIT,
                         extra_units=places.CONQUEST_EXTRA_UNITS.get(1950, ()),
                         aggressors=places.CONQUEST_AGGRESSORS[1950]))
    print(write_conquest(world, "conquest_1980", "scn_conquest_1980",
                         "scn_conquest_1980_desc", 40, None, 1980,
                         blocs=places.CONQUEST_1980_BLOCS,
                         overrides=places.CONQUEST_1980_PROVINCE_OWNERS,
                         renames=places.COLD_WAR_RENAMES, start_month=1,
                         turn_limit=places.CONQUEST_TURN_LIMIT,
                         extra_units=places.CONQUEST_EXTRA_UNITS.get(1980, ()),
                         aggressors=places.CONQUEST_AGGRESSORS[1980],
                         tech=places.CONQUEST_1980_TECH,
                         playable=set(places.CONQUEST_1980_REMNANTS),
                         formation_bonus={code: 1 for code in places.CONQUEST_1980_REMNANTS}))

    for mission in scn.CAMPAIGN:
        built = built_maps[mission["map"]]
        print(write_campaign(built, mission))


if __name__ == "__main__":
    main()
