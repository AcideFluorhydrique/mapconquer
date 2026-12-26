// SPDX-FileCopyrightText: 2026 AcideFluorhydrique
// SPDX-License-Identifier: GPL-3.0-or-later

package io.github.acidefluorhydrique.mapconquer.game

import io.github.acidefluorhydrique.mapconquer.TestAssets
import io.github.acidefluorhydrique.mapconquer.units.Domain
import io.github.acidefluorhydrique.mapconquer.units.UnitKind
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * 劇情事件：條件對了才發生、只發生一次，而且效果真的落在局面上。
 *
 * 直接拿正式的劇本跑。事件是資料，最容易壞的是資料：國家代碼打錯、增援的地點
 * 在海裡、省份編號指到別張圖 —— 這些在遊戲裡的表現都是「什麼都沒發生」。
 */
class StoryTest {

    private val campaigns = TestAssets.scenarioIds().filter { it.startsWith("campaign_") }

    private fun session(id: String, difficulty: Difficulty = Difficulty.MARSHAL): Session {
        val scenario = TestAssets.scenario(id)
        return Session(TestAssets.cachedMap(scenario.mapId), scenario, difficulty, scenario.playable.first(), 7L)
    }

    private fun Session.province(key: String): Int = map.provinces.first { it.nameKey == "prov_$key" }.id

    /** 不經過戰鬥直接換手，只看劇情的反應。 */
    private fun Session.take(code: String, vararg keys: String) {
        for (key in keys) provinceOwner[province(key)] = nationByCode(code)!!.id
        refreshOutcome()
    }

    private fun Session.id(code: String): Int = nationByCode(code)!!.id

    @Test
    fun `every mission has a story, and every event refers to things that exist`() {
        for (id in campaigns) {
            val scenario = TestAssets.scenario(id)
            val provinces = TestAssets.cachedMap(scenario.mapId).provinces.indices
            val codes = scenario.nations.map { it.code }.toSet()
            assertTrue("$id 沒有任何劇情", scenario.story.isNotEmpty())
            assertEquals("$id: 事件代號重複", scenario.story.size, scenario.story.map { it.id }.toSet().size)
            for (event in scenario.story) {
                val where = "$id/${event.id}"
                assertTrue("$where: ${event.speaker}", event.speaker in codes)
                assertTrue("$where: 沒有條件", event.conditions.isNotEmpty())
                for (condition in event.conditions) when (condition) {
                    is StoryCondition.Held -> {
                        assertTrue("$where: ${condition.code}", condition.code in codes)
                        assertTrue(where, condition.provinces.isNotEmpty() && condition.provinces.all { it in provinces })
                    }
                    is StoryCondition.Owned -> {
                        assertTrue("$where: ${condition.code}", condition.code in codes)
                        assertTrue(where, condition.provinces.isNotEmpty() && condition.provinces.all { it in provinces })
                    }
                    is StoryCondition.OwnsGoal -> assertTrue("$where: ${condition.code}", condition.code in codes)
                    is StoryCondition.Fewer -> assertTrue("$where: ${condition.code}", condition.code in codes)
                    is StoryCondition.Chosen -> assertTrue(
                        "$where: ${condition.event} 不是選擇題",
                        scenario.story.any { it.id == condition.event && it.isChoice }
                    )
                    is StoryCondition.FromTurn ->
                        assertTrue("$where: 回合上限之後才發生", condition.turn <= scenario.turnLimit)
                    else -> Unit
                }
            }
        }
    }

    @Test
    fun `every event does what it says when it fires`() {
        for (id in campaigns) {
            for (event in TestAssets.scenario(id).story) {
                val s = session(id)
                // 仁川登陸之前美國要先參戰：增援的國家還在場外的話，先演帶它進場的那一則。
                val absent = event.effects.filterIsInstance<StoryEffect.Spawn>().map { it.code }
                    .filter { code -> s.nationByCode(code)!!.reserve && event.effects.none { it is StoryEffect.Join && it.code == code } }
                for (code in absent.toSet()) {
                    Story.fire(s, s.scenario.story.first { e -> e.effects.any { it is StoryEffect.Join && it.code == code } })
                }
                val before = s.units.count { it.isAlive }
                Story.fire(s, event)
                if (event.isChoice) {
                    assertEquals("$id/${event.id}: 還沒選就有動作", before, s.units.count { it.isAlive })
                    continue
                }
                val where = "$id/${event.id}"
                val expected = event.effects.filterIsInstance<StoryEffect.Spawn>().sumOf { it.count }
                assertEquals("$where: 增援沒有全部到", expected, s.units.count { it.isAlive } - before)
                for (join in event.effects.filterIsInstance<StoryEffect.Join>()) {
                    val nation = s.nationByCode(join.code)!!
                    assertEquals("$where: ${join.code} 沒有加入", join.bloc, nation.bloc)
                    assertFalse("$where: ${join.code} 還在場外", nation.eliminated)
                }
                assertTrue("$where: 部隊被劇情打死了", s.units.all { !it.isAlive || it.hp > 0 })
            }
        }
    }

    @Test
    fun `no mission is over before it has begun`() {
        for (id in campaigns) {
            for (difficulty in Difficulty.values()) {
                val s = session(id, difficulty)
                s.refreshOutcome()
                assertEquals("$id/$difficulty", SessionStatus.PLAYING, s.status)
            }
        }
    }

    @Test
    fun `the soviet union only stabs poland in the back on the hard difficulties`() {
        for (id in listOf("campaign_ww2_01_poland", "campaign_ww2_01_poland_axis")) {
            val easy = session(id, Difficulty.OFFICER)
            easy.turn = 10
            easy.refreshOutcome()
            assertTrue("$id: 蘇聯在圖上有領土", easy.unitsOf(easy.id("RUS")).isNotEmpty())
            assertFalse("$id: 低難度蘇聯只在國境上看", easy.isHostile(easy.id("RUS"), easy.id("POL")))

            val hard = session(id, Difficulty.COMMANDER)
            hard.turn = 6
            hard.refreshOutcome()
            assertFalse("$id: 第 6 回合還早", hard.isHostile(hard.id("RUS"), hard.id("POL")))
            hard.turn = 7
            hard.refreshOutcome()
            assertTrue("$id: 蘇聯與波蘭開戰", hard.isHostile(hard.id("RUS"), hard.id("POL")))
            assertTrue("$id: 蘇聯與德國是盟友", hard.diplomacy.isAllied(hard.id("RUS"), hard.id("DEU")))
            assertTrue("$id: 蘇軍要在圖上", hard.unitsOf(hard.id("RUS")).isNotEmpty())
            assertTrue("$id: 有東西給玩家看", hard.pendingStory.any { it.id == "poland_soviet" })

            val count = hard.units.size
            hard.refreshOutcome()
            assertEquals("$id: 只發生一次", count, hard.units.size)
        }
    }

    /** 突襲就要第一回合打得到。原本艦隊得先開三四個回合的船。 */
    @Test
    fun `the pearl harbor carriers can strike on the first turn, for free`() {
        val s = session("campaign_ww2_pearl", Difficulty.OFFICER)
        val jpn = s.id("JPN")
        s.playerNation.funds = 0
        val carriers = s.unitsOf(jpn).filter { it.kind.isAirbase }
        assertEquals("六艘航艦", 6, carriers.size)
        for (carrier in carriers) {
            val targets = ArrayList<Int>()
            AirOps.collectTargets(s, jpn, AirMission.BOMBER, targets, AirOps.baseAt(s, jpn, carrier.tile))
            assertTrue("每艘都要搆得到目標", targets.isNotEmpty())
        }
    }

    @Test
    fun `french morale collapses when sedan falls, and recovers later`() {
        val s = session("campaign_ww2_02_france", Difficulty.RECRUIT)
        val soldier = s.unitsOf(s.id("FRA")).first { s.moraleOf(it) > 0 }
        val before = s.moraleOf(soldier)
        s.take("DEU", "sedan")
        assertTrue("士氣要掉", s.moraleOf(soldier) < before)
        s.turn += 4
        assertEquals("四回合之後恢復", before, s.moraleOf(soldier))
    }

    @Test
    fun `sinking the arizona breaks american morale`() {
        val s = session("campaign_ww2_pearl", Difficulty.RECRUIT)
        s.refreshOutcome()
        val battleships = s.unitsOf(s.id("USA")).filter { it.kind == UnitKind.BATTLESHIP }
        assertTrue("開局挨了第一波攻擊", battleships.all { it.hp < it.maxHp })
        assertFalse(s.firedStory.contains("pearl_arizona"))
        battleships.take(2).forEach { s.destroyUnit(it) }
        s.refreshOutcome()
        assertTrue(s.firedStory.contains("pearl_arizona"))
    }

    @Test
    fun `italy changes sides once sicily is lost`() {
        val s = session("campaign_ww2_italy", Difficulty.RECRUIT)
        assertTrue(s.isHostile(s.id("USA"), s.id("ITA")))
        s.take("USA", "palermo", "syracuse")
        assertTrue("義大利現在是盟友", s.diplomacy.isAllied(s.id("USA"), s.id("ITA")))
        assertTrue("義大利與德國開戰", s.isHostile(s.id("ITA"), s.id("DEU")))
        assertEquals("羅馬在德軍手上，仗還沒打完", SessionStatus.PLAYING, s.status)
    }

    /** 目標全部達成的那一刻盟友翻臉：仗繼續打，多一個目標、多幾個回合。 */
    @Test
    fun `germany turns on japan after the last american city falls`() {
        val goals = arrayOf("new_york", "washington", "ottawa")
        val easy = session("campaign_ww2_high_castle", Difficulty.OFFICER)
        easy.take("JPN", *goals)
        assertEquals("低難度到這裡就贏了", SessionStatus.VICTORY, easy.status)

        val hard = session("campaign_ww2_high_castle", Difficulty.COMMANDER)
        val limit = hard.turnLimit
        hard.take("JPN", *goals)
        assertEquals("高難度還沒完", SessionStatus.PLAYING, hard.status)
        assertTrue(hard.isHostile(hard.id("JPN"), hard.id("DEU")))
        assertTrue("義大利跟著德國", hard.isHostile(hard.id("JPN"), hard.id("ITA")))
        assertTrue(hard.turnLimit > limit)
        assertEquals(2, hard.objectives.size)
        hard.take("JPN", "halifax", "charleston")
        assertEquals(SessionStatus.VICTORY, hard.status)
        assertTrue("最後一幕也要播", hard.firedStory.contains("hc_won"))
    }

    @Test
    fun `the soviets break the alliance in antarctica on every difficulty`() {
        for (difficulty in Difficulty.values()) {
            val s = session("campaign_ash_antarctica", difficulty)
            assertTrue(s.diplomacy.isAllied(s.id("USA"), s.id("RUS")))
            s.take("USA", "pole", "vostok")
            assertEquals(SessionStatus.PLAYING, s.status)
            assertTrue(s.isHostile(s.id("USA"), s.id("RUS")))
            assertTrue("英國還站在這邊", s.diplomacy.isAllied(s.id("USA"), s.id("GBR")))
            assertTrue("也跟英國打起來", s.isHostile(s.id("GBR"), s.id("RUS")))
        }
    }

    private fun beforeTheBomb(): Session {
        val s = session("campaign_ww2_downfall", Difficulty.OFFICER)
        s.turn = 6
        s.refreshOutcome()
        while (s.pendingStory.first().id != "dow_bomb") s.closeStory()
        return s
    }

    @Test
    fun `the bomb only falls if the player says so`() {
        val no = beforeTheBomb()
        val units = no.units.size
        val hiroshima = no.province("hiroshima")
        val defence = no.cityHp[hiroshima]
        no.closeStory(yes = false)
        no.turn = 12
        no.refreshOutcome()
        assertEquals("沒選就沒有事發生", defence, no.cityHp[hiroshima])
        assertTrue(no.units.size >= units)
        assertFalse("沒有第一枚就不會問第二枚", "dow_second" in no.firedStory)
        assertFalse("dow_hiroshima" in no.firedStory)

        val yes = beforeTheBomb()
        val centre = yes.map.provinces[hiroshima].capitalTile
        val near = IntArray(6)
        val n = yes.map.neighbours(centre, near)
        val victim = (0 until n).map { near[it] }.first { yes.map.isLand(it) }
        val own = yes.unitAt(victim, Domain.LAND)
            ?: yes.spawnUnit(UnitKind.INFANTRY, yes.playerNationId, victim, 1)!!
        yes.closeStory(yes = true)
        assertEquals(0, yes.cityHp[hiroshima])
        assertFalse("爆心旁邊的部隊不分敵我", own.isAlive)
        assertEquals("緊接著就是後果", "dow_hiroshima", yes.pendingStory.first().id)
        yes.turn = 8
        yes.refreshOutcome()
        assertTrue("dow_second" in yes.firedStory)
    }

    @Test
    fun `an open question and its answer survive a save and a load`() {
        fun reload(s: Session) = (SaveGame.decode(
            SaveGame.encode(s).lines(), { TestAssets.scenario(it) }, { TestAssets.cachedMap(it) }
        ) as SaveGame.Restore.Ok).session

        val open = beforeTheBomb()
        // 模擬器上的測試（tools/devicesmoke.sh）拿這一份存檔去按真的按鈕。
        File("build/device").apply { mkdirs() }.resolve("choice.save").writeText(SaveGame.encode(open))
        val asked = reload(open)
        assertEquals("dow_bomb", asked.pendingStory.first().id)
        asked.closeStory(yes = true)
        assertEquals(0, asked.cityHp[asked.province("hiroshima")])

        val answered = reload(asked)
        assertEquals(asked.chosenStory, answered.chosenStory)
        answered.turn = 8
        answered.refreshOutcome()
        assertTrue("第二枚要接得下去", "dow_second" in answered.firedStory)
    }

    /** 船團就停在日本外海，部隊已經在船上，第一回合就能下船或繼續前進。 */
    @Test
    fun `the invasion fleet waits off japan with troops aboard`() {
        val s = session("campaign_ww2_downfall", Difficulty.OFFICER)
        val usa = s.id("USA")
        val ships = s.unitsOf(usa).filter { it.kind == UnitKind.TRANSPORT_SHIP }
        assertTrue("每艘船都有人", ships.isNotEmpty() && ships.all { it.cargo.isNotEmpty() })
        for (ship in ships) for (id in ship.cargo) {
            val passenger = s.unitById(id)!!
            assertTrue("還在船上", passenger.isLoaded)
            assertEquals(ship.id, passenger.transportId)
            assertEquals(ship.tile, passenger.tile)
        }
        // 關東以東有航艦，日本的軍艦貼著海岸。
        assertTrue(s.unitsOf(usa).any { it.kind == UnitKind.CARRIER && s.map.colOf(it.tile) > s.map.colOf(s.map.provinces[s.province("tokyo")].capitalTile) })
        val around = IntArray(6)
        for (ship in s.unitsOf(s.id("JPN")).filter { it.kind == UnitKind.DESTROYER }) {
            val n = s.map.neighbours(ship.tile, around)
            assertTrue((0 until n).any { s.map.isLand(around[it]) })
        }
    }

    @Test
    fun `the soviets land in hokkaido as allies`() {
        val s = session("campaign_ww2_downfall", Difficulty.RECRUIT)
        assertFalse(s.isHostile(s.id("RUS"), s.id("JPN")))
        s.turn = 9
        s.refreshOutcome()
        assertTrue(s.isHostile(s.id("RUS"), s.id("JPN")))
        assertTrue(s.diplomacy.isAllied(s.id("RUS"), s.id("USA")))
    }

    /** 二戰接上冷戰：目標城市是蘇聯佔走的，它就不交出來。 */
    @Test
    fun `the soviets keep the objective they captured`() {
        for (difficulty in listOf(Difficulty.RECRUIT, Difficulty.MARSHAL)) {
            val s = session("campaign_ww2_downfall", difficulty)
            s.turn = 9
            s.refreshOutcome()
            val limit = s.turnLimit
            s.take("RUS", "sapporo")
            assertTrue("還有目標沒拿下，盟約還在", s.diplomacy.isAllied(s.id("USA"), s.id("RUS")))
            s.take("USA", "kagoshima", "tokyo", "nagano")
            assertEquals("$difficulty: 仗還沒完", SessionStatus.PLAYING, s.status)
            assertTrue(s.isHostile(s.id("USA"), s.id("RUS")))
            assertTrue("英國也跟著", s.isHostile(s.id("GBR"), s.id("RUS")))
            assertTrue(s.turnLimit >= limit + 16)
            assertFalse("還沒贏，受降要等", "dow_won" in s.firedStory)
            s.take("USA", "sapporo")
            assertEquals(SessionStatus.VICTORY, s.status)
        }
    }

    @Test
    fun `the soviets stay friendly if they took no objective`() {
        val s = session("campaign_ww2_downfall", Difficulty.RECRUIT)
        s.turn = 9
        s.refreshOutcome()
        s.take("RUS", "wakkanai")
        s.take("USA", "kagoshima", "tokyo", "sapporo")
        assertEquals(SessionStatus.VICTORY, s.status)
        assertFalse("dow_curtain" in s.firedStory)
        assertTrue("北海道還是被劃了一條線", "dow_divided" in s.firedStory)
    }

    /** 盟友攻下的目標也算數，盟友的城又不能打 —— 不算的話那一關就再也贏不了。 */
    @Test
    fun `an objective taken by an ally counts`() {
        val s = session("campaign_ww2_berlin")
        s.take("USA", "berlin")
        assertEquals(SessionStatus.VICTORY, s.status)
    }

    @Test
    fun `a story in progress survives a save and a load`() {
        val s = session("campaign_ww2_high_castle", Difficulty.COMMANDER)
        s.take("JPN", "new_york", "washington", "ottawa")
        val restored = SaveGame.decode(
            SaveGame.encode(s).lines(), { TestAssets.scenario(it) }, { TestAssets.cachedMap(it) }
        )
        val loaded = (restored as SaveGame.Restore.Ok).session
        assertEquals(s.firedStory, loaded.firedStory)
        assertEquals(s.pendingStory.map { it.id }, loaded.pendingStory.map { it.id })
        assertEquals(s.turnLimit, loaded.turnLimit)
        assertTrue(loaded.isHostile(loaded.id("JPN"), loaded.id("DEU")))
        assertEquals("REICH", loaded.nationByCode("DEU")!!.bloc)
        for (unit in s.units.filter { it.isAlive }) assertNotNull(loaded.unitById(unit.id))
        val units = loaded.units.size
        loaded.refreshOutcome()
        assertEquals("讀檔後不會再來一次", units, loaded.units.size)
    }
}
