// SPDX-FileCopyrightText: 2026 AcideFluorhydrique
// SPDX-License-Identifier: GPL-3.0-or-later

package io.github.acidefluorhydrique.mapconquer

import io.github.acidefluorhydrique.mapconquer.game.AirMission
import io.github.acidefluorhydrique.mapconquer.game.Difficulty
import io.github.acidefluorhydrique.mapconquer.game.GameMode
import io.github.acidefluorhydrique.mapconquer.game.StoryEffect
import io.github.acidefluorhydrique.mapconquer.render.Palette
import io.github.acidefluorhydrique.mapconquer.units.Commander
import io.github.acidefluorhydrique.mapconquer.units.CommanderSkill
import io.github.acidefluorhydrique.mapconquer.units.TechBranch
import io.github.acidefluorhydrique.mapconquer.units.UnitKind
import io.github.acidefluorhydrique.mapconquer.world.Terrain
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.w3c.dom.Element
import java.io.File
import javax.xml.parsers.DocumentBuilderFactory

/**
 * 翻譯表。
 *
 * 地圖、劇本與兵種都用字串名稱（`prov_berlin`）查翻譯，編譯器與 lint 都看不到這種引用，
 * 漏了一條只會在畫面上冒出鍵本身。這裡把所有資料裡出現的鍵對過三種語言。
 */
class StringResourcesTest {

    private val locales = listOf("values", "values-b+zh+Hans", "values-b+zh+Hant")

    private val tables: Map<String, Map<String, String>> = locales.associateWith { folder ->
        val file = listOf("src/main/res", "app/src/main/res").map { File(it, "$folder/strings.xml") }
            .first { it.isFile }
        val nodes = DocumentBuilderFactory.newInstance().newDocumentBuilder().parse(file)
            .getElementsByTagName("string")
        (0 until nodes.length).map { nodes.item(it) as Element }
            .associate { it.getAttribute("name") to it.textContent }
    }

    private val placeholder = Regex("""%\d+\$[a-z]""")

    private fun assertTranslated(keys: Iterable<String>) {
        for ((locale, table) in tables) {
            val missing = keys.toSortedSet().filter { table[it].isNullOrBlank() }
            assertTrue("$locale 缺少翻譯：$missing", missing.isEmpty())
        }
    }

    @Test
    fun `all three languages have the same strings with the same placeholders`() {
        val english = tables.getValue("values")
        for ((locale, table) in tables) {
            assertEquals("$locale 的鍵跟英文不一致", english.keys, table.keys)
            for ((key, text) in table) {
                assertEquals(
                    "$locale 的 $key 參數不一致",
                    placeholder.findAll(english.getValue(key)).map { it.value }.toSortedSet(),
                    placeholder.findAll(text).map { it.value }.toSortedSet()
                )
            }
        }
    }

    @Test
    fun `every key the rules can show is translated`() {
        val keys = ArrayList<String>()
        for (kind in UnitKind.ALL) keys += listOf(kind.key, kind.descKey)
        for (mission in AirMission.ALL) keys += listOf(mission.key, mission.descKey)
        Terrain.values().mapTo(keys) { it.key }
        Difficulty.ALL.mapTo(keys) { it.key }
        Commander.ALL.mapTo(keys) { it.nameKey }
        CommanderSkill.values().mapTo(keys) { it.key }
        TechBranch.values().mapTo(keys) { "tech_" + it.name.lowercase() }
        assertTranslated(keys)
    }

    @Test
    fun `every key in the shipped maps and scenarios is translated`() {
        val keys = ArrayList<String>()
        for (id in TestAssets.mapIds()) TestAssets.cachedMap(id).provinces.mapTo(keys) { it.nameKey }
        for (id in TestAssets.scenarioIds()) {
            val scenario = TestAssets.scenario(id)
            keys += listOf(scenario.nameKey, scenario.descKey)
            scenario.nations.mapTo(keys) { it.nameKey }
            scenario.nations.mapTo(keys) { Palette.blocNameKey(it.bloc) }
            scenario.objectives.mapTo(keys) { it.key }
            for (event in scenario.story) {
                keys += listOf(event.titleKey, event.textKey)
                if (event.isChoice) keys += listOf(event.yesKey, event.noKey)
                if (event.person.isNotEmpty()) keys += "person_" + event.person
                event.effects.filterIsInstance<StoryEffect.Join>().mapTo(keys) { Palette.blocNameKey(it.bloc) }
            }
            if (scenario.mode == GameMode.CAMPAIGN) {
                keys += "chapter_" + scenario.chapter
                keys += Palette.blocNameKey(scenario.route)
            }
        }
        assertTranslated(keys)
    }
}
