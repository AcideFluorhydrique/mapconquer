// SPDX-FileCopyrightText: 2026 AcideFluorhydrique
// SPDX-License-Identifier: GPL-3.0-or-later

package io.github.acidefluorhydrique.mapconquer.game

import io.github.acidefluorhydrique.mapconquer.TestAssets
import io.github.acidefluorhydrique.mapconquer.ai.AiPlayer
import org.junit.Assume.assumeTrue
import org.junit.Test
import java.io.File
import java.util.concurrent.Callable
import java.util.concurrent.Executors

/**
 * 戰役的難度模擬：玩家那一邊也交給 AI（攻擊關用侵略性格），看每一關會打成什麼樣子。
 *
 * AI 不認得關卡目標，只會照自己的判斷打，所以「AI 沒過關」不代表玩家過不了；要看的是
 * 兩個極端：AI 隨便打都在幾回合內過關（太簡單），以及玩家那一邊幾乎被打光（太難）。
 *
 * 跟 ConquestSimulation 一樣平常會跳過：
 *
 *     ./gradlew testDebugUnitTest --tests '*CampaignSimulation*' -Dmapconquer.simulate=true \
 *         -Dmapconquer.simulate.scenarios=campaign_ww2_pearl -Dmapconquer.simulate.seeds=2
 *
 * 不指定劇本就跑全部的戰役。報告寫在 app/build/reports/simulation/campaign.md。
 */
class CampaignSimulation {

    private fun property(key: String): String? =
        System.getProperty("mapconquer.simulate.$key")?.takeIf { it.isNotBlank() }

    @Test
    fun `simulate every campaign mission with the AI playing all sides`() {
        assumeTrue("平衡模擬只在 -Dmapconquer.simulate=true 時跑", System.getProperty("mapconquer.simulate") == "true")
        val ids = property("scenarios")?.split(',')?.map { it.trim() }?.filter { it.startsWith("campaign") }
            ?: TestAssets.scenarioIds().filter { it.startsWith("campaign") }
        val seeds = (property("seeds") ?: "1").toInt()
        for (id in ids) TestAssets.cachedMap(TestAssets.scenario(id).mapId)

        val pool = Executors.newFixedThreadPool(Runtime.getRuntime().availableProcessors())
        val rows = ids.flatMap { id -> (1..seeds).map { seed -> pool.submit(Callable { playMission(id, seed) }) } }
            .map { it.get() }
        pool.shutdown()
        val report = (
            listOf(
                "| Mission | Seed | Result | Turn | Limit | Goals | Own side units | Enemy units | Story |",
                "|---|---|---|---|---|---|---|---|---|"
            ) + rows
            ).joinToString("\n")
        File("build/reports/simulation").apply { mkdirs() }.resolve("campaign.md").writeText(report + "\n")
        println(report)
    }

    private fun playMission(id: String, seed: Int): String {
        val scenario = TestAssets.scenario(id)
        val session = Session(
            TestAssets.cachedMap(scenario.mapId), scenario, Difficulty.OFFICER,
            scenario.playable.first(), seed * 7919L
        )
        if (scenario.objectives.any { it.type == ObjectiveType.CAPTURE_PROVINCES }) {
            session.playerNation.aiProfile = AiProfile.AGGRESSIVE
        }
        fun side(own: Boolean) = session.units.count {
            it.isAlive && if (own) session.diplomacy.isAllied(it.nationId, session.playerNationId)
            else session.isHostile(it.nationId, session.playerNationId)
        }
        val start = side(true) to side(false)
        while (session.status == SessionStatus.PLAYING) {
            val ai = AiPlayer(session, session.activeNationId)
            var steps = 0
            while (ai.step() && steps < 5000) steps++
            session.advanceToNextNation()
        }
        val goals = session.objectives.map { session.objectiveProgress(it) }
        return "| $id | $seed | ${session.status} | ${session.turn} | ${session.turnLimit} | " +
            "${goals.sumOf { it.first }}/${goals.sumOf { it.second }} | " +
            "${start.first}→${side(true)} | ${start.second}→${side(false)} | " +
            "${session.firedStory.joinToString(" ") { it.substringAfter('_') }} |"
    }
}
