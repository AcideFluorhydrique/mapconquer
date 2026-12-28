// SPDX-FileCopyrightText: 2026 AcideFluorhydrique
// SPDX-License-Identifier: GPL-3.0-or-later

package io.github.acidefluorhydrique.mapconquer.game

import io.github.acidefluorhydrique.mapconquer.TestAssets
import io.github.acidefluorhydrique.mapconquer.ai.AiPlayer
import org.junit.Assert.assertEquals
import org.junit.Assert.assertSame
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import java.nio.file.Files

/**
 * 存檔：寫出去再讀回來，必須是同一局。
 *
 * 用正式的劇本，先讓 AI 打幾回合，局面裡才會有船上的乘客、殘血、斷補給、
 * 打了一半的城防這些手寫案例容易漏掉的狀態。
 */
class SaveGameTest {

    private fun newGame(scenarioId: String): Session {
        val scenario = TestAssets.scenario(scenarioId)
        return Session(
            TestAssets.cachedMap(scenario.mapId), scenario, Difficulty.OFFICER,
            scenario.playableNations().first().code, 20_261_223L
        )
    }

    private fun decode(text: String): SaveGame.Restore =
        SaveGame.decode(text.lines(), { TestAssets.scenario(it) }, { TestAssets.cachedMap(it) })

    private fun reload(session: Session): Session {
        val restored = decode(SaveGame.encode(session))
        assertTrue("${session.scenario.id} 的存檔讀不回來", restored is SaveGame.Restore.Ok)
        return (restored as SaveGame.Restore.Ok).session
    }

    private fun playNation(session: Session) {
        val ai = AiPlayer(session, session.activeNationId)
        while (ai.step()) Unit
        session.advanceToNextNation()
    }

    private fun playTurns(session: Session, turns: Int) {
        val until = session.turn + turns
        while (session.turn < until && session.status == SessionStatus.PLAYING) playNation(session)
    }

    private val campaigns = TestAssets.scenarioIds().filter { it.startsWith("campaign_") }

    @Test
    fun `every campaign mission survives a save and a load`() {
        for (id in campaigns) {
            val session = newGame(id)
            playTurns(session, 4)
            assertEquals(id, SaveGame.encode(session), SaveGame.encode(reload(session)))
        }
    }

    @Test
    fun `a conquest saved halfway through a round survives`() {
        val session = newGame("conquest_1943")
        playTurns(session, 2)
        repeat(5) { playNation(session) }
        assertEquals(SaveGame.encode(session), SaveGame.encode(reload(session)))
    }

    @Test
    fun `the hud shows the same income and upkeep after a load`() {
        for (id in campaigns) {
            val session = newGame(id)
            playTurns(session, 4)
            val loaded = reload(session)
            assertEquals(id, session.playerNation.lastIncome, loaded.playerNation.lastIncome)
            assertEquals(id, session.playerNation.lastUpkeep, loaded.playerNation.lastUpkeep)
        }
    }

    @Test
    fun `passengers keep their boarding order`() {
        for (id in campaigns + "conquest_1943") {
            val session = newGame(id)
            playTurns(session, 6)
            val loaded = reload(session)
            for (ship in session.units.filter { it.cargo.isNotEmpty() }) {
                assertEquals(id, ship.cargo, loaded.unitById(ship.id)!!.cargo)
            }
        }
    }

    /**
     * docs/development.md 的承諾：「讀檔之後同一場仗會打出同樣的結果」。
     *
     * 有侵略性格國家的劇本例外：它們跨回合的目標記憶刻意不進存檔
     * （見 AiPlayer 的 goalMemory），讀檔後的第一回合會重新選目標。
     */
    @Test
    fun `a loaded game plays out exactly like the one that was never closed`() {
        val ids = (campaigns + "conquest_1943").filter { id ->
            TestAssets.scenario(id).nations.none { it.aiProfile == AiProfile.AGGRESSIVE }
        }
        assertTrue("沒有劇本可以驗", ids.size > 1)
        for (id in ids) {
            val session = newGame(id)
            playTurns(session, 3)
            val loaded = reload(session)
            playTurns(session, 3)
            playTurns(loaded, 3)
            assertEquals(id, SaveGame.encode(session), SaveGame.encode(loaded))
        }
    }

    @Test
    fun `an outdated or damaged save is refused`() {
        val text = SaveGame.encode(newGame(campaigns.first()))
        assertSame(SaveGame.Restore.Outdated, decode(text.replaceFirst("v 3", "v 2")))
        assertSame(
            SaveGame.Restore.Outdated,
            decode(text.lines().joinToString("\n") { if (it.startsWith("map ")) "map other" else it })
        )
        assertSame(SaveGame.Restore.Broken, decode(""))
    }

    @Test
    fun `a save from a scenario whose nations have changed is refused`() {
        val text = SaveGame.encode(newGame(campaigns.first()))
        val nations = text.lines().filter { it.startsWith("nation ") }
        assertSame(SaveGame.Restore.Outdated, decode(text.replace(nations[1] + "\n", "")))
    }

    /** 0.1.1 的存檔沒有收入欄位與 cargo 行，更新之後仍然要讀得回來。 */
    @Test
    fun `a save written by 0_1_1 still loads`() {
        val session = newGame(campaigns.first())
        playTurns(session, 4)
        val old = SaveGame.encode(session).lines().filterNot { it.startsWith("cargo ") }
            .joinToString("\n") { if (it.startsWith("nation ")) it.split(' ').take(8).joinToString(" ") else it }
        val restored = decode(old)
        assertTrue(restored is SaveGame.Restore.Ok)
        assertEquals(session.units.size, (restored as SaveGame.Restore.Ok).session.units.size)
    }

    @Test
    fun `a failed write leaves the previous save untouched`() {
        val folder = Files.createTempDirectory("save").toFile()
        try {
            val target = File(folder, "session.save")
            SaveGame.writeAtomically(target, "old")
            SaveGame.writeAtomically(target, "new")
            assertEquals("new", target.readText())
            assertEquals("不該留下暫存檔", listOf("session.save"), folder.list()!!.toList())

            // 讓暫存檔寫不進去：同名的資料夾擋在那裡。
            File(folder, "session.save.tmp").mkdir()
            assertTrue(runCatching { SaveGame.writeAtomically(target, "half") }.isFailure)
            assertEquals("new", target.readText())
        } finally {
            folder.deleteRecursively()
        }
    }

    @Test
    fun `campaign and conquest keep separate saves`() {
        assertEquals(GameMode.values().size, GameMode.values().map { SaveGame.fileName(it) }.toSet().size)
    }

    /** 舊版只有一份 session.save，升級之後要搬到它所屬的模式，不能讓玩家丟掉進度。 */
    @Test
    fun `the old shared save moves to its own mode`() {
        for ((id, mode) in listOf(campaigns.first() to GameMode.CAMPAIGN, "conquest_1939" to GameMode.CONQUEST)) {
            val folder = Files.createTempDirectory("legacy").toFile()
            try {
                val text = SaveGame.encode(newGame(id))
                val legacy = File(folder, "session.save").apply { writeText(text) }
                SaveGame.adoptLegacy(folder)
                assertTrue(!legacy.exists())
                assertEquals(text, File(folder, SaveGame.fileName(mode)).readText())

                // 那個模式已經有新的存檔：新的留著。
                legacy.writeText("old")
                File(folder, SaveGame.fileName(GameMode.CAMPAIGN)).writeText("new")
                SaveGame.adoptLegacy(folder)
                assertEquals("new", File(folder, SaveGame.fileName(GameMode.CAMPAIGN)).readText())
            } finally {
                folder.deleteRecursively()
            }
        }
    }
}
