// SPDX-FileCopyrightText: 2026 AcideFluorhydrique
// SPDX-License-Identifier: GPL-3.0-or-later

package io.github.acidefluorhydrique.mapconquer.game

import io.github.acidefluorhydrique.mapconquer.TestAssets
import io.github.acidefluorhydrique.mapconquer.units.ArmyUnit
import io.github.acidefluorhydrique.mapconquer.units.UnitKind
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * 劇本檔與地圖檔之間的交叉驗證。
 *
 * 這些都是產生器產出的資料，最容易壞在「省份 id 對不上地圖」這種地方 ——
 * 而那種錯誤在遊戲裡的表現是靜悄悄地把一個國家生在海裡，很難靠玩發現。
 */
class ScenarioAssetTest {

    @Test
    fun `every shipped scenario parses and points at a real map`() {
        val ids = TestAssets.scenarioIds()
        assertTrue("assets/scenarios 是空的", ids.isNotEmpty())
        assertTrue("至少要有一個征服劇本", ids.any { it.startsWith("conquest") })
        assertTrue("至少要有一個戰役關卡", ids.any { it.startsWith("campaign") })

        for (id in ids) {
            val scenario = TestAssets.scenario(id)
            assertEquals(id, scenario.id)
            assertTrue("$id: 沒有國家", scenario.nations.isNotEmpty())
            assertTrue("$id: 地圖不存在", TestAssets.mapIds().contains(scenario.mapId))
        }
    }

    @Test
    fun `owners, capitals and units all land inside the map`() {
        for (id in TestAssets.scenarioIds()) {
            val scenario = TestAssets.scenario(id)
            val map = TestAssets.cachedMap(scenario.mapId)
            val codes = scenario.nations.map { it.code }.toSet()

            for (nation in scenario.nations) {
                // 開局不在圖上的預備國家沒有首都（劇情事件才把它帶進場）。
                val landless = nation.code !in scenario.ownership
                assertTrue(
                    "$id/${nation.code}: 首都省份 ${nation.capitalProvince} 越界",
                    if (landless) nation.capitalProvince == -1 else nation.capitalProvince in map.provinces.indices
                )
                assertTrue(
                    "$id/${nation.code}: 沒有地也沒有劇情會用到它",
                    !landless || scenario.story.any { e ->
                        e.effects.any { it is StoryEffect.Join && it.code == nation.code }
                    }
                )
                assertEquals("$id/${nation.code}: 科技必須六項", 6, nation.tech.size)
                assertTrue("$id/${nation.code}: 開局資金", nation.funds > 0)
            }
            assertEquals("$id: 國家代碼重複", codes.size, scenario.nations.size)

            val claimed = HashSet<Int>()
            for ((code, provinces) in scenario.ownership) {
                assertTrue("$id: 未知國家 $code", codes.contains(code))
                for (pid in provinces) {
                    assertTrue("$id/$code: 省份 $pid 越界", pid in map.provinces.indices)
                    assertTrue("$id: 省份 $pid 被兩個國家宣稱", claimed.add(pid))
                }
            }

            for (unit in scenario.startingUnits) {
                assertTrue("$id: 未知國家 ${unit.nationCode}", codes.contains(unit.nationCode))
                assertNotNull("$id: 未知兵種 ${unit.kindName}", UnitKind.byName(unit.kindName))
                assertTrue(
                    "$id: 部隊座標 ${unit.col},${unit.row} 越界",
                    map.inBounds(unit.col, unit.row)
                )
                val kind = UnitKind.byName(unit.kindName)!!
                val tile = map.index(unit.col, unit.row)
                if (kind.isNaval) {
                    assertTrue("$id: 軍艦被放在陸地上 ${unit.col},${unit.row}", map.isWater(tile))
                } else {
                    // 水上的陸軍只有一種：開局就在自己運輸艦上的登陸部隊，而且不能超載。
                    val sameTile = scenario.startingUnits.filter {
                        it.nationCode == unit.nationCode && it.col == unit.col && it.row == unit.row
                    }
                    val room = sameTile.count { it.kindName == "TRANSPORT_SHIP" } * UnitKind.TRANSPORT_SHIP.capacity
                    assertTrue(
                        "$id: 陸軍被放在水上 ${unit.col},${unit.row}",
                        map.isLand(tile) || sameTile.count { UnitKind.byName(it.kindName)?.isNaval == false } <= room
                    )
                }
            }

            for (code in scenario.playable) {
                assertTrue("$id: 可選國家 $code 不存在", codes.contains(code))
            }
        }
    }

    /**
     * 陣營是關係表的來源，不是關係表的註解。
     *
     * 交戰關係由陣營推導出來（見 tools/genworld.py 的 bloc_wars），所以這裡
     * 反過來驗：同陣營之間不該有任何 WAR，不同陣營之間每一對都要有。
     * 手寫關係表最典型的漏就是「對法國宣戰了但忘了對比利時宣戰」。
     */
    /**
     * 以 @ 開頭的國旗是遊戲自己畫的（render/FlagArt.kt），只認得這幾個代號。
     * 產生器打錯一個字，那一國就會默默變成沒有國旗 —— 在這裡攔下來。
     */
    @Test
    fun `every drawn flag is one the game knows how to draw`() {
        val drawn = setOf("@su", "@reich", "@gdr", "@rvn", "@yug")
        for (id in TestAssets.scenarioIds()) {
            for (nation in TestAssets.scenario(id).nations) {
                if (nation.flag.startsWith("@")) {
                    assertTrue("$id/${nation.code}: 不認得的國旗 ${nation.flag}", nation.flag in drawn)
                }
            }
        }
    }

    @Test
    fun `blocs and declared wars agree with each other`() {
        for (id in TestAssets.scenarioIds()) {
            val scenario = TestAssets.scenario(id)
            val bloc = scenario.nations.associate { it.code to it.bloc }
            val atWar = HashSet<String>()
            for ((a, b, relation) in scenario.relations) {
                if (relation != Relation.WAR) continue
                atWar.add(if (a < b) "$a|$b" else "$b|$a")
                val blocA = bloc[a].orEmpty()
                val blocB = bloc[b].orEmpty()
                assertTrue(
                    "$id: $a 與 $b 同屬 $blocA 卻在交戰",
                    blocA.isEmpty() || blocA != blocB
                )
            }
            val aligned = scenario.nations.filter { it.bloc.isNotEmpty() }
            for (x in aligned) {
                for (y in aligned) {
                    if (x.code >= y.code || x.bloc == y.bloc) continue
                    // 雙方都在第 1 回合參戰才該開局就在打；有一方晚參戰就該是和平。
                    val fromStart = x.warTurn <= 1 && y.warTurn <= 1
                    assertEquals(
                        "$id: ${x.code}(${x.bloc}, 第 ${x.warTurn} 回合) 與 " +
                            "${y.code}(${y.bloc}, 第 ${y.warTurn} 回合) 的開局關係不對",
                        fromStart, atWar.contains("${x.code}|${y.code}")
                    )
                }
            }
        }
    }

    @Test
    fun `campaign chapters split into two routes and unlock along them`() {
        val campaign = CampaignOrder.sorted(
            TestAssets.scenarioIds().map { TestAssets.scenario(it) }.filter { it.mode == GameMode.CAMPAIGN }
        )
        assertTrue("每一關都要有章節與路線", campaign.all { it.chapter.isNotEmpty() && it.route.isNotEmpty() })
        for (chapter in CampaignOrder.CHAPTERS) {
            val routes = campaign.filter { it.chapter == chapter }.groupBy { it.route }
            // 灰燼戰爭只有聯合國軍一條：敵人是玩家不能選的灰燼軍團。
            assertEquals("$chapter 的路線數", if (chapter == "ashen_war") 1 else 2, routes.size)
            for ((route, missions) in routes) {
                assertEquals(
                    "$chapter/$route 的關卡順序有重複",
                    missions.size, missions.map { it.order }.toSet().size
                )
            }
            assertEquals("$chapter 的兩條路線要一樣長", 1, routes.values.map { it.size }.toSet().size)
        }

        val cleared = HashSet<String>()
        val stars: (String) -> Int = { if (it in cleared) 3 else 0 }
        fun unlocked(s: Scenario) = CampaignOrder.isUnlocked(campaign, campaign.indexOf(s), stars)

        val firstChapter = campaign.filter { it.chapter == CampaignOrder.CHAPTERS[0] }
        val routes = firstChapter.groupBy { it.route }.values.map { r -> r.sortedBy { it.order } }
        assertTrue("第一章每條路線的第一關都開著", routes.all { unlocked(it.first()) })
        val routeA = routes.first()
        assertFalse("前一關沒星，下一關不開", unlocked(routeA[1]))
        val nextOpener = campaign.filter { it.chapter == CampaignOrder.CHAPTERS[1] }.minByOrNull { it.order }!!
        assertFalse("前一章還沒打完，下一章不開", unlocked(nextOpener))

        routeA.take(CampaignOrder.CHAPTER_KEY - 1).forEach { cleared.add(it.id) }
        assertFalse("還差一關，下一章不開", unlocked(nextOpener))
        cleared.add(routeA[CampaignOrder.CHAPTER_KEY - 1].id)
        assertTrue("同一條路線打過三關，下一章就開", unlocked(nextOpener))

        // 改版在路線中間插了新關卡：後面打過的那一關不能因此鎖回去。
        assertFalse(unlocked(routeA.last()))
        cleared.add(routeA.last().id)
        assertTrue("打過的關卡永遠開著", unlocked(routeA.last()))

        routeA.forEach { cleared.add(it.id) }
        assertTrue("一條路線整條打完，這條路線的每一關都開著", routeA.all { unlocked(it) })
    }

    /** 1946 年的架空關卡裡二戰還沒結束，德國不能掛上聯邦德國的國旗。 */
    @Test
    fun `germany flies the iron cross for as long as the axis stands`() {
        for (id in TestAssets.scenarioIds()) {
            val scenario = TestAssets.scenario(id)
            for (nation in scenario.nations.filter { it.code == "DEU" && it.bloc == "AXIS" }) {
                assertEquals("$id", "@reich", nation.flag)
            }
        }
    }

    /** 海南與廣西是中國的；南方是南越加上美軍的基地。 */
    @Test
    fun `the vietnam map gives hainan to china and the south to south vietnam`() {
        val scenario = TestAssets.scenario("campaign_cw_02_indochina")
        val map = TestAssets.cachedMap(scenario.mapId)
        val owned = scenario.ownership.mapValues { (_, ids) -> ids.map { map.provinces[it].nameKey }.toSet() }
        assertTrue(owned.getValue("CHN").containsAll(listOf("prov_haikou", "prov_nanning")))
        assertTrue(owned.getValue("RVN").containsAll(listOf("prov_saigon", "prov_hue")))
        assertEquals("", scenario.nations.first { it.code == "CHN" }.bloc)
    }

    /**
     * 開局就能打：進攻方的部隊一出手就碰得到敵人的地盤，不必先走好幾回合。
     * 登陸部隊看的是載著它的船。
     */
    @Test
    fun `attackers start at the front, not at home`() {
        for (id in TestAssets.scenarioIds().filter { it.startsWith("campaign") }) {
            val scenario = TestAssets.scenario(id)
            val map = TestAssets.cachedMap(scenario.mapId)
            val playerBloc = scenario.nations.first { it.code == scenario.playable.first() }.bloc
            val capture = scenario.objectives.any { it.type == ObjectiveType.CAPTURE_PROVINCES }
            val bloc = scenario.nations.associate { it.code to it.bloc }
            val owner = HashMap<Int, String>()
            for ((code, ids) in scenario.ownership) for (pid in ids) owner[pid] = code
            fun attacks(code: String) = bloc.getValue(code).isNotEmpty() && (bloc[code] == playerBloc) == capture
            val hostile = (0 until map.tileCount).filter { tile ->
                val holder = owner[map.provinceOf[tile]]
                holder != null && bloc.getValue(holder).isNotEmpty() && !attacks(holder)
            }
            val gaps = scenario.startingUnits.filter { attacks(it.nationCode) }.map { unit ->
                hostile.minOf { map.distance(it, map.index(unit.col, unit.row)) }
            }
            val ready = gaps.count { it <= 8 }
            assertTrue("$id: 只有 $ready/${gaps.size} 支在前線", ready * 2 >= gaps.size)
        }
    }

    @Test
    fun `campaign missions declare objectives and a turn limit`() {
        for (id in TestAssets.scenarioIds().filter { it.startsWith("campaign") }) {
            val scenario = TestAssets.scenario(id)
            assertEquals("$id: 應該是戰役模式", GameMode.CAMPAIGN, scenario.mode)
            assertTrue("$id: 戰役必須有目標", scenario.objectives.isNotEmpty())
            assertTrue("$id: 戰役必須有回合上限", scenario.turnLimit > 0)
            assertEquals("$id: 星等門檻要有兩個", 2, scenario.starTurns.size)
            assertTrue("$id: 三星門檻應嚴於二星", scenario.starTurns[0] < scenario.starTurns[1])
            assertEquals("$id: 戰役只給一個可選陣營", 1, scenario.playable.size)

            val map = TestAssets.cachedMap(scenario.mapId)
            for (objective in scenario.objectives) {
                for (pid in objective.provinces) {
                    assertTrue("$id: 目標省份 $pid 越界", pid in map.provinces.indices)
                }
            }
            // 目標不能是自己開局就持有的省份，否則第一回合就通關了。
            // orEmpty() 沒有 IntArray? 的多載，所以老實地展開。
            val owned = scenario.ownership[scenario.playable.first()]?.toSet() ?: emptySet()
            for (objective in scenario.objectives) {
                if (objective.type != ObjectiveType.CAPTURE_PROVINCES) continue
                for (pid in objective.provinces) {
                    assertTrue("$id: 目標省份 $pid 開局就是自己的", !owned.contains(pid))
                }
            }
        }
    }

    @Test
    fun `star thresholds are reachable within the turn limit`() {
        for (id in TestAssets.scenarioIds().filter { it.startsWith("campaign") }) {
            val scenario = TestAssets.scenario(id)
            assertTrue("$id: 二星門檻超過回合上限", scenario.starTurns[1] <= scenario.turnLimit)
            assertEquals(3, scenario.starsFor(scenario.starTurns[0]))
            assertEquals(2, scenario.starsFor(scenario.starTurns[1]))
            assertEquals(1, scenario.starsFor(scenario.turnLimit))
        }
    }

    /** 劇本裡某國開局部隊的總生命（依編制與等級算）。 */
    private fun startingHp(scenario: Scenario, code: String): Int =
        scenario.startingUnits.filter { it.nationCode == code }.sumOf {
            ArmyUnit.maxHpFor(UnitKind.byName(it.kindName)!!, it.size, it.level)
        }

    @Test
    fun `allied poland fields more than the poland the axis player faces`() {
        val allied = TestAssets.scenario("campaign_ww2_01_poland")
        val axis = TestAssets.scenario("campaign_ww2_01_poland_axis")
        assertTrue(
            "盟國路線的波蘭要比軸心路線的厚",
            startingHp(allied, "POL") > startingHp(axis, "POL") * 5 / 4
        )
        assertTrue("盟國路線的波蘭要有兩編制的部隊", allied.startingUnits.any { it.nationCode == "POL" && it.size == 2 })
        assertTrue("軸心路線維持單編制", axis.startingUnits.filter { it.nationCode == "POL" }.all { it.size == 1 })
        assertTrue("劇本裡沒有指揮官的部隊不該帶著 \"-\"", allied.startingUnits.none { it.commanderId == "-" })
    }

    @Test
    fun `lhasa opens the 1950 conquest in nationalist hands, with a garrison`() {
        val scenario = TestAssets.scenario("conquest_1950")
        val map = TestAssets.cachedMap(scenario.mapId)
        val lhasa = map.provinces.first { it.nameKey == "prov_lhasa" }
        assertTrue("拉薩開局屬於中華民國", scenario.ownership["TWN"]!!.contains(lhasa.id))
        assertFalse("不屬於中華人民共和國", scenario.ownership["CHN"]!!.contains(lhasa.id))
        val tile = lhasa.capitalTile
        assertTrue(
            "拉薩城裡要有國軍守軍",
            scenario.startingUnits.any { it.nationCode == "TWN" && map.index(it.col, it.row) == tile }
        )
    }

    @Test
    fun `holding paris - the low countries are allies and the swiss are not`() {
        val scenario = TestAssets.scenario("campaign_ww2_02_france_allies")
        val map = TestAssets.cachedMap(scenario.mapId)
        val s = Session(map, scenario, Difficulty.OFFICER, "FRA", 1L)
        fun id(code: String) = s.nationByCode(code)!!.id

        for (ally in listOf("BEL", "NLD", "LUX", "GBR")) {
            assertTrue("$ally 是法國的盟友", s.diplomacy.isAllied(id("FRA"), id(ally)))
        }
        assertTrue("跟德國在打仗", s.isHostile(id("FRA"), id("DEU")))
        for (neutral in listOf("CHE", "ITA", "ESP")) {
            assertFalse("$neutral 是中立國，不是盟友", s.diplomacy.isAllied(id("FRA"), id(neutral)))
            assertFalse("$neutral 也不是敵人", s.isHostile(id("FRA"), id(neutral)))
        }
    }

    /**
     * 戰區地圖只畫戰役發生的地方：波蘭戰役裡沒有法國與蘇聯，法國戰役裡沒有波蘭。
     * 城市的歸屬是開戰當天的歸屬，所以沒有「早就被佔領卻還是中立國」這種事。
     */
    @Test
    fun `theatre missions carry only the nations that were there`() {
        val poland = TestAssets.scenario("campaign_ww2_01_poland")
        assertEquals("poland_1939", poland.mapId)
        assertEquals(setOf("POL", "DEU", "LTU", "SVK", "RUS"), poland.nations.map { it.code }.toSet())

        val france = TestAssets.scenario("campaign_ww2_02_france")
        assertEquals("france_1940", france.mapId)
        val there = france.nations.map { it.code }.toSet()
        assertEquals(setOf("DEU", "FRA", "GBR", "BEL", "NLD", "LUX", "CHE", "ITA", "ESP"), there)

        // 兩條路線共用同一張地圖與同一批國家。
        assertEquals(poland.mapId, TestAssets.scenario("campaign_ww2_01_poland_axis").mapId)
        assertEquals(france.mapId, TestAssets.scenario("campaign_ww2_02_france_allies").mapId)

        // 細節要比世界地圖多：波蘭自己就不只兩座城。
        val map = TestAssets.cachedMap(poland.mapId)
        assertTrue("波蘭至少十座城", poland.ownership["POL"]!!.size >= 10)
        assertTrue("每個省都有主人", poland.ownership.values.sumOf { it.size } == map.provinces.size)
        for (key in listOf("prov_warsaw", "prov_krakow", "prov_danzig", "prov_konigsberg")) {
            assertTrue("$key 要在地圖上", map.provinces.any { it.nameKey == key })
        }

        // 其餘戰役也各用自己的戰區，翻面的那一條路線共用同一張圖；只有一面的寫自己。
        val rest = listOf(
            TheatreCheck(
                "campaign_ww2_03_desert", "campaign_ww2_03_desert_axis", "desert_1942",
                setOf("GBR", "DEU", "ITA", "TUR", "USA"),
                listOf("prov_tripoli", "prov_tunis", "prov_el_alamein")
            ),
            TheatreCheck(
                "campaign_ww2_05_east_front", "campaign_ww2_05_east_front", "east_front_1943",
                setOf("RUS", "DEU", "FIN", "ROU", "HUN"),
                listOf("prov_kyiv", "prov_kharkiv", "prov_kursk")
            ),
            TheatreCheck(
                "campaign_ww2_04_south_seas", "campaign_ww2_04_south_seas_allies", "south_seas_1942",
                // 軸心路線接在 1941 年的菲律賓之後，美軍已經不在圖上。
                setOf("JPN", "GBR", "NLD", "THA"),
                listOf("prov_singapore", "prov_manila", "prov_saigon"),
                flipNations = setOf("JPN", "USA", "GBR", "NLD", "THA")
            ),
            TheatreCheck(
                "campaign_ww2_06_philippines", "campaign_ww2_06_philippines", "philippines_1944",
                setOf("USA", "JPN"),
                listOf("prov_manila", "prov_cebu", "prov_hollandia")
            ),
            TheatreCheck(
                "campaign_cw_01_suez", "campaign_cw_01_suez_west", "suez_1956",
                setOf("EGY", "FRA", "ISR", "ITA", "GRC", "GBR", "TUR", "LBN", "TUN", "LBY", "JOR"),
                listOf("prov_cairo", "prov_alexandria", "prov_algiers")
            ),
            TheatreCheck(
                "campaign_cw_02_indochina", "campaign_cw_02_indochina_west", "indochina_1968",
                setOf("VNM", "USA", "RVN", "THA", "KHM", "LAO", "CHN", "MMR"),
                listOf("prov_hanoi", "prov_saigon", "prov_vientiane")
            ),
            TheatreCheck(
                "campaign_cw_03_central_front", "campaign_cw_03_central_front_pact", "europe_1985",
                setOf(
                    "DEU", "FRA", "GBR", "NLD", "BEL", "DNK", "RUS", "POL", "CZE", "HUN",
                    "DDR", "CHE", "AUT", "SWE", "ITA", "NOR", "ROU"
                ),
                listOf("prov_hamburg", "prov_munich", "prov_cologne", "prov_gdansk")
            ),
        )
        for (check in rest) {
            val scenario = TestAssets.scenario(check.id)
            assertEquals(check.mapId, scenario.mapId)
            assertEquals(check.nations, scenario.nations.map { it.code }.toSet())
            val flip = TestAssets.scenario(check.flipId)
            assertEquals(scenario.mapId, flip.mapId)
            assertEquals(check.flipNations, flip.nations.map { it.code }.toSet())
            val theatre = TestAssets.cachedMap(check.mapId)
            assertEquals(
                "${check.id}: 每個省都有主人",
                theatre.provinces.size, scenario.ownership.values.sumOf { it.size }
            )
            for (key in check.keys) {
                assertTrue("$key 要在 ${check.mapId} 上", theatre.provinces.any { it.nameKey == key })
            }
        }
    }

    private data class TheatreCheck(
        val id: String,
        val flipId: String,
        val mapId: String,
        val nations: Set<String>,
        val keys: List<String>,
        val flipNations: Set<String> = nations,
    )

    /**
     * 1980 年的征服：殘存各國聯手對抗一個佔了大半個世界、玩家不能選的勢力。
     * 不是北約對華約 —— 那樣地圖上大半是不參戰的中立國。
     */
    /**
     * 打閃電戰的國家是逐年指定的（tools/places.py 的 CONQUEST_AGGRESSORS），
     * 國家表的預設性格裡沒有侵略。這裡把每一年的名單釘住，改名單要連這裡一起改。
     */
    @Test
    fun `only the nations chosen for each year fight a blitzkrieg`() {
        val expected = mapOf(
            "conquest_1939" to setOf("DEU", "JPN"),
            "conquest_1943" to emptySet(),
            "conquest_1950" to emptySet(),
            "conquest_1980" to emptySet()
        )
        for ((id, codes) in expected) {
            val aggressive = TestAssets.scenario(id).nations
                .filter { it.aiProfile == AiProfile.AGGRESSIVE }
                .map { it.code }
                .toSet()
            assertEquals("$id 的侵略性格國家", codes, aggressive)
        }
    }

    @Test
    fun `1980 is the survivors against the legion, and the legion is not playable`() {
        val scenario = TestAssets.scenario("conquest_1980")
        val map = TestAssets.cachedMap(scenario.mapId)
        val codes = scenario.nations.map { it.code }.toSet()
        assertTrue("LGN" in codes)
        assertFalse("玩家不能選灰燼軍團", scenario.playable.contains("LGN"))
        assertEquals("其餘每一國都能選", codes - "LGN", scenario.playable.toSet())

        val legionLand = scenario.ownership["LGN"]!!.size
        assertEquals("每個省都有主人", map.provinces.size, scenario.ownership.values.sumOf { it.size })
        assertTrue("灰燼軍團佔了世界的大半：$legionLand / ${map.provinces.size}", legionLand * 3 > map.provinces.size * 2)
        for (code in scenario.playable) {
            val held = scenario.ownership[code]!!.size
            assertTrue("$code 只剩幾座城（$held）", held in 1..5)
            assertTrue("$code 開局要有部隊", scenario.startingUnits.any { it.nationCode == code })
            assertTrue(
                "$code 的開局部隊是兩個編制（運輸艦除外）",
                scenario.startingUnits.filter { it.nationCode == code && it.kindName != "TRANSPORT_SHIP" }
                    .all { it.size == 2 }
            )
        }

        val s = Session(map, scenario, Difficulty.OFFICER, "FRA", 1L)
        val legion = s.nationByCode("LGN")!!.id
        val france = s.nationByCode("FRA")!!.id
        assertFalse("地圖上沒有中立國", s.nations.any { s.isBystander(it.id) })
        for (nation in s.nations) {
            if (nation.id == legion || nation.id == france) continue
            assertTrue("${nation.code} 是盟友", s.diplomacy.isAllied(france, nation.id))
            assertTrue("${nation.code} 跟灰燼軍團在打仗", s.isHostile(nation.id, legion))
        }
        assertEquals("要打垮的只有灰燼軍團", listOf("LGN"), s.conquestEnemiesOf(france).map { it.code })
    }

    @Test
    fun `range syntax expands the way the files assume`() {
        assertTrue(ScenarioLoader.expandRanges("").isEmpty())
        assertEquals(listOf(3), ScenarioLoader.expandRanges("3").toList())
        assertEquals(listOf(1, 2, 3, 7, 9, 10), ScenarioLoader.expandRanges("1-3,7,9-10").toList())
        assertEquals(listOf(5), ScenarioLoader.expandRanges(" 5 , x ").toList())
    }
}
