// SPDX-FileCopyrightText: 2026 AcideFluorhydrique
// SPDX-License-Identifier: GPL-3.0-or-later

package io.github.acidefluorhydrique.mapconquer.game

import android.content.Context
import io.github.acidefluorhydrique.mapconquer.units.ArmyUnit
import io.github.acidefluorhydrique.mapconquer.units.UnitKind
import io.github.acidefluorhydrique.mapconquer.world.MapLoader
import io.github.acidefluorhydrique.mapconquer.world.WorldMap
import java.io.File
import java.io.FileOutputStream
import java.nio.file.Files
import java.nio.file.StandardCopyOption

/**
 * 存檔。
 *
 * 自己寫一套行導向的文字格式，理由跟地圖檔一樣：不想為了存檔背一整包 JSON 相依，
 * 而且純文字的存檔在出問題時可以直接打開來看是哪一行壞了。
 *
 * 存檔不放 SharedPreferences：那是整檔重寫的，每回合塞進去一份幾十 KB 的戰局
 * 會在低階機上卡住主執行緒。這裡寫到 app 私有目錄的一個檔案。
 *
 * 復原的作法是「先照劇本開一局，再把存檔蓋上去」而不是從零反序列化 ——
 * 這樣地圖、省界、國家表這些唯讀資料只有一條建構路徑，
 * 存檔格式也就不必描述它們。
 */
object SaveGame {

    /** 0.1.1 以前戰役與征服共用的那一份。升級後由 [adoptLegacy] 搬到對應的模式。 */
    private const val LEGACY_FILE_NAME = "session.save"

    /**
     * 存檔格式版本。規則改變了索引的意義時要加一，舊版存檔會被當成過時拒絕：
     * 2 = 國家順序改成玩家第一（國家 id 全部位移）；
     * 3 = 部隊與城防的 HP 改成絕對值（舊存檔裡是 0..100 的百分比）。
     */
    private const val VERSION = 3

    /** 讀檔的結果。存檔舊了跟存檔壞了是兩回事，玩家該看到不同的說明。 */
    sealed class Restore {
        class Ok(val session: Session) : Restore()

        /** 存檔建立在另一個版本的地圖上（見 [io.github.acidefluorhydrique.mapconquer.world.WorldMap.fingerprint]）。 */
        object Outdated : Restore()

        object Broken : Restore()
    }

    /** 戰役與征服各存一份：征服打到一半去玩一場戰役，回來還接得下去。 */
    internal fun fileName(mode: GameMode): String = when (mode) {
        GameMode.CAMPAIGN -> "campaign.save"
        GameMode.CONQUEST -> "conquest.save"
    }

    private fun file(context: Context, mode: GameMode): File = File(context.filesDir, fileName(mode))

    fun exists(context: Context, mode: GameMode): Boolean =
        file(context, mode).let { it.exists() && it.length() > 0 }

    fun delete(context: Context, mode: GameMode) {
        runCatching { file(context, mode).delete() }
    }

    /** 把舊版那份共用的存檔搬到它所屬的模式。那個模式已經有新存檔的話，新的優先。 */
    fun adoptLegacy(context: Context) {
        runCatching { adoptLegacy(context.filesDir) }
    }

    internal fun adoptLegacy(folder: File) {
        val legacy = File(folder, LEGACY_FILE_NAME)
        if (!legacy.isFile) return
        val conquest = readSummary(legacy)?.scenarioId?.startsWith("conquest_") == true
        val target = File(folder, fileName(if (conquest) GameMode.CONQUEST else GameMode.CAMPAIGN))
        if (target.exists()) legacy.delete() else legacy.renameTo(target)
    }

    // ------------------------------------------------------------------
    // 寫入
    // ------------------------------------------------------------------

    fun save(context: Context, session: Session): Boolean = runCatching {
        writeAtomically(file(context, session.scenario.mode), encode(session))
        true
    }.getOrDefault(false)

    /**
     * 先寫到旁邊的暫存檔，寫完整了才換上去。
     *
     * 直接覆寫的話，寫到一半被系統殺掉（切到背景時正是最容易被殺的時候）會留下半份存檔：
     * 後半段的部隊沒了，讀檔卻照樣成功。換檔是原子的，所以任何時候讀到的不是新的就是舊的。
     */
    internal fun writeAtomically(target: File, text: String) {
        val partial = File(target.path + ".tmp")
        FileOutputStream(partial).use {
            it.write(text.toByteArray())
            it.fd.sync()
        }
        Files.move(
            partial.toPath(), target.toPath(),
            StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING
        )
    }

    /** 把一局寫成存檔的文字。不碰 Android，JVM 測試才能驗存檔前後完全一致。 */
    internal fun encode(session: Session): String {
        val sb = StringBuilder(8 * 1024)
        sb.append("v ").append(VERSION).append('\n')
        sb.append("scenario ").append(session.scenario.id).append('\n')
        sb.append("map ").append(session.map.fingerprint).append('\n')
        sb.append("difficulty ").append(session.difficulty.name).append('\n')
        sb.append("player ").append(session.nations[session.playerNationId].code).append('\n')
        sb.append("turn ").append(session.turn).append('\n')
        sb.append("active ").append(session.activeNationId).append('\n')
        sb.append("status ").append(session.status.name).append('\n')
        sb.append("rng ").append(session.rng.state).append('\n')
        sb.append("diplomacy ").append(session.diplomacy.encode()).append('\n')

        sb.append("owners ")
        for (i in session.provinceOwner.indices) {
            if (i > 0) sb.append(',')
            sb.append(session.provinceOwner[i])
        }
        sb.append('\n')

        // 城防是局面狀態，跟省份歸屬一樣要存 —— 不然讀檔之後每座城都回滿血，
        // 存檔前打了三回合的攻城就白打了。
        sb.append("cityhp ")
        for (i in session.cityHp.indices) {
            if (i > 0) sb.append(',')
            sb.append(session.cityHp[i])
        }
        sb.append('\n')

        // 這回合飛過的起飛點。不存的話，存檔再讀檔就能把每座機場重飛一次。
        if (session.sortieBases.isNotEmpty()) {
            sb.append("sorties ").append(session.sortieBases.joinToString(",")).append('\n')
        }

        // 發生過的劇情不能再發生一次；玩家還沒看到的那幾則，讀檔後要接著演。
        if (session.firedStory.isNotEmpty()) {
            sb.append("story ").append(session.firedStory.joinToString(",")).append('\n')
        }
        if (session.chosenStory.isNotEmpty()) {
            sb.append("chosen ").append(session.chosenStory.joinToString(",")).append('\n')
        }
        if (session.pendingStory.isNotEmpty()) {
            sb.append("unread ").append(session.pendingStory.joinToString(",") { it.id }).append('\n')
        }

        for (nation in session.nations) {
            sb.append("nation ")
                .append(nation.code).append(' ')
                .append(nation.funds).append(' ')
                .append(nation.tech.joinToString(",")).append(' ')
                .append(if (nation.eliminated) 1 else 0).append(' ')
                .append(nation.unitsKilled).append(' ')
                .append(nation.unitsLost).append(' ')
                .append(nation.provincesTaken).append(' ')
                // 收入快照只在回合開始時算。不存的話，讀檔後 HUD 顯示的是開局第一回合的收入。
                .append(nation.lastIncome).append(' ')
                .append(nation.lastUpkeep).append(' ')
                // 劇情會讓國家換邊、改打法、士氣大亂。
                .append(nation.bloc.ifEmpty { "-" }).append(' ')
                .append(nation.warTurn).append(' ')
                .append(nation.aiProfile.name).append(' ')
                .append(nation.moraleShift).append(' ')
                .append(nation.moraleUntil).append('\n')
        }

        for (unit in session.units) {
            if (!unit.isAlive) continue
            sb.append("unit ")
                .append(unit.id).append(' ')
                .append(unit.kind.name).append(' ')
                .append(unit.nationId).append(' ')
                .append(unit.tile).append(' ')
                .append(unit.hp).append(' ')
                .append(unit.level).append(' ')
                .append(unit.exp).append(' ')
                .append(unit.supply).append(' ')
                .append(unit.movesLeft).append(' ')
                .append(if (unit.hasAttacked) 1 else 0).append(' ')
                .append(unit.entrenchment).append(' ')
                .append(unit.rumour).append(' ')
                .append(unit.transportId).append(' ')
                .append(unit.commanderId.ifEmpty { "-" }).append(' ')
                .append(unit.size).append('\n')
        }

        // 上船的先後決定下船時輪到誰，光靠 transportId 還原不出來。
        for (ship in session.units) {
            if (ship.cargo.size < 2) continue
            sb.append("cargo ").append(ship.id).append(' ')
                .append(ship.cargo.joinToString(",")).append('\n')
        }

        return sb.toString()
    }

    // ------------------------------------------------------------------
    // 讀取
    // ------------------------------------------------------------------

    /** 只讀標頭，供主選單顯示「繼續遊戲」的摘要。 */
    class Summary(
        val scenarioId: String,
        val playerCode: String,
        val difficulty: Difficulty,
        val turn: Int
    )

    fun peek(context: Context, mode: GameMode): Summary? = readSummary(file(context, mode))

    private fun readSummary(source: File): Summary? = runCatching {
        var scenarioId = ""
        var playerCode = ""
        var difficulty = Difficulty.OFFICER
        var turn = 1
        source.bufferedReader().use { reader ->
            for (line in reader.lineSequence()) {
                val sep = line.indexOf(' ')
                if (sep <= 0) continue
                when (line.substring(0, sep)) {
                    "scenario" -> scenarioId = line.substring(sep + 1).trim()
                    "player" -> playerCode = line.substring(sep + 1).trim()
                    "difficulty" -> difficulty = Difficulty.byName(line.substring(sep + 1).trim())
                    "turn" -> turn = line.substring(sep + 1).trim().toIntOrNull() ?: 1
                    "unit" -> return@use
                }
            }
        }
        if (scenarioId.isEmpty()) null else Summary(scenarioId, playerCode, difficulty, turn)
    }.getOrNull()

    fun load(context: Context, mode: GameMode): Restore = runCatching {
        decode(
            file(context, mode).readLines(),
            scenarioOf = { ScenarioLoader.load(context, it) },
            mapOf = { MapLoader.load(context, it) }
        )
    }.getOrNull() ?: Restore.Broken

    /** 由存檔的每一行還原一局。劇本與地圖從哪裡讀由呼叫端決定（app 讀 assets，測試讀檔案）。 */
    internal fun decode(
        lines: List<String>,
        scenarioOf: (String) -> Scenario,
        mapOf: (String) -> WorldMap
    ): Restore {
        if (lines.isEmpty()) return Restore.Broken

        var version = 0
        var scenarioId = ""
        var mapPrint = ""
        var playerCode = ""
        var difficulty = Difficulty.OFFICER
        var turn = 1
        var active = 0
        var status = SessionStatus.PLAYING
        var rngState = 1L
        var diplomacy = ""
        var owners = ""
        var cityHp = ""
        var sorties = ""
        var story = ""
        var chosen = ""
        var unread = ""
        val nationLines = ArrayList<String>()
        val unitLines = ArrayList<String>()
        val cargoLines = ArrayList<String>()

        for (line in lines) {
            val sep = line.indexOf(' ')
            if (sep <= 0) continue
            val key = line.substring(0, sep)
            val value = line.substring(sep + 1).trim()
            when (key) {
                "v" -> version = value.toIntOrNull() ?: 0
                "scenario" -> scenarioId = value
                "map" -> mapPrint = value
                "player" -> playerCode = value
                "difficulty" -> difficulty = Difficulty.byName(value)
                "turn" -> turn = value.toIntOrNull() ?: 1
                "active" -> active = value.toIntOrNull() ?: 0
                "status" -> status = runCatching { SessionStatus.valueOf(value) }
                    .getOrDefault(SessionStatus.PLAYING)
                "rng" -> rngState = value.toLongOrNull() ?: 1L
                "diplomacy" -> diplomacy = value
                "owners" -> owners = value
                "cityhp" -> cityHp = value
                "sorties" -> sorties = value
                "story" -> story = value
                "chosen" -> chosen = value
                "unread" -> unread = value
                "nation" -> nationLines.add(value)
                "unit" -> unitLines.add(value)
                "cargo" -> cargoLines.add(value)
            }
        }
        if (scenarioId.isEmpty()) return Restore.Broken
        if (version != VERSION) return Restore.Outdated

        val scenario = scenarioOf(scenarioId)
        val map = mapOf(scenario.mapId)
        // 沒有指紋的存檔來自加上指紋之前的版本，而那一版之後地圖已經重新產生過，
        // 所以一律視為舊的。
        if (mapPrint != map.fingerprint) return Restore.Outdated
        val session = Session(map, scenario, difficulty, playerCode, rngState)

        // 省份與部隊記的是國家的索引。劇本改了參戰國名單的話，同一個索引就變成另一個國家，
        // 地圖指紋看不出這件事，所以名單也要對得上。
        if (nationLines.map { it.substringBefore(' ') } != session.nations.map { it.code }) {
            return Restore.Outdated
        }

        session.turn = turn
        session.activeNationId = active.coerceIn(0, session.nations.size - 1)
        session.status = status
        if (diplomacy.isNotEmpty()) session.diplomacy.decode(diplomacy)

        if (owners.isNotEmpty()) {
            val parts = owners.split(',')
            for (i in parts.indices) {
                if (i >= session.provinceOwner.size) break
                session.provinceOwner[i] = parts[i].trim().toIntOrNull() ?: -1
            }
        }

        // 舊存檔沒有這一行，那就維持劇本的初始城防。
        if (cityHp.isNotEmpty()) {
            val parts = cityHp.split(',')
            for (i in parts.indices) {
                if (i >= session.cityHp.size) break
                val max = session.map.provinces[i].maxCityHp
                session.cityHp[i] = (parts[i].trim().toIntOrNull() ?: max).coerceIn(0, max)
            }
        }

        for (line in nationLines) {
            val p = line.split(' ')
            if (p.size < 7) continue
            val nation = session.nationByCode(p[0]) ?: continue
            nation.funds = p[1].toIntOrNull() ?: nation.funds
            p[2].split(',').forEachIndexed { i, v ->
                if (i < nation.tech.size) nation.tech[i] = v.toIntOrNull() ?: 0
            }
            nation.eliminated = p[3] == "1"
            nation.unitsKilled = p[4].toIntOrNull() ?: 0
            nation.unitsLost = p[5].toIntOrNull() ?: 0
            nation.provincesTaken = p[6].toIntOrNull() ?: 0
            // 0.1.1 以前的存檔沒有這兩欄。
            if (p.size >= 9) {
                nation.lastIncome = p[7].toIntOrNull() ?: 0
                nation.lastUpkeep = p[8].toIntOrNull() ?: 0
            }
            if (p.size >= 14) {
                nation.bloc = if (p[9] == "-") "" else p[9]
                nation.warTurn = p[10].toIntOrNull() ?: nation.warTurn
                nation.aiProfile = runCatching { AiProfile.valueOf(p[11]) }.getOrDefault(nation.aiProfile)
                nation.moraleShift = p[12].toIntOrNull() ?: 0
                nation.moraleUntil = p[13].toIntOrNull() ?: 0
            }
            // 進場過又被打掉的預備國家不會再來第二次。
            if (!nation.eliminated || nation.unitsLost > 0) nation.reserve = false
        }

        story.split(',').filterTo(session.firedStory) { it.isNotBlank() }
        chosen.split(',').filterTo(session.chosenStory) { it.isNotBlank() }
        for (id in unread.split(',')) {
            scenario.story.firstOrNull { it.id == id }?.let { session.pendingStory.addLast(it) }
        }

        session.clearAllUnits()
        for (line in unitLines) {
            val p = line.split(' ')
            if (p.size < 14) continue
            val kind = UnitKind.byName(p[1]) ?: continue
            val id = p[0].toIntOrNull() ?: continue
            val nationId = p[2].toIntOrNull() ?: continue
            val tile = p[3].toIntOrNull() ?: continue
            if (tile !in 0 until map.tileCount) continue
            val unit = ArmyUnit(id, kind, nationId, tile)
            // 等級與編制會按比例縮放 HP，所以先設它們，最後才寫入存下來的 HP。
            unit.level = p[5].toIntOrNull() ?: 1
            unit.size = if (p.size >= 15) (p[14].toIntOrNull() ?: 1) else 1
            unit.hp = (p[4].toIntOrNull() ?: unit.maxHp).coerceIn(1, unit.maxHp)
            unit.exp = p[6].toIntOrNull() ?: 0
            unit.supply = p[7].toIntOrNull() ?: ArmyUnit.MAX_SUPPLY
            unit.movesLeft = p[8].toIntOrNull() ?: 0
            unit.hasAttacked = p[9] == "1"
            unit.entrenchment = p[10].toIntOrNull() ?: 0
            unit.rumour = (p[11].toIntOrNull() ?: 0).coerceIn(0, ArmyUnit.MAX_RUMOUR)
            unit.transportId = p[12].toIntOrNull() ?: -1
            unit.commanderId = if (p[13] == "-") "" else p[13]
            session.restoreUnit(unit)
        }
        session.rebuildCargoLinks()
        for (line in cargoLines) {
            val ship = line.substringBefore(' ').toIntOrNull()?.let { session.unitById(it) } ?: continue
            val order = line.substringAfter(' ').split(',').mapNotNull { it.trim().toIntOrNull() }
            ship.cargo.sortBy { order.indexOf(it) }
        }
        // 讀檔時先跑過一次開局的 beginNationTurn，那會清掉起飛紀錄，所以放在最後才蓋回去。
        session.sortieBases.clear()
        sorties.split(',').mapNotNullTo(session.sortieBases) { it.trim().toIntOrNull() }
        session.refreshSupplyView()
        return Restore.Ok(session)
    }
}
