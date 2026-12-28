// SPDX-FileCopyrightText: 2026 AcideFluorhydrique
// SPDX-License-Identifier: GPL-3.0-or-later

package io.github.acidefluorhydrique.mapconquer.world

import io.github.acidefluorhydrique.mapconquer.TestAssets
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * 直接拿正式的 assets 來驗。
 *
 * 地圖是工具產生的，最怕的就是「產生器改了、遊戲端沒跟上」——
 * 這組測試把地圖檔與 [MapLoader] 的約定釘住：只要任一邊變了而另一邊沒變，
 * CI 就會紅。
 */
class MapAssetTest {

    @Test
    fun `every shipped map parses`() {
        val ids = TestAssets.mapIds()
        assertTrue("assets/maps 是空的", ids.isNotEmpty())
        for (id in ids) {
            val map = TestAssets.cachedMap(id)
            assertEquals(id, map.id)
            assertTrue("$id: 尺寸不合理", map.cols > 8 && map.rows > 8)
            assertEquals("$id: 地形陣列長度", map.tileCount, map.terrain.size)
            assertEquals("$id: 省份陣列長度", map.tileCount, map.provinceOf.size)
            assertTrue("$id: 沒有省份", map.provinces.isNotEmpty())
        }
    }

    @Test
    fun `neighbour relation is symmetric and never leaves the grid`() {
        for (id in TestAssets.mapIds()) {
            val map = TestAssets.cachedMap(id)
            val mine = IntArray(6)
            val theirs = IntArray(6)
            for (tile in 0 until map.tileCount) {
                val count = map.neighbours(tile, mine)
                assertTrue("$id: 鄰居數 $count", count in 2..6)
                for (i in 0 until count) {
                    val other = mine[i]
                    assertTrue("$id: 鄰居越界", other in 0 until map.tileCount)
                    val back = map.neighbours(other, theirs)
                    var found = false
                    for (j in 0 until back) if (theirs[j] == tile) found = true
                    assertTrue("$id: $tile -> $other 不對稱", found)
                }
                // 鄰居一定恰好一格遠。
                for (i in 0 until count) {
                    assertEquals("$id: 距離不是 1", 1, map.distance(tile, mine[i]))
                }
            }
        }
    }

    @Test
    fun `provinces are land, self consistent and hold their capital`() {
        for (id in TestAssets.mapIds()) {
            val map = TestAssets.cachedMap(id)
            for (province in map.provinces) {
                assertTrue("$id/${province.nameKey}: 沒有任何格子", province.tiles.isNotEmpty())
                assertTrue(
                    "$id/${province.nameKey}: 省會不在自己的省裡",
                    map.provinceOf[province.capitalTile] == province.id
                )
                assertTrue(
                    "$id/${province.nameKey}: 省會在水上",
                    map.isLand(province.capitalTile)
                )
                for (tile in province.tiles) {
                    assertEquals("$id: 逐格省份對不上", province.id, map.provinceOf[tile])
                    assertTrue("$id/${province.nameKey}: 省份含水格", map.isLand(tile))
                }
                assertFalse("$id: 省份把自己列成鄰居", province.neighbours.contains(province.id))
                for (n in province.neighbours) {
                    assertTrue("$id: 鄰省 id 越界", n in map.provinces.indices)
                    assertTrue(
                        "$id: 鄰接不對稱 ${province.id} <-> $n",
                        map.provinces[n].neighbours.contains(province.id)
                    )
                }
            }
        }
    }

    /**
     * 城市格自己就是一種地形：誰都進得去，不沿用底下的山或叢林。
     * 原本拉薩與迪化坐在山地格上，輪車進不去、缺補給的步兵也進不去。
     */
    @Test
    fun `every city stands on city terrain, which anything can enter`() {
        assertTrue(Terrain.CITY.vehiclePassable)
        assertEquals(1, Terrain.CITY.moveCost)
        for (id in TestAssets.mapIds()) {
            val map = TestAssets.cachedMap(id)
            for (province in map.provinces) {
                if (!province.hasCity) continue
                assertEquals(
                    "$id/${province.nameKey}: 城市格的地形",
                    Terrain.CITY, map.terrainAt(province.capitalTile)
                )
            }
            val cities = map.provinces.filter { it.hasCity }.map { it.capitalTile }.toSet()
            for (tile in 0 until map.tileCount) {
                if (map.terrainAt(tile) == Terrain.CITY) assertTrue("$id: 沒有城的格子不該是城市地形", tile in cities)
            }
        }
    }

    /**
     * 同一塊陸地上的城市，輪車彼此都走得到。
     *
     * 山脈在大格子的地圖上會變成沒有缺口的牆：洛磯山曾經把整個太平洋岸關在外面，
     * 草原上的戰車到不了任何一座西岸的港口。產生器現在會替輪車開山口
     * （tools/genworld.py 的 carve_passes），這裡把它釘住。
     */
    @Test
    fun `vehicles can drive between any two cities on the same landmass`() {
        for (id in TestAssets.mapIds()) {
            val map = TestAssets.cachedMap(id)
            val buf = IntArray(6)
            fun flood(start: Int, into: IntArray, label: Int, open: (Int) -> Boolean) {
                val stack = ArrayList<Int>()
                into[start] = label
                stack.add(start)
                while (stack.isNotEmpty()) {
                    val tile = stack.removeAt(stack.size - 1)
                    val n = map.neighbours(tile, buf)
                    for (i in 0 until n) {
                        val other = buf[i]
                        if (into[other] < 0 && open(other)) {
                            into[other] = label
                            stack.add(other)
                        }
                    }
                }
            }
            val land = IntArray(map.tileCount) { -1 }
            val road = IntArray(map.tileCount) { -1 }
            for (tile in 0 until map.tileCount) {
                if (map.isLand(tile) && land[tile] < 0) flood(tile, land, tile) { map.isLand(it) }
            }
            val drivable = { tile: Int -> map.isLand(tile) && map.terrainAt(tile).vehiclePassable }
            val cities = map.provinces.filter { it.hasCity }
            for (city in cities) {
                if (road[city.capitalTile] < 0) flood(city.capitalTile, road, city.capitalTile, drivable)
            }
            val hub = HashMap<Int, Province>()
            for (city in cities) {
                val first = hub.getOrPut(land[city.capitalTile]) { city }
                assertEquals(
                    "$id: 輪車從 ${first.nameKey} 開不到 ${city.nameKey}",
                    road[first.capitalTile], road[city.capitalTile]
                )
            }
        }
    }

    @Test
    fun `every land tile belongs to a province and every water tile does not`() {
        for (id in TestAssets.mapIds()) {
            val map = TestAssets.cachedMap(id)
            for (tile in 0 until map.tileCount) {
                if (map.isLand(tile)) {
                    assertTrue("$id: 陸地無主 tile=$tile", map.provinceOf[tile] >= 0)
                } else {
                    assertEquals("$id: 水域被劃進省份 tile=$tile", -1, map.provinceOf[tile])
                }
            }
        }
    }

    @Test
    fun `coastal flag matches the terrain`() {
        for (id in TestAssets.mapIds()) {
            val map = TestAssets.cachedMap(id)
            val buf = IntArray(6)
            for (province in map.provinces) {
                val touchesWater = province.tiles.any { map.isCoastal(it, buf) }
                assertEquals("$id/${province.nameKey}: coastal 旗標不符", touchesWater, province.coastal)
            }
        }
    }

    @Test
    fun `the world map is recognisably a world`() {
        val world = TestAssets.cachedMap("world")
        val land = (0 until world.tileCount).count { world.isLand(it) }
        val ratio = land * 100 / world.tileCount
        // 這是防止產生器徹底壞掉（整張變海或整張變陸）的護欄，不是真實世界的
        // 海陸比。世界地圖刻意把太平洋與大西洋壓扁、把北緯 60–72 度拉寬，
        // 陸地佔比本來就遠高於真實的三成 —— 補上芬蘭、日德蘭、印度河流域之後
        // 約在 46%。
        assertTrue("陸地比例 $ratio% 不合理", ratio in 20..55)
        assertTrue("城市太少", world.provinces.count { it.hasCity } > 100)
        assertTrue("首都級城市太少", world.provinces.count { it.cityTier >= 4 } >= 8)
    }

    @Test
    fun `fingerprint is stable for the same map and differs between maps`() {
        val ids = TestAssets.mapIds()
        for (id in ids) {
            assertEquals("$id: 同一份檔案讀兩次，指紋不同", TestAssets.map(id).fingerprint,
                TestAssets.cachedMap(id).fingerprint)
        }
        val prints = ids.map { TestAssets.cachedMap(it).fingerprint }
        assertEquals("兩張不同的地圖指紋相同", prints.size, prints.toSet().size)
    }

    @Test
    fun `fingerprint notices a single changed tile`() {
        val world = TestAssets.cachedMap("world")
        val terrain = world.terrain.copyOf()
        val tile = (0 until world.tileCount).first { world.isLand(it) }
        terrain[tile] = (terrain[tile] + 1).toByte()
        val edited = WorldMap(world.id, world.cols, world.rows, terrain, world.provinceOf,
            world.provinces, world.wrapX)
        assertNotEquals(world.fingerprint, edited.fingerprint)
    }

    /**
     * 海峽兩岸的城市格在網格上曾經直接相鄰（釜山—福岡、佛羅里達—哈瓦那），
     * 地圖上看起來隔著海，部隊卻走得過去。產生器現在有拓撲檢查
     * （tools/topology.py），這裡在遊戲端的讀檔結果上再釘一次。
     */
    @Test
    fun `straits on the world map are water all the way across`() {
        val world = TestAssets.cachedMap("world")
        val byKey = world.provinces.associateBy { it.nameKey }
        val buf = IntArray(6)
        fun landTouches(a: String, b: String): Boolean {
            val pa = byKey.getValue(a)
            val pb = byKey.getValue(b)
            return pa.tiles.any { tile ->
                val n = world.neighbours(tile, buf)
                (0 until n).any { world.isLand(buf[it]) && world.provinceOf[buf[it]] == pb.id }
            }
        }
        for ((a, b) in listOf(
            "prov_busan" to "prov_fukuoka",
            "prov_miami" to "prov_havana",
            "prov_london" to "prov_paris",
            "prov_helsinki" to "prov_riga",
            "prov_taipei" to "prov_shanghai",
            "prov_copenhagen" to "prov_gothenburg",
            "prov_gibraltar" to "prov_casablanca"
        )) {
            if (a in byKey && b in byKey) assertFalse("$a 與 $b 之間應該是海", landTouches(a, b))
        }
    }

    /** 戰區圖一格幾十公里，最窄四公里的厄勒海峽曾經整條漏掉：丹麥走路就到得了瑞典。 */
    @Test
    fun `denmark and sweden are separated by water on every map`() {
        var checked = 0
        for (id in TestAssets.mapIds()) {
            val map = TestAssets.cachedMap(id)
            val zealand = map.provinces.firstOrNull { it.nameKey == "prov_copenhagen" } ?: continue
            val sweden = map.provinces.filter { it.nameKey in setOf("prov_gothenburg", "prov_malmo") }.map { it.id }
            val buf = IntArray(6)
            for (tile in zealand.tiles) {
                val n = map.neighbours(tile, buf)
                for (i in 0 until n) {
                    assertFalse("$id：西蘭島跟瑞典相連", map.isLand(buf[i]) && map.provinceOf[buf[i]] in sweden)
                }
            }
            checked++
        }
        assertTrue("至少世界、1985 年歐洲與挪威三張", checked >= 3)
    }

    /** 英國在世界地圖上曾經只有一到三格寬，部隊連轉身的地方都沒有。 */
    @Test
    fun `britain is wide enough to fight in`() {
        val world = TestAssets.cachedMap("world")
        val tiles = world.provinces
            .filter { it.nameKey in setOf("prov_london", "prov_manchester", "prov_edinburgh") }
            .flatMap { it.tiles.toList() }
        assertTrue("只有 ${tiles.size} 格", tiles.size >= 20)
        val widest = tiles.groupBy { world.rowOf(it) }.values.maxOf { it.size }
        assertTrue("最寬只有 $widest 格", widest >= 4)
    }
}
