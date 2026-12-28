// SPDX-FileCopyrightText: 2026 AcideFluorhydrique
// SPDX-License-Identifier: GPL-3.0-or-later

package io.github.acidefluorhydrique.mapconquer.ai

import io.github.acidefluorhydrique.mapconquer.game.AiProfile
import io.github.acidefluorhydrique.mapconquer.game.AirMission
import io.github.acidefluorhydrique.mapconquer.game.AirOps
import io.github.acidefluorhydrique.mapconquer.game.Orders
import io.github.acidefluorhydrique.mapconquer.game.Session
import io.github.acidefluorhydrique.mapconquer.game.UnitMoveRules
import io.github.acidefluorhydrique.mapconquer.units.ArmyUnit
import io.github.acidefluorhydrique.mapconquer.units.Combat
import io.github.acidefluorhydrique.mapconquer.units.CombatContext
import io.github.acidefluorhydrique.mapconquer.units.Domain
import io.github.acidefluorhydrique.mapconquer.units.TechBranch
import io.github.acidefluorhydrique.mapconquer.units.UnitKind
import io.github.acidefluorhydrique.mapconquer.world.WorldMap

/**
 * 電腦玩家。
 *
 * 設計上有兩個硬性要求，其他都是為它們服務的：
 *
 * 1. **可分段執行。** 世界地圖上可能有三十個 AI 國家，如果一個回合結束就
 *    在同一影格裡把它們全部跑完，畫面會凍住好幾秒。所以整個 AI 寫成狀態機，
 *    [step] 一次只做一件事，由 GameView 決定一影格要推進幾步 ——
 *    順帶讓玩家看得到 AI 的部隊一支一支地動，而不是瞬間傳送。
 *
 * 2. **不作弊，但看得到全局。** AI 讀的是完整棋盤（沒有為它另做一套迷霧），
 *    可是它的部隊、金錢、戰鬥公式跟玩家完全一樣。難度調的是資源而不是規則，
 *    這樣玩家在高難度學到的東西才不會是錯的。
 *
 * 決策本身是貪心的：每支部隊獨立挑「這回合我能做的最好的一件事」。
 * 這在六角格戰棋上意外地夠用 —— 因為 ZOC 與補給會自動把貪心的部隊
 * 逼成一條戰線，不需要一個真的懂戰略的規劃器。
 */
class AiPlayer(private val session: Session, private val nationId: Int) {

    private enum class Phase { RESEARCH, AIR, PRODUCTION, UNITS, DONE }

    private var phase = Phase.RESEARCH
    private val queue = ArrayDeque<Int>()
    private val reachable = ArrayList<Int>(128)
    private val targets = ArrayList<Int>(32)
    private val path = ArrayList<Int>(32)
    private val airTargets = ArrayList<Int>(64)
    private val route = ArrayList<Int>(64)
    private val coastBuf = IntArray(6)
    private var sortiesFlown = 0
    private var builtThisTurn = 0
    private var unitCount = session.units.count { it.nationId == nationId && it.isAlive }

    private val nation get() = session.nations[nationId]
    private val profile get() = nation.aiProfile

    /**
     * 侵略性格：集中兵力、成群攻城（見 [focus]、[coupling]、[assaultValue]）。
     * 其他性格完全不走這些路徑 —— 哪些國家要打閃電戰，是劇本逐國決定的。
     */
    private val aggressive: Boolean get() = profile == AiProfile.AGGRESSIVE

    val isDone: Boolean get() = phase == Phase.DONE

    // AI 沒有外交階段。誰跟誰打由陣營決定，開局就寫在劇本裡 ——
    // 原本會依「接壤 + 國力比」挑弱鄰宣戰，結果是幾十個國家互相亂打，
    // 玩家看到一張跟陣營完全對不上的地圖：軸心內鬥、誰都在打中立國。
    // 宣戰是玩家的權利，不是 AI 的日常行為。

    /** 做一件事。回傳 false 代表這個 AI 這回合已經沒事做了。 */
    fun step(): Boolean {
        // 旁觀者整個回合不做事。守軍留在原地，資金不動，也不研發 ——
        // 中立不是「暫時還沒開打」，是根本不參加。
        if (session.isBystander(nationId)) {
            phase = Phase.DONE
            return false
        }
        when (phase) {
            Phase.RESEARCH -> {
                considerResearch()
                phase = Phase.AIR
            }
            Phase.AIR -> {
                if (!flyOneMission()) phase = Phase.PRODUCTION
            }
            Phase.PRODUCTION -> {
                if (!buildOneUnit()) {
                    enqueueUnits()
                    phase = Phase.UNITS
                }
            }
            Phase.UNITS -> {
                if (queue.isEmpty()) {
                    phase = Phase.DONE
                } else {
                    val id = queue.removeFirst()
                    session.unitById(id)?.let { if (it.isAlive) actOn(it) }
                }
            }
            Phase.DONE -> return false
        }
        return phase != Phase.DONE
    }

    // ------------------------------------------------------------------
    // 外交
    // ------------------------------------------------------------------

    // ------------------------------------------------------------------
    // 研發
    // ------------------------------------------------------------------

    /**
     * 研發：只在錢多到「造完兵還有剩」時才點，而且優先補自己最常用的分支。
     * 這讓 AI 不會在缺兵的時候把錢燒在科技上，也不會四個分支平均攤成一事無成。
     */
    private fun considerResearch() {
        if (nation.funds < RESEARCH_RESERVE) return
        var best: TechBranch? = null
        var bestScore = 0
        for (branch in TechBranch.values()) {
            if (!nation.canResearch(branch)) continue
            val cost = nation.techCost(branch)
            if (nation.funds - cost < RESEARCH_RESERVE / 2) continue
            var score = 100 - nation.techLevel(branch) * 10
            score += countUnitsInBranch(branch) * 12
            if (branch == TechBranch.LOGISTICS) score += 20
            if (score > bestScore) {
                bestScore = score
                best = branch
            }
        }
        best?.let { Orders.research(session, nationId, it) }
    }

    private fun countUnitsInBranch(branch: TechBranch): Int =
        session.units.count { it.nationId == nationId && it.isAlive && it.kind.branch == branch }

    // ------------------------------------------------------------------
    // 空中任務
    // ------------------------------------------------------------------

    /**
     * 先轟再走：空襲排在生產與部隊行動之前，讓地面部隊去收打殘的目標。
     *
     * 只在「打下去的價值」接近任務價錢時才飛 —— 拿一百多塊的轟炸去刮一支
     * 九十塊的步兵是虧本生意。每回合付錢的架次設上限，錢才不會全燒在天上。
     * 空降不給 AI 用：它挑落點的眼光不夠，只會把傘兵丟進包圍圈送死。
     */
    private fun flyOneMission(): Boolean {
        var bestMission: AirMission? = null
        var bestTile = -1
        var bestRatio = MIN_SORTIE_VALUE_RATIO
        var bestFree = false
        for (mission in AirMission.ALL) {
            if (!mission.isStrike) continue
            AirOps.collectTargets(session, nationId, mission, airTargets)
            for (tile in airTargets) {
                val defender = AirOps.strikeTarget(session, nationId, mission, tile) ?: continue
                val dealt = AirOps.previewDamage(session, nationId, mission, defender)
                var value = worth(defender, dealt)
                if (dealt >= defender.hp) value += defender.kind.cost * defender.size * 0.5f
                // 艦載機不用錢，打得到就該飛，而且先飛；付錢的才要算划不划算。
                val free = AirOps.costFrom(session, mission, AirOps.launchBase(session, nationId, mission, tile)) == 0
                if (!free) {
                    if (sortiesFlown >= MAX_SORTIES_PER_TURN) continue
                    if (nation.funds < mission.totalCost + AIR_RESERVE) continue
                }
                val ratio = value / mission.totalCost + if (free) FREE_SORTIE_BONUS else 0f
                if (ratio > bestRatio) {
                    bestRatio = ratio
                    bestMission = mission
                    bestTile = tile
                    bestFree = free
                }
            }
        }
        val mission = bestMission ?: return false
        if (AirOps.fly(session, nationId, mission, bestTile) == null) return false
        if (!bestFree) sortiesFlown++
        return true
    }

    // ------------------------------------------------------------------
    // 生產
    // ------------------------------------------------------------------

    /** 一次只造一支，讓 [step] 保持細粒度。回傳 false 代表這回合造完了。 */
    private fun buildOneUnit(): Boolean {
        if (nation.funds < MIN_BUILD_FUNDS) return false
        // 固守的國家與地盤超大的勢力，一回合只補幾支兵、兵力也有上限（見 [buildCap]）。
        val cities = ownedCities()
        if (isCapped(profile, cities)) {
            if (builtThisTurn >= buildCap(cities)) return false
            if (unitCount >= armyCap(cities)) return false
        }
        // 所有 AI 共用的兵力上限，寬到正常打仗碰不到。它防的是打贏之後還一直堆兵：
        // 全 AI 模擬裡，敵人都投降了，贏的一方仍然每回合造兵，一局下來上千支，
        // 手機上每一個 AI 回合都會越來越慢。
        if (unitCount >= generalArmyCap(cities)) return false
        val kind = chooseUnitKind() ?: return false
        val size = chooseFormationSize(kind)

        var bestProvince = -1
        var bestScore = Int.MIN_VALUE
        for (province in session.map.provinces) {
            if (session.provinceOwner[province.id] != nationId) continue
            if (!Orders.canBuild(session, nationId, province.id, kind, size)) continue
            // 靠近戰線的城市優先出兵，省下行軍的回合。運輸艦例外：在最靠近等船部隊的港口造，
            // 不然船造在大西洋岸、人等在太平洋岸，光是繞過去就要十幾回合。
            val score = if (kind.isTransport) {
                -nearestWaitingDistance(province.capitalTile)
            } else {
                province.cityTier * 10 - distanceToNearestThreat(province.capitalTile)
            }
            if (score > bestScore) {
                bestScore = score
                bestProvince = province.id
            }
        }
        if (bestProvince < 0) return false
        if (Orders.build(session, nationId, bestProvince, kind, size) == null) return false
        builtThisTurn++
        unitCount++
        return true
    }

    /**
     * 編制在徵召時就決定。花不超過手上一半的錢，讓一回合的預算還能分給
     * 別的城市與兵種；錢少的時候退回一個編制。
     */
    private fun chooseFormationSize(kind: UnitKind): Int =
        // 運輸艦一艘就是一艘：編制大不會讓它多載人。
        if (kind.isTransport) 1 else (nation.funds / 2 / kind.cost).coerceIn(1, ArmyUnit.MAX_SIZE)

    /**
     * 兵種選擇：先補齊「缺什麼」再談「想要什麼」。
     *
     * 配額是寫死的比例而不是一個效用函式 —— 效用函式在這種多兵種互剋的空間裡
     * 很容易收斂到只造一種兵，而固定配額至少保證 AI 的軍隊是均衡的，
     * 玩家也不會遇到「整場只碰到步兵」這種無聊的對手。
     */
    private fun chooseUnitKind(): UnitKind? {
        // 配額照編制數算：一支四編制的步兵是四份步兵，不是一份。
        val owned = session.units.filter { it.nationId == nationId && it.isAlive }
        val total = owned.sumOf { it.size }.coerceAtLeast(1)
        val infantry = owned.filter { it.kind.branch == TechBranch.INFANTRY }.sumOf { it.size }
        val armour = owned.filter { it.kind.branch == TechBranch.ARMOUR }.sumOf { it.size }
        val artillery = owned.filter { it.kind.branch == TechBranch.ARTILLERY }.sumOf { it.size }
        val logistics = owned.filter { it.kind.isSupplier }.sumOf { it.size }

        val wants = ArrayList<UnitKind>(6)
        // 有人在岸上等船、船又不夠：先造船。沒有船，隔著海的敵人永遠打不到。
        if (needsAnotherTransport()) wants.add(UnitKind.TRANSPORT_SHIP)
        // 叢林與山佔了大半的戰場上，山地步兵走得動、一般步兵走不動。買不起或造不出來就退回步兵。
        val foot = if (ruggedTheatre) listOf(UnitKind.MOUNTAIN_INFANTRY, UnitKind.INFANTRY) else listOf(UnitKind.INFANTRY)
        if (infantry * 100 / total < 40) wants.addAll(foot)
        if (logistics == 0 || logistics * 100 / total < 8) wants.add(UnitKind.SUPPLY_TRUCK)
        if (artillery * 100 / total < 20) wants.add(UnitKind.ARTILLERY)
        if (armour * 100 / total < 25) wants.add(UnitKind.ARMOUR)
        if (wants.isEmpty()) wants.add(if (session.rng.chance(50)) UnitKind.ARMOUR else UnitKind.INFANTRY)

        // 從想要的清單裡挑一個現在買得起、而且真的有城市造得出來的。
        for (kind in wants) {
            if (nation.funds < kind.cost) continue
            val buildable = session.map.provinces.any {
                session.provinceOwner[it.id] == nationId &&
                    Orders.canBuild(session, nationId, it.id, kind)
            }
            if (buildable) return kind
        }
        return null
    }

    /**
     * [tile] 離最近的敵軍有多遠。一回合裡同一格只算一次。
     *
     * 這裡原本每次都把全地圖的部隊掃一遍，而固守的國家替每一支部隊選目標時，都會對
     * 自己的每一座城問一次 —— 部隊數 × 城市數 × 部隊數。1980 年的灰燼軍團兩百多座城、
     * 上千支部隊，一回合要算十億次，一局模擬跑了三個小時還沒結束。
     * 敵軍在我方的回合裡不會移動，所以一回合內的快取不會過時（被打掉的只會讓它略微高估）。
     */
    private fun distanceToNearestThreat(tile: Int): Int = threatCache.getOrPut(tile) {
        var best = Int.MAX_VALUE
        for (other in hostileTiles) {
            val d = session.map.distance(tile, other)
            if (d < best) best = d
        }
        if (best == Int.MAX_VALUE) 40 else best
    }

    /** 這張圖的陸地有沒有四分之一以上是車輛進不去的地形。 */
    private val ruggedTheatre: Boolean by lazy {
        val map = session.map
        var land = 0
        var closed = 0
        for (tile in 0 until map.tileCount) {
            if (!map.isLand(tile)) continue
            land++
            if (!map.terrainAt(tile).vehiclePassable) closed++
        }
        closed * 4 > land
    }

    /** 這一回合開始時所有敵軍站的格子。 */
    private val hostileTiles: IntArray by lazy {
        session.units.filter { it.isAlive && session.isHostile(it.nationId, nationId) }
            .map { it.tile }.toIntArray()
    }

    private val threatCache = HashMap<Int, Int>()

    // ------------------------------------------------------------------
    // 部隊行動
    // ------------------------------------------------------------------

    private fun enqueueUnits() {
        queue.clear()
        // 先動砲兵與空軍（打完再讓步兵上去收），最後才是補給車。
        val owned = session.units
            .filter { it.nationId == nationId && it.isAlive && !it.isLoaded }
            .sortedBy { orderPriority(it) }
        for (unit in owned) queue.add(unit.id)
    }

    private fun orderPriority(unit: ArmyUnit): Int = when {
        unit.kind.isBombard -> 0
        unit.kind.isSupplier -> 4
        unit.kind.canCapture -> 3
        else -> 2
    }

    private fun actOn(unit: ArmyUnit) {
        if (unit.kind.isTransport) {
            actAsTransport(unit)
            return
        }
        if (unit.kind.isSupplier) {
            moveTowardsFriendlyFront(unit)
            return
        }
        // 航艦打人靠飛機，飛機搆得到就不必再靠近：貼上去只是送給對方打。
        if (unit.kind.isAirbase && distanceToNearestThreat(unit.tile) <= CARRIER_STANDOFF) return
        // 先看站著不動能不能打到人 —— 砲兵尤其常常已經在射程內了。
        // 突擊兵種殺光了身邊的目標，本回合就還能走，接著往下做。
        if (attackWhilePossible(unit) && (unit.hasAttacked || !unit.isAlive)) return

        val goal = chooseGoal(unit)
        goalCache[unit.id] = goal
        if (aggressive && goal >= 0) {
            // 報到：後面選目標的同伴看得到這支已經往哪裡去了（見 [coupling]）。
            committed[goal] = (committed[goal] ?: 0) + 1
            memory[unit.id] = goal
        }
        if (goal >= 0) {
            if (wantsFerry(unit, goal)) {
                // 遠渡重洋只能搭船：旁邊有船就上，附近有船就走過去等。都沒有的話往海邊走、
                // 留在岸上等船來接（空船會來找等船的人，船不夠時會先造船）。
                // 絕不自己下水 —— 浮渡沒有補給，漂三十幾格到對岸之前早就餓死了。
                val ferry = nearestFerry(unit)
                if (ferry != null) {
                    if (!Orders.canLoad(session, unit, ferry)) moveTowards(unit, ferry.tile, stayAshore = true)
                    if (Orders.canLoad(session, unit, ferry)) Orders.load(session, unit, ferry)
                } else {
                    moveTowards(unit, goal, stayAshore = true)
                }
                return
            }
            moveTowards(unit, goal)
        }
        // 走完之後再試一次：移動常常會把目標帶進射程。
        attackWhilePossible(unit)
    }

    /**
     * 一直開火到不能再開為止。一般部隊打一次就定身；突擊兵種每殺掉一個
     * 就還能再打（見 Orders.attack），連鎖在打不死目標或沒有目標時自然結束。
     * 回傳有沒有開過火。
     */
    private fun attackWhilePossible(unit: ArmyUnit): Boolean {
        var fired = false
        while (unit.isAlive && tryAttackFrom(unit)) {
            fired = true
            if (unit.hasAttacked) break
        }
        return fired
    }

    /** 從現在的位置挑一個最划算的目標開火。 */
    private fun tryAttackFrom(unit: ArmyUnit): Boolean {
        if (unit.hasAttacked || !unit.kind.canOpenFire) return false
        Orders.collectTargets(session, unit, targets)
        if (targets.isEmpty()) return false

        var bestTile = -1
        var bestScore = 0f
        for (tile in targets) {
            val defender = Orders.findTarget(session, unit, tile)
            if (defender == null) {
                // 空城：沒有部隊可以評估，用打掉的城防當分數。壓低權重是
                // 因為拆城防不會直接減少對方的戰力，只是為佔領開路。
                val pid = Orders.cityTargetAt(session, unit, tile)
                if (pid < 0) continue
                val wall = Combat.previewCityStrike(
                    unit,
                    nation.techBonus(unit.kind.branch),
                    session.commandAura(unit),
                    session.moraleOf(unit)
                )
                val score = wall.coerceAtMost(session.cityHp[pid]).coerceAtMost(CITY_STRIKE_SCORE_CAP) * 0.4f
                if (score > bestScore) {
                    bestScore = score
                    bestTile = tile
                }
                continue
            }
            val ctx = Orders.buildContext(session, unit, defender)
            val dealt = Combat.previewDamage(ctx)
            // 反擊跟主動攻擊同一條公式，而且看的是挨打之後的殘血。
            val taken = Combat.previewRetaliation(ctx, dealt)

            // 價值換算成錢：打掉一支貴的部隊比打掉一支便宜的值錢，
            // 而自己的損失也用同一把尺量，AI 才不會拿戰列艦去換運輸船。
            // 一個四編制的部隊值四支的錢，也要夠多的傷害才打得死。
            // 侵略性格把自己的損失看輕一半：它願意拿兵去換城。
            val lossWeight = if (aggressive) AGGRESSIVE_LOSS_WEIGHT else 1f
            var score = worth(defender, dealt) - worth(unit, taken) * lossWeight
            if (dealt >= defender.hp) score += defender.kind.cost * defender.size * 0.5f
            if (taken >= unit.hp) score -= unit.kind.cost * unit.size * 0.8f * lossWeight
            // 守著城市的敵人優先清掉，那是勝利條件所在。
            if (session.map.provinceAt(defender.tile)?.capitalTile == defender.tile) score *= 1.3f
            if (aggressive) score += assaultValue(ctx, defender)

            if (score > bestScore) {
                bestScore = score
                bestTile = tile
            }
        }
        if (bestTile < 0) return false
        // 勝算門檻由難度決定：簡單模式的 AI 只在很有把握時才出手。
        if (bestScore < session.difficulty.aiAggressionFloor / 10f) return false
        return Orders.attack(session, unit, bestTile) != null
    }

    /**
     * 目標選擇。順序就是優先級：
     * 先救自己快掉的城，再打對面最近的城，都沒有的話往最近的敵人靠。
     */
    /** 打掉 [damage] 點 HP 值多少錢：依打掉的比例換算成這支部隊的造價。 */
    private fun worth(unit: ArmyUnit, damage: Int): Float {
        if (unit.maxHp <= 0) return 0f
        val share = damage.coerceAtMost(unit.hp).toFloat() / unit.maxHp
        return share * unit.kind.cost * unit.size
    }

    /**
     * 這支部隊這一回合的目標，算過就記住。[actOn] 輪到它自己行動時會重算一次；
     * 其他地方（造船、找等船的人）只是要個大概，用記住的就好。
     */
    private fun goalOf(unit: ArmyUnit): Int = goalCache.getOrPut(unit.id) { chooseGoal(unit) }

    private val goalCache = HashMap<Int, Int>()

    /** 這一回合在岸上等船的部隊站的格子（造船時算一次）。 */
    private val waitingTiles: IntArray by lazy {
        session.units.filter {
            it.nationId == nationId && it.isAlive && !it.isLoaded &&
                it.kind.domain == Domain.LAND && !it.kind.isSupplier &&
                goalOf(it).let { goal -> goal >= 0 && wantsFerry(it, goal) }
        }.map { it.tile }.toIntArray()
    }

    private fun chooseGoal(unit: ArmyUnit): Int {
        if (profile == AiProfile.TURTLE) {
            threatenedOwnCity(unit)?.let { return it }
        }
        var best = -1
        var bestScore = Float.NEGATIVE_INFINITY
        for (province in session.map.provinces) {
            val owner = session.provinceOwner[province.id]
            val hostile = owner < 0 || session.isHostile(owner, nationId)
            if (!hostile) continue
            if (owner < 0 && !province.hasCity) continue

            // 距離只扣分，不設上限。原本超過 28 格的目標一律不看，於是紐約的美軍（離最近的
            // 敵城 34 格）與澳洲的部隊（31 格）整局找不到目標，站在原地 —— 既不出發，
            // 也不會去要船，因為渡海與搭船的判斷都排在「選好目標」之後。
            val distance = session.map.distance(unit.tile, province.capitalTile)
            var score = province.cityTier * 30f + 20f - distance * 2.5f
            // 中立省份是白送的，優先吃。
            if (owner < 0) score += 25f
            // 隔著海的目標要渡海才到得了：同一塊陸地上還有事做就先做。
            if (needsCrossing(unit, province.capitalTile)) score -= OVERSEAS_GOAL_PENALTY
            if (aggressive) score += coupling(unit, province.capitalTile)
            if (score > bestScore) {
                bestScore = score
                best = province.capitalTile
            }
        }
        if (best < 0) {
            threatenedOwnCity(unit)?.let { return it }
        }
        return best
    }

    private fun threatenedOwnCity(unit: ArmyUnit): Int? {
        var best: Int? = null
        var bestScore = Float.NEGATIVE_INFINITY
        for (province in session.map.provinces) {
            if (session.provinceOwner[province.id] != nationId || !province.hasCity) continue
            val threat = distanceToNearestThreat(province.capitalTile)
            if (threat > CITY_ALERT_RANGE) continue
            val score = province.cityTier * 20f - threat * 3f -
                session.map.distance(unit.tile, province.capitalTile) * 1.5f
            if (score > bestScore) {
                bestScore = score
                best = province.capitalTile
            }
        }
        return best
    }

    // ------------------------------------------------------------------
    // 集結（只有侵略性格）
    // ------------------------------------------------------------------
    //
    // 貪心的部隊各自挑「離我近、等級高」的城，兵力就平均攤在每一座城前面，哪一座都打不下。
    // 閃電戰要的是同步：大家選同一個目標，而且同時動手。這裡把它寫成兩件事。
    //
    // 1. 打哪裡 —— 共識動態。每支部隊的目標是一個狀態 x_i，選目標時加上一個耦合項：
    //      x_i(t+1) = argmax_g [ 自己的分數_i(g) + 耦合(g, 已經選了 g 的同伴數) ]
    //    同一回合裡部隊一支一支依序選，等於 Gauss–Seidel 迭代；上一回合的目標留在 [memory]，
    //    給一點慣性當阻尼，免得今天打 A、明天打 B。耦合不是線性的：在湊齊「打下這座城要的
    //    兵力」N* 之前是吸引，湊齊之後變成排斥，多出來的兵自己去找下一座城。耦合太強會全軍
    //    擠去同一座城、側翼全空；太弱就退回各打各的。
    //
    // 2. 何時打 —— 法定數。單獨一擊算下來常常不划算（城裡的守軍只吃一半傷害、反擊卻是全額），
    //    但主攻城市周圍湊到 N* 的 [QUORUM_PERCENT] 之後，就不再要求每一擊都划算。
    //    先到的部隊停在城外等，人到齊了一起打。

    /**
     * 這一回合的主攻城市（城市格 → 打下它估計要幾支部隊 N*）。一回合算一次。
     *
     * 一座城值不值得主攻，看三件事：城的等級、手邊夠不夠兵（N* 越小越好打），以及打下來
     * 能不能讓一個國家投降 —— 城越少的國家越值得先打，滅掉一國就少一條戰線。
     */
    private val focus: Map<Int, Int> by lazy { if (aggressive) chooseFocus() else emptyMap() }

    /** 這一回合已經選了某個目標的部隊數（[coupling] 的耦合對象）。 */
    private val committed = HashMap<Int, Int>()

    /** 跨回合記住的目標（部隊 id → 目標格）。 */
    private val memory: HashMap<Int, Int> by lazy { goalMemoryOf(session, nationId) }

    private fun chooseFocus(): Map<Int, Int> {
        val attackers = session.units.filter {
            it.nationId == nationId && it.isAlive && !it.isLoaded &&
                it.kind.domain == Domain.LAND && it.kind.canAttack && !it.kind.isSupplier
        }
        if (attackers.isEmpty()) return emptyMap()
        val defenders = session.units.filter {
            it.isAlive && it.kind.domain == Domain.LAND && session.isHostile(it.nationId, nationId)
        }
        val citiesOf = HashMap<Int, Int>()
        for (province in session.map.provinces) {
            val owner = session.provinceOwner[province.id]
            if (owner >= 0 && province.hasCity) citiesOf[owner] = (citiesOf[owner] ?: 0) + 1
        }

        val tiles = ArrayList<Int>()
        val needs = ArrayList<Int>()
        val scores = ArrayList<Float>()
        for (province in session.map.provinces) {
            if (!province.hasCity) continue
            val owner = session.provinceOwner[province.id]
            if (owner < 0 || !session.isHostile(owner, nationId)) continue
            val tile = province.capitalTile
            val land = landmassOf(tile)
            var near = 0
            var closest = Int.MAX_VALUE
            for (unit in attackers) {
                if (landmassOf(unit.tile) != land) continue
                val d = session.map.distance(unit.tile, tile)
                if (d < closest) closest = d
                if (d <= FOCUS_REACH) near++
            }
            if (near == 0) continue
            var garrison = 0
            for (other in defenders) {
                if (session.map.distance(other.tile, tile) <= 1) garrison += other.hp
            }
            val need = needFor(garrison, session.cityHp[province.id])
            val value = province.cityTier * 30f + 20f + KNOCKOUT_VALUE / (citiesOf[owner] ?: 1)
            // near / (near + need)：兵越多越好打，但不會無限上升；N* 大的城要更多兵才追得上。
            val score = value * near / (near + need) - closest * 1.5f
            tiles.add(tile)
            needs.add(need)
            scores.add(score)
        }
        val count = 1 + attackers.size / UNITS_PER_FOCUS
        val order = scores.indices.sortedByDescending { scores[it] }.take(count)
        return order.associate { tiles[it] to needs[it] }
    }

    /**
     * 選目標時的耦合項：主攻城市在湊齊 N* 之前加分，越缺人加得越多；湊齊之後扣分。
     * 上一回合選的目標再加 [GOAL_INERTIA]。
     */
    private fun coupling(unit: ArmyUnit, tile: Int): Float {
        var bonus = 0f
        val need = focus[tile]
        if (need != null) {
            val already = committed[tile] ?: 0
            bonus += if (already < need) {
                FOCUS_BASE + FOCUS_PULL * (need - already) / need
            } else {
                -OVERCOMMIT
            }
        }
        if (memory[unit.id] == tile) bonus += GOAL_INERTIA
        return bonus
    }

    /**
     * 侵略性格攻城時多算的價值：這一擊順便打掉的城防；主攻城市湊到法定數之後，
     * 再加一份「成群動手」的加分，讓不划算的單擊也打得出去。
     */
    private fun assaultValue(ctx: CombatContext, defender: ArmyUnit): Float {
        val pid = session.cityProvinceAt(defender.tile)
        if (pid < 0) return 0f
        var value = Combat.previewCityDamage(ctx).coerceAtMost(session.cityHp[pid]) * WALL_POINT_VALUE
        val need = focus[defender.tile] ?: return value
        if (assembledAround(defender.tile) >= quorumOf(need)) {
            value += defender.kind.cost * defender.size * ASSAULT_BONUS
        }
        return value
    }

    /** 現在站在 [tile] 兩格以內、能打的己方陸軍有幾支。 */
    private fun assembledAround(tile: Int): Int = session.units.count {
        it.nationId == nationId && it.isAlive && !it.isLoaded &&
            it.kind.domain == Domain.LAND && it.kind.canAttack &&
            session.map.distance(it.tile, tile) <= ASSEMBLY_RANGE
    }

    /** 補給車跟著自己人跑：找補給最低的友軍，站到它旁邊。 */
    private fun moveTowardsFriendlyFront(unit: ArmyUnit) {
        var target = -1
        var worstSupply = ArmyUnit.MAX_SUPPLY
        for (other in session.units) {
            if (other.nationId != nationId || !other.isAlive || other.id == unit.id) continue
            if (other.kind.isSupplier) continue
            if (other.supply < worstSupply) {
                worstSupply = other.supply
                target = other.tile
            }
        }
        if (target >= 0 && worstSupply < ArmyUnit.SUPPLY_STRAINED) moveTowards(unit, target)
    }

    /**
     * 朝目標走一步。
     *
     * 用「可達範圍裡離目標最近的格」而不是完整的多回合路徑：
     * 完整路徑在有敵軍的動態地圖上每回合都會作廢，算它是浪費；
     * 而貪心地縮短直線距離，配合 ZOC 造成的自然阻塞，
     * 產生的行軍路線在觀感上跟真的規劃過差不多。
     */
    private fun moveTowards(unit: ArmyUnit, goal: Int, stayAshore: Boolean = false) {
        if (unit.movesLeft <= 0) return
        // 軍艦跑遠路一律照航線走：直線前進的船會一頭撞上大陸，從大西洋到太平洋永遠到不了。
        if (unit.kind.domain == Domain.SEA && session.map.distance(unit.tile, goal) > session.movementFor(unit)) {
            followSeaRoute(unit, goal)
            return
        }
        Orders.computeReachable(session, unit, reachable)
        if (reachable.isEmpty()) return

        val map = session.map
        var bestTile = -1
        var bestScore = Float.NEGATIVE_INFINITY
        val currentDistance = map.distance(unit.tile, goal)
        // 目標在另一塊陸地上（或這支部隊已經在海上）：這一趟就是渡海，水不再是要避開的東西。
        val crossing = needsCrossing(unit, goal)

        for (tile in reachable) {
            var score = (currentDistance - map.distance(tile, goal)) * 10f
            // 同樣的推進距離下，挑戰車與火炮難打的地形。
            val terrain = map.terrainAt(tile)
            // 要去搭船的部隊留在岸上等，不自己下水。
            if (stayAshore && terrain.isWater) continue
            // AI 不替盟友代守：那是玩家的判斷，電腦去做只會佔住盟友的城。
            if (isAlliedCity(tile)) continue
            score += (terrain.armourPenalty + terrain.artilleryPenalty) * 0.25f
            val afloat = unit.kind.domain == Domain.LAND && terrain.isWater
            // 別走出補給範圍。軍艦自帶物資，離港只是慢慢變弱，罰得輕得多。
            // 渡海途中本來就沒有補給，不為這個罰。
            if (!session.isSupplied(tile) && !(crossing && afloat)) {
                score -= if (unit.kind.domain == Domain.SEA) 3f else 12f
            }
            if (afloat) {
                // 浮渡中的陸軍沒有防禦，是活靶。不必渡海的時候，只有能大幅拉近距離才值得
                // 下水（抄近路過窄海峽）。必須渡海的時候不罰 —— 原本一律扣 35 分，而一回合
                // 最多只賺得到 40 分，於是 AI 永遠站在岸邊，隔著海的敵人它一輩子打不到。
                if (!crossing) score -= 35f
            } else if (crossing && landmassOf(tile) == landmassOf(goal)) {
                // 上岸：踏上目標那塊陸地本身就是進展。
                score += 15f
            }
            if (tile == goal) score += 40f
            if (score > bestScore) {
                bestScore = score
                bestTile = tile
            }
        }
        if (bestTile < 0 || bestScore <= 0f) {
            if (unit.kind.domain == Domain.SEA) {
                followSeaRoute(unit, goal)
                return
            }
            // 直線走不動了。陸軍改用尋路繞過去 —— 山脈、湖泊、海灣都會讓「往目標靠近一格」
            // 無路可走，而真正的路要先往旁邊繞。已經站在海邊等船的部隊不必再找。
            val ashore = unit.kind.domain == Domain.LAND && !map.isWater(unit.tile)
            val waitingAtShore = stayAshore && map.isCoastal(unit.tile, coastBuf)
            if (ashore && !waitingAtShore) followRoute(unit, goal, toCoast = crossing)
            return
        }
        Orders.move(session, unit, bestTile, path)
    }

    /**
     * 軍艦照航線開往 [goal]。
     *
     * 目標通常是一座陸上的城（或一支在岸上等船的部隊），船到不了那一格，所以終點取
     * 「開得到的水域裡離目標最近的那一格」，再沿著算出來的航線走這一回合走得到的最遠處。
     */
    private fun followSeaRoute(ship: ArmyUnit, goal: Int) {
        if (!spendRoute()) return
        val map = session.map
        val finder = session.pathfinder
        finder.explore(ship.tile, Int.MAX_VALUE / 4, UnitMoveRules(session, ship, ignoreEnemies = true))
        var target = -1
        var bestDistance = Int.MAX_VALUE
        var bestCost = Int.MAX_VALUE
        for (tile in 0 until map.tileCount) {
            if (!map.isWater(tile) || !finder.isReachable(tile)) continue
            val d = map.distance(tile, goal)
            val c = finder.costTo(tile)
            if (d < bestDistance || (d == bestDistance && c < bestCost)) {
                bestDistance = d
                bestCost = c
                target = tile
            }
        }
        if (target < 0 || target == ship.tile) return
        finder.buildPath(target, route)
        Orders.computeReachable(session, ship, reachable)
        var step = -1
        for (tile in route) {
            if (tile != ship.tile && reachable.contains(tile)) step = tile
        }
        if (step >= 0) Orders.move(session, ship, step, path)
    }

    /**
     * 沿著真正算出來的路線走一回合能走的那一段。
     *
     * 目標走得到就走向目標。走不到（隔著海，或 [toCoast] 表示這一趟要搭船）就改去
     * 「自己走得到的海岸裡，離目標最近的那一格」—— 船要到那裡才接得到人。原本等船的
     * 部隊只會朝對岸的方向直線前進，戰車因此在山腳下排成一排：它面前那片海岸，
     * 輪車根本下不去。
     *
     * 整張地圖的尋路不便宜，所以只在直線走不動時才用。
     */
    private fun followRoute(unit: ArmyUnit, goal: Int, toCoast: Boolean) {
        if (!spendRoute()) return
        val map = session.map
        val finder = session.pathfinder
        finder.explore(unit.tile, Int.MAX_VALUE / 4, UnitMoveRules(session, unit, ignoreEnemies = true))

        var target = if (!toCoast && finder.isReachable(goal)) goal else -1
        if (target < 0) {
            var bestDistance = Int.MAX_VALUE
            for (tile in 0 until map.tileCount) {
                if (!map.isLand(tile) || !finder.isReachable(tile)) continue
                if (!map.isCoastal(tile, coastBuf)) continue
                // 不佔港口本身：城市格要留給生產。
                if (session.cityProvinceAt(tile) >= 0) continue
                val d = map.distance(tile, goal)
                if (d < bestDistance) {
                    bestDistance = d
                    target = tile
                }
            }
        }
        if (target < 0 || target == unit.tile) return
        finder.buildPath(target, route)

        // 路線上這一回合走得到、而且停得下來的最遠一格。
        Orders.computeReachable(session, unit, reachable)
        var step = -1
        for (tile in route) {
            if (tile != unit.tile && reachable.contains(tile) && !isAlliedCity(tile)) step = tile
        }
        if (step >= 0) Orders.move(session, unit, step, path)
    }

    // ------------------------------------------------------------------
    // 運輸艦
    // ------------------------------------------------------------------

    /**
     * 這支陸軍該不該搭船去 [goal]：它在岸上、目標在海的另一邊，而且遠到不適合浮渡。
     * 浮渡沒有補給也沒有防禦，過窄海峽可以，跨海不行。
     */
    private fun wantsFerry(unit: ArmyUnit, goal: Int): Boolean {
        if (unit.kind.domain != Domain.LAND || unit.isLoaded) return false
        if (landmassOf(unit.tile) < 0 || !needsCrossing(unit, goal)) return false
        return session.map.distance(unit.tile, goal) > FLOAT_RANGE
    }

    /** 離 [unit] 最近、還有空位、而且近到值得走過去的己方運輸艦。 */
    private fun nearestFerry(unit: ArmyUnit): ArmyUnit? {
        var best: ArmyUnit? = null
        var bestDistance = FERRY_CALL_RANGE + 1
        for (other in session.units) {
            if (other.nationId != nationId || !other.isAlive || !other.kind.isTransport) continue
            if (other.cargo.size >= other.kind.capacity) continue
            val d = session.map.distance(unit.tile, other.tile)
            if (d < bestDistance) {
                bestDistance = d
                best = other
            }
        }
        return best
    }

    /**
     * 運輸艦的一回合。
     *
     * 載著人：開向船上那支部隊想去的地方，一靠上對岸就讓人下船。
     * 空船：去接最近一支在岸上等船的部隊。兩件事都沒有就待著。
     */
    private fun actAsTransport(ship: ArmyUnit) {
        val first = ship.cargo.firstNotNullOfOrNull { session.unitById(it) }
        if (first != null) {
            val goal = goalOf(first)
            if (goal < 0) return
            if (landCargo(ship, goal)) return
            val beach = landingWater(ship, first, goal)
            moveTowards(ship, if (beach >= 0) beach else goal)
            landCargo(ship, goal)
            return
        }
        var pickup = -1
        var bestDistance = Int.MAX_VALUE
        for (tile in waitingTiles) {
            val d = session.map.distance(ship.tile, tile)
            if (d < bestDistance) {
                bestDistance = d
                pickup = tile
            }
        }
        if (pickup >= 0 && bestDistance > 1) moveTowards(ship, pickup)
    }

    /**
     * 登陸的地方：目標那塊陸地上，旁邊有空地可以下船、又離目標最近的一格水。找不到回 -1。
     *
     * 原本船一律開到離目標最近的水面。目標是首都的話，那一段海岸站滿守軍，
     * 船就擠在外海，載著整支登陸部隊漂到關卡結束。
     */
    private fun landingWater(ship: ArmyUnit, passenger: ArmyUnit, goal: Int): Int {
        val map = session.map
        val mass = landmassOf(goal)
        val shore = IntArray(6)
        var best = -1
        var bestDistance = Int.MAX_VALUE
        for (tile in 0 until map.tileCount) {
            if (!map.isWater(tile) || (tile != ship.tile && !session.isTileFree(tile))) continue
            val d = map.distance(tile, goal)
            if (d >= bestDistance) continue
            val n = map.neighbours(tile, shore)
            val open = (0 until n).any { i ->
                val land = shore[i]
                landmassOf(land) == mass && map.isLand(land) && session.isTileFree(land) && !isAlliedCity(land) &&
                    (!passenger.kind.vehicle || map.terrainAt(land).vehiclePassable)
            }
            if (open) {
                best = tile
                bestDistance = d
            }
        }
        return best
    }

    /**
     * 讓船上的人下到 [goal] 那一塊陸地上，挑離目標最近的岸。回傳船是不是空了。
     * 只在目標那塊陸地下船 —— 不然船一離港就會把人放回出發的岸上。
     */
    private fun landCargo(ship: ArmyUnit, goal: Int): Boolean {
        val shore = IntArray(6)
        for (id in ship.cargo.toList()) {
            val passenger = session.unitById(id) ?: continue
            val n = session.map.neighbours(ship.tile, shore)
            var best = -1
            var bestDistance = Int.MAX_VALUE
            for (i in 0 until n) {
                val tile = shore[i]
                if (landmassOf(tile) < 0 || landmassOf(tile) != landmassOf(goal)) continue
                if (isAlliedCity(tile)) continue
                if (!Orders.canUnload(session, passenger, tile)) continue
                val d = session.map.distance(tile, goal)
                if (d < bestDistance) {
                    bestDistance = d
                    best = tile
                }
            }
            if (best >= 0) Orders.unload(session, passenger, best)
        }
        return ship.cargo.isEmpty()
    }

    /** 這一國有多少陸軍在等船，以及手上有幾艘運輸艦。決定要不要造船。 */
    /**
     * 全地圖的尋路一回合最多算幾次。每次是整張地圖的最短路，上千支部隊都要算的話，
     * 一回合要好幾秒；額度用完的部隊這回合先等，下回合再走。
     */
    private fun spendRoute(): Boolean {
        if (routesLeft <= 0) return false
        routesLeft--
        return true
    }

    private var routesLeft = MAX_ROUTES_PER_TURN

    /** 這一國有幾座城。 */
    private fun ownedCities(): Int =
        session.map.provinces.count { it.hasCity && session.provinceOwner[it.id] == nationId }

    /** 離 [tile] 最近的一支等船部隊有多遠；沒有人在等就回一個很大的數。 */
    private fun nearestWaitingDistance(tile: Int): Int {
        var best = Int.MAX_VALUE / 2
        for (other in waitingTiles) {
            val d = session.map.distance(tile, other)
            if (d < best) best = d
        }
        return best
    }

    private fun needsAnotherTransport(): Boolean {
        val waiting = waitingTiles.size
        val ships = session.units.count { it.nationId == nationId && it.isAlive && it.kind.isTransport }
        if (waiting == 0 || ships >= MAX_TRANSPORTS) return false
        // 一艘船載三支：等船的人多到現有的船兩趟也載不完，才再造一艘。
        return waiting > ships * UnitKind.TRANSPORT_SHIP.capacity * 2
    }

    /** 這一格是不是盟友（不是自己）的城市格。 */
    private fun isAlliedCity(tile: Int): Boolean {
        val pid = session.cityProvinceAt(tile)
        if (pid < 0) return false
        val owner = session.provinceOwner[pid]
        return owner >= 0 && owner != nationId && session.diplomacy.isAllied(owner, nationId)
    }

    /** 陸軍要到 [goal] 是不是得渡海：它已經在海上，或目標在另一塊陸地上。 */
    private fun needsCrossing(unit: ArmyUnit, goal: Int): Boolean {
        if (unit.kind.domain != Domain.LAND) return false
        val here = landmassOf(unit.tile)
        return here < 0 || here != landmassOf(goal)
    }

    /** 這一格屬於哪一塊相連的陸地；水域是 -1。 */
    private fun landmassOf(tile: Int): Int = landmasses[tile]

    /** 每一格的陸塊編號。地圖不會變，所以整局只算一次（見 [landmassesOf]）。 */
    private val landmasses: IntArray by lazy { landmassesOf(session.map) }

    /** 給 AI 用的無敵人路徑規劃，保留給之後的長程海運調度。 */
    @Suppress("unused")
    private fun idealRouteLength(unit: ArmyUnit, goal: Int): Int =
        session.pathfinder.routeTo(unit.tile, goal, UnitMoveRules(session, unit, ignoreEnemies = true), path)

    companion object {
        /** 國力比要到這個倍數才會主動宣戰。 */

        /** 低於這個錢就不研發，留著造兵。 */
        const val RESEARCH_RESERVE = 900

        const val MIN_BUILD_FUNDS = 90

        /** 空襲之後至少留這麼多錢給生產。 */
        const val AIR_RESERVE = 250
        const val MAX_SORTIES_PER_TURN = 3

        /** 拆城防的分數上限（以一擊打掉的城防點數計），別讓 AI 光顧著拆牆。 */
        const val CITY_STRIKE_SCORE_CAP = 30

        /** 預期戰果至少要值任務價錢的這個比例才飛。 */
        const val MIN_SORTIE_VALUE_RATIO = 0.75f

        /** 航艦離敵軍這麼近就停下來。比航程最短的戰鬥機再近一格，免得對方退一步就搆不到。 */
        val CARRIER_STANDOFF = AirMission.FIGHTER.range - 1

        /** 免費的出擊排在所有付錢的前面。 */
        const val FREE_SORTIE_BONUS = 100f
        /**
         * 這個國家受不受造兵上限：固守性格的國家，或地盤超過 [HUGE_NATION_CITIES] 座城的勢力。
         *
         * 上限跟性格是兩回事。1980 年的灰燼軍團要主動攻佔全世界，性格是侵略；但它握有兩百多
         * 座城，不設限的話，收入每回合都會整筆變成部隊，開局幾回合就把所有人淹死，AI 的
         * 計算量也會跟著部隊數失控。其他劇本裡最大的國家（1939 年的大英帝國）四十幾個省，
         * 碰不到這條線。
         */
        fun isCapped(profile: AiProfile, cities: Int): Boolean =
            profile == AiProfile.TURTLE || cities >= HUGE_NATION_CITIES

        /** 一回合最多造幾支兵：兩支，加上每二十座城一支（灰燼軍團開局約十二支）。 */
        fun buildCap(cities: Int): Int = CAPPED_BASE_BUILDS + cities.coerceAtLeast(0) / CAPPED_CITIES_PER_BUILD

        /** 最多養多少部隊：城市數的一倍半（至少六支）。灰燼軍團大約三百多支。 */
        fun armyCap(cities: Int): Int = maxOf(CAPPED_MIN_ARMY, cities * 3 / 2)

        /**
         * 所有 AI 的兵力上限：城市數的四倍，至少六十支（見 [buildOneUnit]）。
         *
         * 下限要高：省份少的國家（1939 年的德國只有六個省）正是需要靠兵力撐場面的那一方，
         * 照城市數算會被這條上限卡死。
         */
        fun generalArmyCap(cities: Int): Int = maxOf(GENERAL_MIN_ARMY, cities * GENERAL_UNITS_PER_CITY)

        const val GENERAL_MIN_ARMY = 60
        const val GENERAL_UNITS_PER_CITY = 4

        const val HUGE_NATION_CITIES = 60
        const val CAPPED_BASE_BUILDS = 2
        const val CAPPED_CITIES_PER_BUILD = 20
        const val CAPPED_MIN_ARMY = 6

        /** 見 [spendRoute]。 */
        const val MAX_ROUTES_PER_TURN = 24

        /** 目標在這個距離以內就自己浮渡過去，不等船。大約是一道海峽的寬度。 */
        const val FLOAT_RANGE = 6

        /** 運輸艦在這個距離以內，陸軍才會走過去搭。 */
        const val FERRY_CALL_RANGE = 10

        /** AI 最多養幾艘運輸艦。 */
        const val MAX_TRANSPORTS = 4

        /** 隔海目標的扣分：大約等於十格的距離，本地的目標優先。 */
        const val OVERSEAS_GOAL_PENALTY = 25f

        // ---- 集結（侵略性格），見 AiPlayer 的「集結」一節 ----

        /** 侵略性格看待自己損失的權重。 */
        const val AGGRESSIVE_LOSS_WEIGHT = 0.5f

        /** 打掉一點城防值多少（跟拆空城的權重一樣）。 */
        const val WALL_POINT_VALUE = 0.4f

        /** 湊到法定數之後，每一擊額外加的分數：守方造價 × 編制 × 這個比例。 */
        const val ASSAULT_BONUS = 0.3f

        /** 法定數：主攻城市周圍要有 N* 的這個百分比才一起動手。 */
        const val QUORUM_PERCENT = 60

        /** 「在城外集結」的範圍。 */
        const val ASSEMBLY_RANGE = 2

        /** 距離這麼近的部隊才算「手邊的兵」。 */
        const val FOCUS_REACH = 8

        /** 每這麼多支能打的部隊，多一座主攻城市。 */
        const val UNITS_PER_FOCUS = 15

        /** 主攻城市在湊齊之前的吸引力：固定的 [FOCUS_BASE]，加上依缺額遞減的 [FOCUS_PULL]。 */
        const val FOCUS_BASE = 30f
        const val FOCUS_PULL = 40f

        /** 湊齊之後再選它的扣分。 */
        const val OVERCOMMIT = 20f

        /** 繼續打上一回合選的目標的加分（阻尼）。 */
        const val GOAL_INERTIA = 15f

        /** 「打下它就滅掉一國」的價值，除以那一國剩下的城數。 */
        const val KNOCKOUT_VALUE = 60f

        /** N* 的估計：每支部隊每回合大約打掉這麼多守軍 HP 或城防，預計這麼多回合打下來。 */
        const val ASSAULT_DAMAGE_PER_UNIT = 22
        const val ASSAULT_TURNS = 3
        const val MIN_ASSAULT = 2
        const val MAX_ASSAULT = 12

        /**
         * 打下一座城估計要幾支部隊（N*）。守軍與城防在交火裡是同時被削的，
         * 所以取兩者中大的那個，而不是相加。
         */
        fun needFor(garrisonHp: Int, cityHp: Int): Int =
            (maxOf(garrisonHp, cityHp) / ASSAULT_DAMAGE_PER_UNIT / ASSAULT_TURNS + 1)
                .coerceIn(MIN_ASSAULT, MAX_ASSAULT)

        fun quorumOf(need: Int): Int = (need * QUORUM_PERCENT + 99) / 100

        /**
         * 跨回合的目標記憶。AiPlayer 每回合重建，記憶只好掛在 Session 上；用弱參照，
         * 一局結束就跟著回收。不存進存檔：讀檔後第一回合重新選一次，差別只是少一回合的慣性。
         */
        private val goalMemory = java.util.WeakHashMap<Session, HashMap<Int, HashMap<Int, Int>>>()

        @Synchronized
        private fun goalMemoryOf(session: Session, nationId: Int): HashMap<Int, Int> =
            goalMemory.getOrPut(session) { HashMap() }.getOrPut(nationId) { HashMap() }

        private val landmassCache = java.util.WeakHashMap<WorldMap, IntArray>()

        /** 把陸地分成一塊一塊相連的陸塊，回傳每一格的編號（水域 -1）。 */
        @Synchronized
        fun landmassesOf(map: WorldMap): IntArray = landmassCache.getOrPut(map) {
            val ids = IntArray(map.tileCount) { -1 }
            val buf = IntArray(6)
            val stack = ArrayList<Int>()
            var next = 0
            for (start in 0 until map.tileCount) {
                if (ids[start] >= 0 || !map.isLand(start)) continue
                ids[start] = next
                stack.add(start)
                while (stack.isNotEmpty()) {
                    val tile = stack.removeAt(stack.size - 1)
                    val n = map.neighbours(tile, buf)
                    for (i in 0 until n) {
                        val other = buf[i]
                        if (ids[other] < 0 && map.isLand(other)) {
                            ids[other] = next
                            stack.add(other)
                        }
                    }
                }
                next++
            }
            ids
        }
        const val CITY_ALERT_RANGE = 6
    }
}
