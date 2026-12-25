// SPDX-FileCopyrightText: 2026 AcideFluorhydrique
// SPDX-License-Identifier: GPL-3.0-or-later

package io.github.acidefluorhydrique.mapconquer.game

import io.github.acidefluorhydrique.mapconquer.units.ArmyUnit
import io.github.acidefluorhydrique.mapconquer.units.Combat
import io.github.acidefluorhydrique.mapconquer.units.CommanderSkill
import io.github.acidefluorhydrique.mapconquer.units.TargetClass
import io.github.acidefluorhydrique.mapconquer.units.TechBranch
import io.github.acidefluorhydrique.mapconquer.units.UnitKind

/**
 * 空中任務。
 *
 * 飛機不是棋盤上的棋子。原本的戰鬥機、轟炸機、運輸機是會站格子的部隊，
 * 結果它們停在敵城裡擋住佔領、在前線上空疊成一團、還要玩家每回合一架一架
 * 地移 —— 全是這個尺度用不著的細節。現在空軍是「花錢買一次出擊」：
 * 從機場或航艦起飛，打一下（或放一支傘兵下去），然後就回去了。
 *
 * 攻擊擲骰取參考遊戲戰鬥機 24–32、轟炸機 26–40 的量級。
 * [versus] 的三個值依序是對 SOFT / ARMOURED / SHIP 的效果百分比（本專案的規則）：
 * 戰鬥機掃射步兵、轟炸機專打戰車與軍艦，兩者互補，沒有哪個全能。
 */
enum class AirMission(
    val key: String,
    val cost: Int,
    /** 起飛的城市至少要有這個工業等級 —— 那就是「有機場」的意思。 */
    val industry: Int,
    /** 離起飛點的最大距離（格）。 */
    val range: Int,
    val attackMin: Int,
    val attackMax: Int,
    val versus: IntArray
) {
    FIGHTER("mission_fighter", 70, 2, 6, 24, 32, intArrayOf(100, 30, 25)),
    BOMBER("mission_bomber", 110, 3, 8, 26, 40, intArrayOf(40, 100, 100)),

    /** 空降：在目標格放下一支新的步兵。價錢另加一支步兵。 */
    AIRDROP("mission_airdrop", 60, 2, 6, 0, 0, intArrayOf(0, 0, 0));

    val descKey: String get() = key + "_desc"

    val isStrike: Boolean get() = this != AIRDROP

    /** 從城市起飛要付的錢。從航艦起飛的打擊不用錢，見 [AirOps.costFrom]。 */
    val totalCost: Int get() = if (this == AIRDROP) cost + AirOps.PARATROOPER.cost else cost

    fun versus(target: TargetClass): Int =
        if (attackMax > 0 && target.ordinal < versus.size) versus[target.ordinal] else 0

    /**
     * 打城牆的效果。轟炸機是幹這個的；戰鬥機的機炮與小炸彈只有一半的效果，
     * 但打得到 —— 原本只有轟炸機能炸空城，而轟炸機要大城才起飛得了，
     * 於是小機場旁邊就算有一座空城也完全沒有辦法。
     */
    val versusCity: Int get() = when (this) {
        BOMBER -> 100
        FIGHTER -> 50
        AIRDROP -> 0
    }

    companion object {
        val ALL: Array<AirMission> = values()
    }
}

/** 一次出擊的結果，給 UI 播報用。 */
class AirResult(
    val damageToUnit: Int,
    val damageToCity: Int,
    val destroyed: Boolean,
    /** 空降下來的那一支；打擊任務是 null。 */
    val dropped: ArmyUnit?
)

/**
 * 空中任務的規則。玩家與 AI 共用，跟 [Orders] 一樣「先驗證、再執行」。
 *
 * 限制只有兩條，而且都看得見：錢，以及每個起飛點每回合的架次。
 * 後者讓機場本身變成值得爭的東西 —— 多一座大城就多一個出擊架次。
 *
 * 航艦的那一次打擊不用錢：造艦時已經付過了，艦載機是它的主砲。原本照樣收費，
 * 結果一支航艦特遣隊只是一堆很貴、自己又不太會打的船。
 */
object AirOps {

    enum class Blocker { NONE, NO_FUNDS, NO_BASE }

    /** 空降下來的兵種。 */
    val PARATROOPER: UnitKind = UnitKind.INFANTRY

    /** 敵方防空能罩到目標的距離。 */
    const val FLAK_RANGE = 2

    /** 附近有空戰專家指揮官時的加成，半徑與司令部光環相同。 */
    private const val AIR_EXPERT_RANGE = 3

    /** 空降部隊落地時，每兩點防空火力扣掉 1% 的血，上限見下。 */
    private const val DROP_FLAK_LOSS_DIVISOR = 2
    private const val DROP_FLAK_MAX_LOSS = 60

    /**
     * 起飛點的鍵：城市用省份 id，航艦用「省份數 + 部隊 id」。
     * 兩者放在同一個集合裡記錄這回合飛過了沒有。
     */
    /** 航艦的甲板一回合只夠放一批飛機出去。 */
    const val CARRIER_SORTIES = 1

    /**
     * 起飛點 [key] 一回合能飛幾次。
     *
     * 城市看機場的大小，也就是工業等級：中型城市兩次、大城三次、都會四次。
     * 航艦只有一次。原本不分大小一律一次，結果一座都會的機場跟一艘航艦一樣忙不過來，
     * 而真正受甲板限制的是航艦。
     */
    fun sortieCapacity(session: Session, key: Int): Int {
        val provinces = session.map.provinces
        return if (key in provinces.indices) provinces[key].industry else CARRIER_SORTIES
    }

    /** 起飛點 [key] 這回合還能飛幾次。 */
    fun sortiesLeft(session: Session, key: Int): Int =
        (sortieCapacity(session, key) - session.sortieBases.count { it == key }).coerceAtLeast(0)

    /**
     * 從起飛點 [key] 飛一次 [mission] 要多少錢。航艦的打擊免費；空降照付 ——
     * 那是一支新的步兵，免費的話每艘航艦每回合都會生出一支部隊。
     */
    fun costFrom(session: Session, mission: AirMission, key: Int): Int =
        if (mission.isStrike && key >= session.map.provinces.size) 0 else mission.totalCost

    private fun canAfford(session: Session, nationId: Int, mission: AirMission, key: Int): Boolean =
        session.nations[nationId].funds >= costFrom(session, mission, key)

    /** 空降下來的那支步兵的等級、編制，以及能不能落地當回合就打。跟著空軍科技走。 */
    class DropQuality(val level: Int, val size: Int, val readyOnLanding: Boolean)

    /**
     * 空軍科技 0–1：一級、單編制；2：二級；3：兩編制；4：三級；5：落地當回合就能攻擊。
     * 價錢不變 —— 科技本身就是花出去的錢。
     */
    fun dropQuality(session: Session, nationId: Int): DropQuality {
        val tech = session.nations[nationId].techLevel(TechBranch.AIR)
        return DropQuality(
            level = when {
                tech >= 4 -> 3
                tech >= 2 -> 2
                else -> 1
            },
            size = if (tech >= 3) 2 else 1,
            readyOnLanding = tech >= 5
        )
    }

    private fun cityBaseKey(provinceId: Int) = provinceId
    private fun carrierBaseKey(session: Session, unit: ArmyUnit) = session.map.provinces.size + unit.id

    /** 不指定起飛點：任何一個還能飛的都行。AI 用這個。 */
    const val ANY_BASE = -1

    /** 最小的機場：工業等級到這裡的城市才有空軍可用。 */
    val MIN_AIRFIELD_INDUSTRY: Int = AirMission.ALL.minOf { it.industry }

    /**
     * [tile] 上屬於 [nationId] 的起飛點，回傳它的鍵；沒有就回 [ANY_BASE]。
     *
     * 航艦看那一格上的部隊；城市看那一格所屬的省 —— 跟生產一樣，點到省裡
     * 任何一格都算點到那座城。這回合飛過了的起飛點照樣回傳：面板會說明它飛過了。
     */
    fun baseAt(session: Session, nationId: Int, tile: Int): Int {
        if (tile !in 0 until session.map.tileCount) return ANY_BASE
        val unit = session.primaryUnitAt(tile)
        if (unit != null && unit.isAlive && unit.nationId == nationId && unit.kind.isAirbase) {
            return carrierBaseKey(session, unit)
        }
        val province = session.map.provinceAt(tile) ?: return ANY_BASE
        if (!province.hasCity || province.industry < MIN_AIRFIELD_INDUSTRY) return ANY_BASE
        if (session.provinceOwner[province.id] != nationId) return ANY_BASE
        return cityBaseKey(province.id)
    }

    /**
     * 找一個還沒飛過、付得起、而且搆得到 [target] 的起飛點，回傳它的鍵；沒有就回 -1。
     * 有好幾個時先用不必付錢的航艦，再挑最近的。
     * [target] 傳 -1 代表不看距離，只問「這回合還有沒有能飛的」。
     * [only] 指定起飛點時只考慮那一個：玩家是先點城市（或航艦）才派飛機的。
     */
    fun launchBase(session: Session, nationId: Int, mission: AirMission, target: Int, only: Int = ANY_BASE): Int =
        findBase(session, nationId, mission, target, only, ignoreFunds = false)

    private fun findBase(
        session: Session, nationId: Int, mission: AirMission, target: Int, only: Int, ignoreFunds: Boolean
    ): Int {
        val map = session.map
        var best = -1
        var bestDistance = Int.MAX_VALUE
        for (province in map.provinces) {
            if (!province.hasCity || province.industry < mission.industry) continue
            if (session.provinceOwner[province.id] != nationId) continue
            val key = cityBaseKey(province.id)
            if (only != ANY_BASE && key != only) continue
            if (sortiesLeft(session, key) <= 0) continue
            if (!ignoreFunds && !canAfford(session, nationId, mission, key)) continue
            val d = if (target < 0) 0 else map.distance(province.capitalTile, target)
            if (d > mission.range || d >= bestDistance) continue
            best = key
            bestDistance = d
        }
        // 免費的甲板一找到就蓋過付錢的機場，之後只跟其他甲板比遠近。
        if (mission.isStrike) bestDistance = Int.MAX_VALUE
        for (unit in session.units) {
            if (unit.nationId != nationId || !unit.isAlive || !unit.kind.isAirbase) continue
            val key = carrierBaseKey(session, unit)
            if (only != ANY_BASE && key != only) continue
            if (sortiesLeft(session, key) <= 0) continue
            if (!ignoreFunds && !canAfford(session, nationId, mission, key)) continue
            val d = if (target < 0) 0 else map.distance(unit.tile, target)
            if (d > mission.range || d >= bestDistance) continue
            best = key
            bestDistance = d
        }
        return best
    }

    fun blocker(session: Session, nationId: Int, mission: AirMission, only: Int = ANY_BASE): Blocker {
        if (launchBase(session, nationId, mission, -1, only) >= 0) return Blocker.NONE
        val any = findBase(session, nationId, mission, -1, only, ignoreFunds = true)
        return if (any < 0) Blocker.NO_BASE else Blocker.NO_FUNDS
    }

    /** 這一格上 [nationId] 的飛機打得到的敵軍；沒有就回 null。 */
    fun strikeTarget(session: Session, nationId: Int, mission: AirMission, tile: Int): ArmyUnit? {
        if (!mission.isStrike) return null
        val unit = session.primaryUnitAt(tile) ?: return null
        if (!unit.isAlive || !session.isHostile(unit.nationId, nationId)) return null
        if (mission.versus(unit.kind.targetClass) <= 0) return null
        // 看不見的潛艇炸不到 —— 跟地面部隊的規則一致。
        if (nationId == session.playerNationId && !session.isUnitVisibleToPlayer(unit)) return null
        return unit
    }

    /** 打擊任務可以直接炸一座沒有守軍的敵城，回傳省份 id；不行回 -1。 */
    fun cityTarget(session: Session, nationId: Int, mission: AirMission, tile: Int): Int {
        if (mission.versusCity <= 0) return -1
        if (session.anyUnitAt(tile)) return -1
        val pid = session.cityProvinceAt(tile)
        if (pid < 0 || session.cityHp[pid] <= 0) return -1
        val owner = session.provinceOwner[pid]
        if (owner == nationId) return -1
        if (owner >= 0 && !session.isHostile(owner, nationId)) return -1
        return pid
    }

    /** 空降能不能落在這一格。 */
    fun canDropAt(session: Session, nationId: Int, tile: Int): Boolean {
        val terrain = session.map.terrainAt(tile)
        if (!terrain.isLand || !session.isTileFree(tile)) return false
        val pid = session.cityProvinceAt(tile)
        if (pid < 0) return true
        // 還有城防的敵城落不下去，跟走不進去是同一條規則。
        if (session.isCityShutTo(tile, nationId)) return false
        // 跟走路進城同一條規則：自己的城、交戰國的城、無主的城可以；
        // 沒在打仗的第三國不行。
        val owner = session.provinceOwner[pid]
        // 盟友的城：平常不行，佔住它的城市格它就造不了兵。城防被打光的例外 —— 那是代守，
        // 而空降正是代守最常用的方式：盟友被圍、援軍走不到，只能從天上送一支進去
        // （見 Orders.mayStandIn 與 Orders.isCustodian）。
        if (owner >= 0 && owner != nationId && session.diplomacy.isAllied(owner, nationId)) {
            return session.cityHp[pid] <= 0
        }
        return owner < 0 || owner == nationId || session.isHostile(owner, nationId)
    }

    private fun isValidTarget(session: Session, nationId: Int, mission: AirMission, tile: Int): Boolean =
        if (mission == AirMission.AIRDROP) {
            canDropAt(session, nationId, tile)
        } else {
            strikeTarget(session, nationId, mission, tile) != null ||
                cityTarget(session, nationId, mission, tile) >= 0
        }

    fun canFly(session: Session, nationId: Int, mission: AirMission, tile: Int, only: Int = ANY_BASE): Boolean {
        if (tile !in 0 until session.map.tileCount) return false
        if (!isValidTarget(session, nationId, mission, tile)) return false
        return launchBase(session, nationId, mission, tile, only) >= 0
    }

    /** 這次出擊會從地圖上哪一格起飛（城市或航艦所在格）；沒有能飛的起飛點回 -1。給出擊動畫找起點用。 */
    fun launchTile(session: Session, nationId: Int, mission: AirMission, target: Int, only: Int = ANY_BASE): Int {
        val key = launchBase(session, nationId, mission, target, only)
        if (key < 0) return -1
        val provinces = session.map.provinces
        return if (key < provinces.size) provinces[key].capitalTile
        else session.unitById(key - provinces.size)?.tile ?: -1
    }

    /** 所有合法目標。範圍用每個起飛點各掃一次，比整張地圖逐格試便宜得多。 */
    fun collectTargets(
        session: Session,
        nationId: Int,
        mission: AirMission,
        into: MutableList<Int>,
        only: Int = ANY_BASE
    ) {
        into.clear()
        if (blocker(session, nationId, mission, only) != Blocker.NONE) return
        val map = session.map
        val seen = BooleanArray(map.tileCount)
        val area = ArrayList<Int>(3 * mission.range * (mission.range + 1) + 1)
        val origins = ArrayList<Int>()
        for (province in map.provinces) {
            if (!province.hasCity || province.industry < mission.industry) continue
            if (session.provinceOwner[province.id] != nationId) continue
            if (only != ANY_BASE && cityBaseKey(province.id) != only) continue
            if (sortiesLeft(session, cityBaseKey(province.id)) <= 0) continue
            if (!canAfford(session, nationId, mission, cityBaseKey(province.id))) continue
            origins.add(province.capitalTile)
        }
        for (unit in session.units) {
            if (unit.nationId != nationId || !unit.isAlive || !unit.kind.isAirbase) continue
            if (only != ANY_BASE && carrierBaseKey(session, unit) != only) continue
            if (sortiesLeft(session, carrierBaseKey(session, unit)) <= 0) continue
            if (!canAfford(session, nationId, mission, carrierBaseKey(session, unit))) continue
            origins.add(unit.tile)
        }
        for (origin in origins) {
            map.collectWithin(origin, mission.range, area)
            for (tile in area) {
                if (seen[tile]) continue
                seen[tile] = true
                if (isValidTarget(session, nationId, mission, tile)) into.add(tile)
            }
        }
    }

    /**
     * 目標四周敵方防空的總火力。
     *
     * 用兵種表的平均攻擊 × 「對空」那一欄：防空炮最高，巡洋艦、驅逐艦其次。
     * 殘血的防空打得比較少，所以先把防空炮打殘，再派飛機過去，是划算的順序。
     */
    fun flakAt(session: Session, nationId: Int, tile: Int): Int {
        var total = 0
        for (unit in session.units) {
            if (!unit.isAlive || unit.isLoaded) continue
            if (!session.isHostile(unit.nationId, nationId)) continue
            val aa = unit.kind.attackAgainst(TargetClass.AIRCRAFT)
            if (aa <= 0) continue
            if (session.map.distance(unit.tile, tile) > FLAK_RANGE) continue
            total += aa * ArmyUnit.attackPercent(unit.size) / 100 * unit.hp / unit.maxHp.coerceAtLeast(1)
        }
        return total
    }

    /**
     * 一次打擊的攻擊%：空軍科技、空戰專家，再被防空削減。
     *
     * 航艦上的指揮官帶著自己的艦載機：空戰專家在起飛的那艘航艦上，目標多遠都算。
     * 海戰專家加的是艦砲，也就是航艦被貼身時的還手，跟這裡無關（見 Combat）。
     */
    fun strikePercent(session: Session, nationId: Int, tile: Int, base: Int): Float {
        var p = 100f + session.nations[nationId].techBonus(TechBranch.AIR)
        val carrier = session.unitById(base - session.map.provinces.size)
        val aboard = carrier?.kind?.isAirbase == true && carrier.commander?.has(CommanderSkill.AIR_EXPERT) == true
        if (aboard || hasAirExpertNear(session, nationId, tile)) p *= 1.2f
        return Combat.flakFactor(flakAt(session, nationId, tile)) * p
    }

    private fun hasAirExpertNear(session: Session, nationId: Int, tile: Int): Boolean =
        session.units.any {
            it.isAlive && it.nationId == nationId &&
                it.commander?.has(CommanderSkill.AIR_EXPERT) == true &&
                session.map.distance(it.tile, tile) <= AIR_EXPERT_RANGE
        }

    /** 不改變狀態的傷害預測（平均擲骰）。AI 拿它挑目標。 */
    fun previewDamage(session: Session, nationId: Int, mission: AirMission, defender: ArmyUnit): Int =
        hitOn(
            session, nationId, mission, defender, (mission.attackMin + mission.attackMax) / 2,
            launchBase(session, nationId, mission, defender.tile)
        ).toUnit

    private fun hitOn(
        session: Session, nationId: Int, mission: AirMission, defender: ArmyUnit, roll: Int, base: Int
    ): Combat.Hit =
        Combat.airHit(
            roll,
            strikePercent(session, nationId, defender.tile, base),
            mission.versus(defender.kind.targetClass),
            defender,
            session.nations[defender.nationId].techBonus(defender.kind.branch),
            session.isEmbarked(defender),
            session.cityShields(defender)
        )

    /** 出擊。不合法就回 null，不會留下半套狀態。 */
    fun fly(session: Session, nationId: Int, mission: AirMission, tile: Int, only: Int = ANY_BASE): AirResult? {
        if (!canFly(session, nationId, mission, tile, only)) return null
        val base = launchBase(session, nationId, mission, tile, only)
        if (base < 0) return null
        val nation = session.nations[nationId]
        nation.funds -= costFrom(session, mission, base)
        session.sortieBases.add(base)

        val result = if (mission == AirMission.AIRDROP) {
            drop(session, nationId, tile)
        } else {
            strike(session, nationId, mission, tile, base)
        }
        session.refreshOutcome()
        return result
    }

    private fun drop(session: Session, nationId: Int, tile: Int): AirResult {
        val quality = dropQuality(session, nationId)
        val unit = session.spawnUnit(PARATROOPER, nationId, tile, quality.level)
            ?: return AirResult(0, 0, false, null)
        unit.size = quality.size
        // 精銳傘兵落地就能打，但不能再走 —— 跟海軍陸戰隊下船是同一條規則。
        if (quality.readyOnLanding) unit.hasAttacked = false
        // 對著防空跳傘要付出代價，但不會整支掉光 —— 那是轟炸機的工作。
        val loss = (flakAt(session, nationId, tile) / DROP_FLAK_LOSS_DIVISOR).coerceAtMost(DROP_FLAK_MAX_LOSS)
        unit.hp = (unit.maxHp - unit.maxHp * loss / 100).coerceAtLeast(1)
        session.pushEvent(
            "event_airdrop",
            listOf(session.nations[nationId].nameKey),
            tile,
            nationId
        )
        Orders.tryCapture(session, unit)
        return AirResult(0, 0, false, unit)
    }

    private fun strike(session: Session, nationId: Int, mission: AirMission, tile: Int, base: Int): AirResult {
        val defender = strikeTarget(session, nationId, mission, tile)
        if (defender == null) {
            val pid = cityTarget(session, nationId, mission, tile)
            if (pid < 0) return AirResult(0, 0, false, null)
            val roll = session.rng.range(mission.attackMin, mission.attackMax)
            val damage = Combat.airStrikeCity(roll, strikePercent(session, nationId, tile, base), mission.versusCity)
            val dealt = session.damageCity(pid, damage)
            session.pushEvent(
                "event_city_shelled",
                listOf(session.map.provinces[pid].nameKey, dealt),
                tile,
                nationId
            )
            return AirResult(0, dealt, false, null)
        }

        // 跟地面攻擊同一套城牆規則：駐軍吃一半，城防另外吃一份。
        val hit = hitOn(
            session, nationId, mission, defender, session.rng.range(mission.attackMin, mission.attackMax), base
        )
        val before = defender.hp
        defender.damage(hit.toUnit)
        val lost = before - defender.hp
        val dealtCity = session.damageCity(session.cityProvinceAt(defender.tile), hit.toCity)

        val defenderNation = session.nations[defender.nationId]
        session.pushEvent(
            "event_air_strike",
            listOf(defender.kind.key, defenderNation.nameKey, lost),
            tile,
            nationId
        )
        val destroyed = !defender.isAlive
        if (destroyed) {
            session.nations[nationId].unitsKilled++
            session.pushEvent(
                "event_unit_destroyed",
                listOf(defender.kind.key, defenderNation.nameKey),
                tile,
                nationId
            )
            session.destroyUnit(defender)
        }
        return AirResult(lost, dealtCity, destroyed, null)
    }
}
