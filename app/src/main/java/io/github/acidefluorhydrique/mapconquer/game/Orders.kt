// SPDX-FileCopyrightText: 2026 AcideFluorhydrique
// SPDX-License-Identifier: GPL-3.0-or-later

package io.github.acidefluorhydrique.mapconquer.game

import io.github.acidefluorhydrique.mapconquer.units.ArmyUnit
import io.github.acidefluorhydrique.mapconquer.units.Combat
import io.github.acidefluorhydrique.mapconquer.units.CombatContext
import io.github.acidefluorhydrique.mapconquer.units.CombatResult
import io.github.acidefluorhydrique.mapconquer.units.CommanderSkill
import io.github.acidefluorhydrique.mapconquer.units.Domain
import io.github.acidefluorhydrique.mapconquer.units.TargetClass
import io.github.acidefluorhydrique.mapconquer.units.TechBranch
import io.github.acidefluorhydrique.mapconquer.units.UnitKind
import io.github.acidefluorhydrique.mapconquer.world.MoveRules

/**
 * 一支部隊在目前戰局下的移動規則。
 *
 * 每次要算移動範圍時建一個新的（很輕，只有幾個欄位），
 * 而不是複用一個可變物件 —— AI 會在同一輪裡交錯評估多支部隊，
 * 共用可變狀態在那裡會變成很難查的錯誤。
 */
class UnitMoveRules(
    private val session: Session,
    private val unit: ArmyUnit,
    /** 忽略敵軍阻擋，用於 AI 的「理想路線」規劃。 */
    private val ignoreEnemies: Boolean = false
) : MoveRules {

    private val map = session.map
    private val mountaineer = unit.kind.isMountaineer

    /**
     * 一格最多花掉這支部隊一整回合的移動力。
     *
     * 沒有這個上限的話，移動力比地形成本低的部隊會被卡死：缺補給的步兵只剩三點，
     * 而山地要四點，它就永遠走不出山區。有了上限，它用一整回合可以挪一格。
     */
    private val stepCap = session.movementFor(unit).coerceAtLeast(1)

    /** stopsAt 躺在 Dijkstra 的內迴圈上，這裡配置陣列會被跑上萬次。 */
    private val zocBuf = IntArray(6)

    override fun enterCost(from: Int, to: Int): Int {
        val terrain = map.terrainAt(to)
        when (unit.kind.domain) {
            // 陸軍可以直接下海浮渡。它在水上防禦幾乎歸零、火力剩三成，
            // 所以這不是把陸軍變強，而是把「要不要冒險渡海」交還給玩家決定。
            // 步兵進得了山地與叢林，只是很慢；輪車與履帶進不去。
            Domain.LAND -> if (terrain.isLand && unit.kind.vehicle && !terrain.vehiclePassable) return -1
            Domain.SEA -> if (!terrain.isWater) return -1
        }

        if (!ignoreEnemies) {
            // 一格一支部隊，軍種不分：非友軍站著的格子一律穿不過去。
            // 原本只查同一層，於是步兵可以從敵機底下走過、戰鬥機可以從
            // 敵軍頭上飛過 —— 同一格裡同時有兩國的部隊，只是沒停下來而已。
            for (domain in Domain.values()) {
                val blocker = session.unitAt(to, domain) ?: continue
                if (!session.diplomacy.isAllied(blocker.nationId, unit.nationId)) return -1
            }
            // 還有城防的敵城也一樣擋路：要先把城防打光才進得去。
            if (session.isCityShutTo(to, unit.nationId)) return -1
        }

        return when {
            // 軍艦在水上是一格一點 —— 海洋就是它的地盤。
            unit.kind.domain == Domain.SEA -> 1
            // 只有浮渡的陸軍才付較高的代價：擠在駁船上就是比軍艦慢。
            terrain.isWater -> EMBARK_MOVE_COST
            else -> {
                var cost = terrain.moveCost
                // 山地步兵在破碎地形上照平地的速度走；河谷、凍原也最多兩點。
                if (mountaineer) cost = if (terrain.isRugged) 1 else cost.coerceAtMost(2)
                cost.coerceIn(1, stepCap)
            }
        }
    }

    /**
     * 走到這格之後必須停下嗎。
     *
     * 兩條規則疊在一起：
     *
     * **敵方控制區** —— 踏進敵人隔壁就得停。這是整個戰術層的支點：沒有它，
     * 高機動部隊可以直接穿過防線去點後方城市，「戰線」就不存在了。
     * 裝甲的突破能力做成「無視 ZOC」，讓它仍然是打開缺口的鑰匙，但不是萬能的。
     *
     * **入海與登陸各要一整個回合** —— 海岸線因此變成真正的門檻，
     * 登陸不再是行軍途中順手做的事，而是一次要規劃的作戰。
     */
    override fun stopsAt(from: Int, to: Int): Boolean {
        if (unit.kind.domain == Domain.LAND && from >= 0 && map.isWater(from) != map.isWater(to)) {
            return true
        }
        if (unit.kind.isBreakthrough) return false

        val n = map.neighbours(to, zocBuf)
        for (i in 0 until n) {
            val other = session.unitAt(zocBuf[i], Domain.LAND) ?: continue
            if (session.isHostile(other.nationId, unit.nationId)) return true
        }
        return false
    }

    /**
     * 能不能停在這格。
     *
     * 除了「格子要空著」之外還有一條：不能佔領的部隊不能停進別國的城市。
     * 戰鬥機停在敵方城裡，佔領（要陸軍站上去）與轟城（要城裡沒人）兩條路
     * 就同時被它堵死，那座城會卡在殘血永遠不易主。
     */
    override fun canEndOn(tile: Int): Boolean =
        session.isTileFreeFor(unit, tile) && Orders.mayStandIn(session, unit, tile)

    private companion object {
        /**
         * 陸軍浮渡的每格成本。
         *
         * 只作用在陸軍身上。第一版把它套給所有水上移動，結果一併把每艘軍艦的
         * 航程砍半（驅逐艦從八格掉到四格），而且沒有任何地方講得出這個改動 ——
         * 是運輸艦的測試把它抓出來的。
         */
        const val EMBARK_MOVE_COST = 2
    }
}

/**
 * 玩家與 AI 共用的指令入口。
 *
 * 所有會改變戰局的動作都集中在這裡，而且每個動作都是「先驗證、再執行」的形狀。
 * 好處是 UI 可以先呼叫 `canXxx` 決定按鈕要不要變灰，
 * 而 AI 可以放心亂試 —— 不合法的指令一律回 false，不會把戰局搞成半套狀態。
 */
object Orders {

    /** 移動範圍。結果留在 session.pathfinder 裡，之後可以直接查路徑。 */
    fun computeReachable(session: Session, unit: ArmyUnit, into: MutableList<Int>) {
        into.clear()
        if (unit.movesLeft <= 0 || unit.isLoaded) return
        val rules = UnitMoveRules(session, unit)
        session.pathfinder.explore(unit.tile, unit.movesLeft, rules)
        for (tile in session.pathfinder.reached) {
            if (tile == unit.tile) continue
            if (!rules.canEndOn(tile)) continue
            into.add(tile)
        }
    }

    fun canMoveTo(session: Session, unit: ArmyUnit, target: Int): Boolean {
        if (unit.movesLeft <= 0 || unit.isLoaded) return false
        if (!UnitMoveRules(session, unit).canEndOn(target)) return false
        return session.pathfinder.origin == unit.tile && session.pathfinder.isReachable(target)
    }

    /**
     * [unit] 能不能站在 [tile] 這座城裡（不是城市格一律可以）。
     *
     * 自己與盟友的城隨便進；敵方與無主的城只有能佔領的部隊進得去 ——
     * 進去就是圍攻。沒在打仗的第三國的城誰都不能進，那等於佔了別人的城
     * 卻既不打也不走。
     */
    fun mayStandIn(session: Session, unit: ArmyUnit, tile: Int): Boolean {
        val pid = session.cityProvinceAt(tile)
        if (pid < 0) return true
        val owner = session.provinceOwner[pid]
        if (owner == unit.nationId) return true
        // 盟友的城可以路過，平常不能停。陸軍是直接生在城市格上的，守軍也站在那一格修城防：
        // 讓盟軍停進去，那座城就造不了兵、主人自己的守軍也進不來。
        // 例外是「代守」：城防已經被打光的盟友城市，能佔領的陸軍可以站進去替它擋著。
        // 城不易主（見 [isCustodian]）。
        if (owner >= 0 && session.diplomacy.isAllied(owner, unit.nationId)) {
            return session.cityHp[pid] <= 0 && unit.kind.canCapture && unit.kind.domain == Domain.LAND
        }
        if (owner >= 0 && !session.isHostile(owner, unit.nationId)) return false
        if (session.isCityShutTo(tile, unit.nationId)) return false
        return unit.kind.canCapture && unit.kind.domain == Domain.LAND
    }

    /**
     * 這支部隊是不是正在替盟友代守一座城：站在盟友的城市格上，而那座城不是它自己的。
     *
     * 代守是本專案的規則。參考遊戲裡走進盟友的空城會直接把它拿走，連盟友最後一座城
     * 也拿得走、盟友因此滅亡；這裡保留「搶在敵人前面保住那座城」這個用途，
     * 拿掉「搶隊友的城」這個漏洞。代守期間城主不能在那裡造兵，城防由代守的部隊修。
     */
    fun isCustodian(session: Session, unit: ArmyUnit): Boolean {
        if (unit.isLoaded || unit.kind.domain != Domain.LAND) return false
        val pid = session.cityProvinceAt(unit.tile)
        if (pid < 0) return false
        val owner = session.provinceOwner[pid]
        return owner >= 0 && owner != unit.nationId && session.diplomacy.isAllied(owner, unit.nationId)
    }

    /**
     * 執行移動。呼叫端必須先跑過 [computeReachable]（範圍計算與路徑回溯共用同一次搜尋）。
     * 回傳實際走到的格；沒動就回傳原地。
     */
    fun move(session: Session, unit: ArmyUnit, target: Int, path: MutableList<Int>): Int {
        if (!canMoveTo(session, unit, target)) return unit.tile
        session.pathfinder.buildPath(target, path)
        if (path.size < 2) return unit.tile

        val spent = session.pathfinder.costTo(target)
        session.relocate(unit, target)
        unit.movesLeft = (unit.movesLeft - spent).coerceAtLeast(0)
        unit.entrenchment = 0

        onArrived(session, unit)
        return target
    }

    /** 抵達之後的連鎖效果：佔領、視野、勝負重判。 */
    private fun onArrived(session: Session, unit: ArmyUnit) {
        tryCapture(session, unit)
        session.refreshOutcome()
    }

    /**
     * 佔領：陸軍站上省會就整省易主。
     *
     * 為什麼不需要「留守」：省一旦易主，補給、收入、增援點全部跟著換邊，
     * 對手要拿回去就得再打一次省會。這已經足夠讓玩家有守土的動機，
     * 不必再加一層駐軍規則。
     */
    fun tryCapture(session: Session, unit: ArmyUnit): Boolean {
        if (!unit.kind.canCapture || unit.kind.domain != Domain.LAND) return false
        val province = session.map.provinceAt(unit.tile) ?: return false
        if (province.capitalTile != unit.tile) return false
        val owner = session.provinceOwner[province.id]
        if (owner == unit.nationId) return false
        if (owner >= 0 && !session.isHostile(owner, unit.nationId)) return false
        // 城要先被打垮才易主。站上去不算佔領 —— 一座還在還手的城市，
        // 不會因為有人走到門口就換旗。
        if (province.hasCity && session.cityHp[province.id] > 0) return false
        return session.captureProvince(province.id, unit.nationId)
    }

    /**
     * 一次移動的快照，用來撤回。
     *
     * 沒有戰爭迷霧，所以移動不會揭露任何東西 —— 走錯一步純粹是手滑，
     * 沒有理由讓玩家為此付出一整支部隊的一回合。同類作品都允許撤回，
     * 條件是「還沒做別的事」。
     */
    class MoveRecord(
        val unitId: Int,
        val from: Int,
        val movesBefore: Int,
        val entrenchmentBefore: Int
    )

    fun snapshot(unit: ArmyUnit) =
        MoveRecord(unit.id, unit.tile, unit.movesLeft, unit.entrenchment)

    fun canUndo(session: Session, record: MoveRecord): Boolean {
        val unit = session.unitById(record.unitId) ?: return false
        // 開過火就不能撤回移動：突擊連殺之後 hasAttacked 仍是 false，得另外看。
        if (!unit.isAlive || unit.hasAttacked || unit.firedThisTurn || unit.isLoaded) return false
        if (unit.tile == record.from) return false
        return session.isTileFreeFor(unit, record.from)
    }

    /** 把部隊放回原位，移動點與築壕值一併還原。 */
    fun undoMove(session: Session, record: MoveRecord): Boolean {
        if (!canUndo(session, record)) return false
        val unit = session.unitById(record.unitId) ?: return false
        session.relocate(unit, record.from)
        unit.movesLeft = record.movesBefore
        unit.entrenchment = record.entrenchmentBefore
        return true
    }

    // ------------------------------------------------------------------
    // 戰鬥
    // ------------------------------------------------------------------

    /**
     * 轟擊一座沒有守軍的城市。城防歸零之後城市不會自己易主 ——
     * 佔領仍然要有人走進去，這一步只是把門打開。
     *
     * 把城防打到零算一次殲敵：突擊兵種照樣不定身、還能再打或開進去（見 [attack]）。
     */
    private fun strikeCity(session: Session, attacker: ArmyUnit, targetTile: Int): CombatResult? {
        val pid = cityTargetAt(session, attacker, targetTile)
        if (pid < 0) return null
        val damage = Combat.cityStrike(
            attacker,
            session.nations[attacker.nationId].techBonus(attacker.kind.branch),
            session.commandAura(attacker),
            session.moraleOf(attacker),
            session.rng
        )
        if (damage <= 0) return null
        val dealt = session.damageCity(pid, damage)
        val chains = dealt > 0 && session.cityHp[pid] == 0 && attacker.kind.isAssault
        if (!chains) attacker.movesLeft = 0
        attacker.entrenchment = 0
        attacker.hasAttacked = !chains
        attacker.firedThisTurn = true
        attacker.supply = (attacker.supply - ATTACK_SUPPLY_COST).coerceAtLeast(0)
        session.pushEvent(
            "event_city_shelled",
            listOf(session.map.provinces[pid].nameKey, dealt),
            targetTile,
            attacker.nationId
        )
        session.refreshOutcome()
        return CombatResult(
            damageToDefender = 0,
            damageToAttacker = 0,
            defenderDestroyed = false,
            attackerDestroyed = false,
            attackerLevelled = false,
            defenderLevelled = false,
            damageToDefenderCity = dealt
        )
    }

    fun canAttack(session: Session, attacker: ArmyUnit, targetTile: Int): Boolean =
        findTarget(session, attacker, targetTile) != null ||
            cityTargetAt(session, attacker, targetTile) >= 0

    /** 這格上有沒有這支部隊打得到的敵人。 */
    fun findTarget(session: Session, attacker: ArmyUnit, targetTile: Int): ArmyUnit? {
        if (attacker.hasAttacked || !attacker.isAlive || attacker.isLoaded) return null
        if (!attacker.kind.canOpenFire) return null
        // 陷入混亂的部隊打不出去，這是包圍戰術的收益。
        if (session.isDisrupted(attacker)) return null
        val distance = session.map.distance(attacker.tile, targetTile)
        if (!Combat.canReach(attacker, distance)) return null
        for (domain in Domain.values()) {
            val target = session.unitAt(targetTile, domain) ?: continue
            if (!session.isHostile(target.nationId, attacker.nationId)) continue
            if (attacker.kind.versus(target.kind.targetClass) <= 0) continue
            if (attacker.nationId == session.playerNationId && !session.isUnitVisibleToPlayer(target)) continue
            return target
        }
        return null
    }

    /**
     * 能不能對某國宣戰。
     *
     * 同陣營不行 —— 那是打自己人。已經在打、或對方已經亡國也不行。
     * 中立國可以：旁觀國不動是因為沒人找它麻煩，不是因為它打不得。
     */
    fun canDeclareWar(session: Session, declarer: Int, target: Int): Boolean {
        if (declarer == target) return false
        val a = session.nations.getOrNull(declarer) ?: return false
        val b = session.nations.getOrNull(target) ?: return false
        if (a.eliminated || b.eliminated) return false
        if (session.sameBloc(declarer, target)) return false
        return !session.diplomacy.isAtWar(declarer, target)
    }

    /** 宣戰。對方若屬於敵對陣營，會連同它的整個陣營一起提早參戰。 */
    fun declareWar(session: Session, declarer: Int, target: Int): Boolean {
        if (!canDeclareWar(session, declarer, target)) return false
        session.diplomacy.set(declarer, target, Relation.WAR)
        session.pushEvent(
            "event_war_declared",
            listOf(session.nations[declarer].nameKey, session.nations[target].nameKey),
            -1,
            declarer
        )
        session.activateBlocWars()
        session.refreshOutcome()
        return true
    }

    /**
     * 這一格是不是一座「可以直接轟」的空城，回傳省份 id，不是的話回 -1。
     *
     * 沒有守軍的城市也該打得到。城防是易主的門檻，如果只有站上去圍攻
     * 一條路，那座城在被拿下之前就完全無法互動 —— 砲兵在射程內卻對著它
     * 沒有任何選項可按。
     */
    fun cityTargetAt(session: Session, attacker: ArmyUnit, tile: Int): Int {
        if (attacker.hasAttacked || !attacker.isAlive || attacker.isLoaded) return -1
        if (!attacker.kind.canOpenFire) return -1
        if (session.isDisrupted(attacker)) return -1
        if (Combat.versusCity(attacker.kind) <= 0) return -1
        if (!Combat.canReach(attacker, session.map.distance(attacker.tile, tile))) return -1
        if (session.anyUnitAt(tile)) return -1
        val pid = session.cityProvinceAt(tile)
        if (pid < 0 || session.cityHp[pid] <= 0) return -1
        val owner = session.provinceOwner[pid]
        if (owner == attacker.nationId) return -1
        if (owner >= 0 && !session.isHostile(owner, attacker.nationId)) return -1
        return pid
    }

    fun collectTargets(session: Session, attacker: ArmyUnit, into: MutableList<Int>) {
        into.clear()
        if (attacker.hasAttacked || !attacker.kind.canOpenFire || attacker.isLoaded) return
        if (session.isDisrupted(attacker)) return
        val map = session.map
        val range = attacker.kind.maxRange
        val tiles = ArrayList<Int>(3 * range * (range + 1) + 1)
        map.collectWithin(attacker.tile, range, tiles)
        for (tile in tiles) {
            if (findTarget(session, attacker, tile) != null ||
                cityTargetAt(session, attacker, tile) >= 0
            ) {
                into.add(tile)
            }
        }
    }

    fun buildContext(session: Session, attacker: ArmyUnit, defender: ArmyUnit): CombatContext {
        val map = session.map
        // 城防已經被打光的城市不再替駐軍擋傷害 —— 那才是「城破了」的意思。
        val defenderInCity = session.cityShields(defender)
        val attackerInCity = session.cityShields(attacker)

        return CombatContext(
            attacker = attacker,
            defender = defender,
            defenderTerrain = map.terrainAt(defender.tile),
            attackerTerrain = map.terrainAt(attacker.tile),
            distance = map.distance(attacker.tile, defender.tile),
            attackerTech = session.nations[attacker.nationId].techBonus(attacker.kind.branch),
            defenderTech = session.nations[defender.nationId].techBonus(defender.kind.branch),
            attackerAura = session.commandAura(attacker),
            defenderAura = session.commandAura(defender),
            attackerAtSea = session.isEmbarked(attacker),
            defenderAtSea = session.isEmbarked(defender),
            attackerMorale = session.moraleOf(attacker),
            defenderMorale = session.moraleOf(defender),
            attackerInCity = attackerInCity,
            defenderInCity = defenderInCity
        )
    }

    /** 不改變任何狀態的傷害預測，戰前面板與 AI 都用它。 */
    fun previewDamage(session: Session, attacker: ArmyUnit, defender: ArmyUnit): Int =
        Combat.previewDamage(buildContext(session, attacker, defender))

    fun attack(session: Session, attacker: ArmyUnit, targetTile: Int): CombatResult? {
        val defender = findTarget(session, attacker, targetTile)
            ?: return strikeCity(session, attacker, targetTile)
        val ctx = buildContext(session, attacker, defender)
        val result = Combat.resolve(ctx, session.rng)

        // 城市替駐軍擋下的那一層，扣在城防上。
        val defenderCity = session.cityProvinceAt(defender.tile)
        val wallsBefore = if (defenderCity >= 0) session.cityHp[defenderCity] else 0
        session.damageCity(defenderCity, result.damageToDefenderCity)
        val razed = wallsBefore > 0 && session.cityHp[defenderCity] == 0
        session.damageCity(session.cityProvinceAt(attacker.tile), result.damageToAttackerCity)

        attacker.entrenchment = 0
        attacker.firedThisTurn = true
        // 消耗補給：連續進攻會把戰線推到補給極限，這是攻勢有節奏的原因。
        attacker.supply = (attacker.supply - ATTACK_SUPPLY_COST).coerceAtLeast(0)

        /*
         * 突擊：擊毀目標之後可以立刻再打一次，而且能一路連鎖下去。
         *
         * 這一條讓裝甲從「數值高一點的兵」變成「能一口氣打穿一條戰線的兵」，
         * 也是它值那個價錢的唯一理由。連鎖會自然停止 —— 打不死下一個就結束了 ——
         * 所以不需要另外設上限。
         *
         * 殲敵也不花移動點：可以先原地連殺、再往前推、再連殺，跟 World Conqueror
         * 的裝甲一樣。移動仍然只有本回合剩下的那些點，不會因為殺敵而回滿。
         *
         * 「殲敵」照 World Conqueror 的算法：打死守軍、或把城防打到零，都算一次。
         * 所以裝甲是攻城的主力 —— 一輛坦克可以先拆掉城防、接著打城裡的守軍、
         * 殺掉之後直接開進去。
         *
         * 除此之外一律「開火即定身」：沒殺掉、或不是突擊兵種，本回合就不能再走。
         * 這讓「移動到哪裡開火」變成一個真正的抉擇。
         */
        val chains = (result.defenderDestroyed || razed) && attacker.isAlive && attacker.kind.isAssault
        attacker.hasAttacked = !chains
        if (!chains) attacker.movesLeft = 0

        // 謠言：帶這個技能的指揮官出手之後，有機會再把目標往混亂推一級。
        if (defender.isAlive &&
            attacker.commander?.has(CommanderSkill.RUMOUR) == true &&
            session.rng.chance(RUMOUR_CHANCE)
        ) {
            defender.addRumour()
        }

        val attackerNation = session.nations[attacker.nationId]
        val defenderNation = session.nations[defender.nationId]

        if (result.defenderDestroyed) {
            attackerNation.unitsKilled++
            session.pushEvent(
                "event_unit_destroyed",
                listOf(defender.kind.key, defenderNation.nameKey),
                defender.tile,
                attacker.nationId
            )
            session.destroyUnit(defender)
        }
        if (result.attackerDestroyed) {
            defenderNation.unitsKilled++
            session.pushEvent(
                "event_unit_destroyed",
                listOf(attacker.kind.key, attackerNation.nameKey),
                attacker.tile,
                defender.nationId
            )
            session.destroyUnit(attacker)
        }

        session.refreshOutcome()
        return result
    }

    // ------------------------------------------------------------------
    // 運輸
    // ------------------------------------------------------------------
    //
    // 陸軍有兩種渡海的方法。自己下水浮渡不花錢，但慢（一格兩點移動力）、沒有補給、
    // 沒有防禦，只適合過窄海峽。運輸艦一回合七格、船上的部隊算有補給、挨打的是船，
    // 適合跨海遠征 —— 代價是船錢，以及船沉了整船的人一起沒。

    /** [unit] 旁邊那些現在可以讓它上去的運輸艦所在的格子。 */
    fun collectBoardable(session: Session, unit: ArmyUnit, into: MutableList<Int>) {
        into.clear()
        if (!unit.isAlive || unit.isLoaded || unit.movesLeft <= 0) return
        val buf = IntArray(6)
        val n = session.map.neighbours(unit.tile, buf)
        for (i in 0 until n) {
            val transport = session.primaryUnitAt(buf[i]) ?: continue
            if (canLoad(session, unit, transport)) into.add(buf[i])
        }
    }

    /** [transport] 船上有人現在可以下去的格子。 */
    fun collectLandings(session: Session, transport: ArmyUnit, into: MutableList<Int>) {
        into.clear()
        if (!transport.isAlive || transport.cargo.isEmpty()) return
        val buf = IntArray(6)
        val n = session.map.neighbours(transport.tile, buf)
        for (i in 0 until n) {
            if (passengerFor(session, transport, buf[i]) != null) into.add(buf[i])
        }
    }

    /** 船上第一支下得了 [target] 這一格的部隊；沒有就回 null。 */
    fun passengerFor(session: Session, transport: ArmyUnit, target: Int): ArmyUnit? {
        for (id in transport.cargo) {
            val passenger = session.unitById(id) ?: continue
            if (canUnload(session, passenger, target)) return passenger
        }
        return null
    }

    fun canLoad(session: Session, passenger: ArmyUnit, transport: ArmyUnit): Boolean {
        if (passenger.isLoaded || transport.isLoaded) return false
        if (passenger.nationId != transport.nationId) return false
        if (!transport.kind.canCarry(passenger.kind)) return false
        if (transport.cargo.size >= transport.kind.capacity) return false
        if (passenger.movesLeft <= 0) return false
        return session.map.distance(passenger.tile, transport.tile) <= 1
    }

    fun load(session: Session, passenger: ArmyUnit, transport: ArmyUnit): Boolean {
        if (!canLoad(session, passenger, transport)) return false
        session.clearOccupancy(passenger.tile, session.layerOf(passenger), passenger.id)
        passenger.tile = transport.tile
        passenger.transportId = transport.id
        passenger.movesLeft = 0
        passenger.entrenchment = 0
        transport.cargo.add(passenger.id)
        return true
    }

    fun canUnload(session: Session, passenger: ArmyUnit, target: Int): Boolean {
        if (!passenger.isLoaded) return false
        // 上船用掉這一回合；要到下一回合才下得了船。沒有這一條，上船再從另一側
        // 下船等於一回合白白多走兩格。
        if (passenger.movesLeft <= 0) return false
        val transport = session.unitById(passenger.transportId) ?: return false
        if (session.map.distance(transport.tile, target) > 1) return false
        if (!session.isTileFreeFor(passenger, target)) return false
        if (!mayStandIn(session, passenger, target)) return false
        val terrain = session.map.terrainAt(target)
        return when (passenger.kind.domain) {
            Domain.LAND -> terrain.isLand && (!passenger.kind.vehicle || terrain.vehiclePassable)
            Domain.SEA -> terrain.isWater
        }
    }

    /**
     * 登陸。上岸的部隊本回合不能再動 —— 兩棲兵種例外，
     * 這正是海軍陸戰隊存在的理由：它是唯一能「下船就打」的部隊。
     */
    fun unload(session: Session, passenger: ArmyUnit, target: Int): Boolean {
        if (!canUnload(session, passenger, target)) return false
        val transport = session.unitById(passenger.transportId) ?: return false
        transport.cargo.remove(passenger.id)
        passenger.transportId = -1
        passenger.tile = target
        session.setOccupancy(target, session.layerFor(passenger.kind, target), passenger.id)
        if (passenger.kind.isAmphibious) {
            passenger.movesLeft = 0
            passenger.hasAttacked = false
        } else {
            passenger.movesLeft = 0
            passenger.hasAttacked = true
        }
        onArrived(session, passenger)
        return true
    }

    // ------------------------------------------------------------------
    // 生產與研發
    // ------------------------------------------------------------------

    /** 這個省能不能造這種兵。 */
    fun canBuild(session: Session, nationId: Int, provinceId: Int, kind: UnitKind, size: Int = 1): Boolean =
        buildBlocker(session, nationId, provinceId, kind, size) == BuildBlocker.NONE

    /**
     * 造一支 [size] 個編制的部隊要多少錢。
     *
     * 編制在徵召的時候就決定，照編制數等比付錢 —— 沒有打折，也沒有事後併編。
     * 大編制的好處只有「集中在一格」，那在一格一支部隊的規則下已經夠值錢了。
     */
    fun buildCost(kind: UnitKind, size: Int): Int = kind.cost * size.coerceIn(1, ArmyUnit.MAX_SIZE)

    enum class BuildBlocker { NONE, NOT_OWNED, NO_CITY, LOW_INDUSTRY, NOT_COASTAL, NO_ROOM, NO_FUNDS }

    fun buildBlocker(session: Session, nationId: Int, provinceId: Int, kind: UnitKind, size: Int = 1): BuildBlocker {
        if (provinceId !in session.provinceOwner.indices) return BuildBlocker.NOT_OWNED
        if (session.provinceOwner[provinceId] != nationId) return BuildBlocker.NOT_OWNED
        val province = session.map.provinces[provinceId]
        if (!province.hasCity) return BuildBlocker.NO_CITY
        if (province.industry < kind.industry) return BuildBlocker.LOW_INDUSTRY
        if (session.nations[nationId].funds < buildCost(kind, size)) return BuildBlocker.NO_FUNDS
        if (kind.isNaval) {
            if (!province.coastal) return BuildBlocker.NOT_COASTAL
            if (navalSpawnTile(session, province.capitalTile) < 0) return BuildBlocker.NO_ROOM
        } else {
            if (!session.isTileFree(province.capitalTile)) return BuildBlocker.NO_ROOM
        }
        return BuildBlocker.NONE
    }

    /** 港口旁邊第一個空著的水格。 */
    private fun navalSpawnTile(session: Session, cityTile: Int): Int {
        val buf = IntArray(6)
        val n = session.map.neighbours(cityTile, buf)
        for (i in 0 until n) {
            val tile = buf[i]
            if (session.map.isWater(tile) && session.isTileFree(tile)) return tile
        }
        return -1
    }

    fun build(session: Session, nationId: Int, provinceId: Int, kind: UnitKind, size: Int = 1): ArmyUnit? {
        if (!canBuild(session, nationId, provinceId, kind, size)) return null
        val province = session.map.provinces[provinceId]
        val tile = if (kind.isNaval) navalSpawnTile(session, province.capitalTile) else province.capitalTile
        if (tile < 0) return null
        val nation = session.nations[nationId]
        val unit = session.spawnUnit(kind, nationId, tile) ?: return null
        unit.size = size
        unit.restoreFullHp()
        nation.funds -= buildCost(kind, unit.size)
        session.pushEvent("event_unit_built", listOf(kind.key, province.nameKey), tile, nationId)
        return unit
    }

    fun canResearch(session: Session, nationId: Int, branch: TechBranch): Boolean {
        val nation = session.nations[nationId]
        return nation.canResearch(branch) && nation.funds >= nation.techCost(branch)
    }

    fun research(session: Session, nationId: Int, branch: TechBranch): Boolean {
        if (!canResearch(session, nationId, branch)) return false
        val nation = session.nations[nationId]
        nation.funds -= nation.techCost(branch)
        nation.tech[branch.ordinal]++
        session.pushEvent("event_tech_advanced", listOf(branch.name, nation.nameKey), -1, nationId)
        return true
    }

    /** 花錢就地補血：補滿的價錢是造價的 100/180，依缺多少比例算。前線修不滿，只能靠城市。 */
    fun repairCost(unit: ArmyUnit): Int {
        val missing = (unit.maxHp - unit.hp).coerceAtLeast(0)
        if (unit.maxHp <= 0) return 0
        return (buildCost(unit.kind, unit.size).toLong() * missing * 100 / unit.maxHp / 180).toInt()
    }

    fun canRepair(session: Session, unit: ArmyUnit): Boolean {
        if (unit.hp >= unit.maxHp) return false
        if (!session.isSupplySource(unit.tile, unit.nationId)) return false
        return session.nations[unit.nationId].funds >= repairCost(unit)
    }

    fun repair(session: Session, unit: ArmyUnit): Boolean {
        if (!canRepair(session, unit)) return false
        session.nations[unit.nationId].funds -= repairCost(unit)
        unit.restoreFullHp()
        unit.resupply(ArmyUnit.MAX_SUPPLY)
        unit.movesLeft = 0
        unit.hasAttacked = true
        return true
    }

    /** 指派指揮官。一位指揮官同時只能帶一支部隊。 */
    fun assignCommander(session: Session, unit: ArmyUnit, commanderId: String): Boolean {
        if (commanderId.isNotEmpty()) {
            for (other in session.units) {
                if (other.id != unit.id && other.commanderId == commanderId) return false
            }
        }
        unit.commanderId = commanderId
        return true
    }

    const val ATTACK_SUPPLY_COST = 12

    /** 謠言技能生效的機率。 */
    const val RUMOUR_CHANCE = 55
}
