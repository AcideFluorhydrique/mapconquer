// SPDX-FileCopyrightText: 2026 AcideFluorhydrique
// SPDX-License-Identifier: GPL-3.0-or-later

package io.github.acidefluorhydrique.mapconquer.game

import io.github.acidefluorhydrique.mapconquer.units.UnitKind

/** 劇情事件的觸發條件。一個事件的條件要全部成立才會發生。 */
sealed class StoryCondition {
    /** 到了第 [turn] 回合（含）以後。 */
    class FromTurn(val turn: Int) : StoryCondition()

    /** 第 [turn] 回合（含）以前。拿來寫「夠快打下來才會發生」。 */
    class UntilTurn(val turn: Int) : StoryCondition()

    /** [code] 或它的盟友握有這些省份的全部。 */
    class Held(val code: String, val provinces: IntArray) : StoryCondition()

    /** [code] 剩下的 [kind] 少於 [count] 支。拿來寫「某艘軍艦沉了」。 */
    class Fewer(val code: String, val kind: UnitKind, val count: Int) : StoryCondition()

    /** 所有目標都達成了，正要宣布勝利。這時發生的事可以讓仗繼續打下去。 */
    object Won : StoryCondition()
}

/** 劇情事件造成的後果。 */
sealed class StoryEffect {
    /** [code] 全國的士氣加減 [shift] 級，持續 [turns] 回合。 */
    class Morale(val code: String, val shift: Int, val turns: Int) : StoryEffect()

    /**
     * [code] 加入陣營 [bloc]，立刻照陣營重排關係；空字串代表退出戰爭、對誰都和平。
     * 還沒進場的預備國家（見 [Nation.reserve]）也是由這個效果進場的。
     */
    class Join(val code: String, val bloc: String, val profile: AiProfile?) : StoryEffect()

    /** 在 [tile] 附近替 [code] 放 [count] 支部隊。放不下的就不放。 */
    class Spawn(
        val code: String, val kind: UnitKind, val level: Int, val size: Int,
        val count: Int, val tile: Int
    ) : StoryEffect()

    /** 給 [code] 一筆錢；負的就是扣錢，扣到零為止。 */
    class Funds(val code: String, val amount: Int) : StoryEffect()

    /** 省份直接轉手，不算攻下。 */
    class Cede(val code: String, val provinces: IntArray) : StoryEffect()

    /** [code] 的部隊損失最大 HP 的 [percent]%，最少留 1 點。[kind] 是 null 代表全部兵種。 */
    class Hurt(val code: String, val kind: UnitKind?, val percent: Int) : StoryEffect()

    /** 多一條勝利條件。 */
    class Goal(val objective: Objective) : StoryEffect()

    /** 回合上限延後。星等的門檻跟著延。 */
    class Extend(val turns: Int) : StoryEffect()
}

/**
 * 一則劇情事件：在某個時機發生一次，給玩家看一段話，並且改變戰局。
 *
 * 事件寫在劇本檔的 [events] 區段（產生器的格式見 tools/scenarios.py），跟關卡目標
 * 一樣不必動 Kotlin。[minDifficulty] 讓高難度多出一些只有那裡才有的意外。
 */
class StoryEvent(
    val id: String,
    val minDifficulty: Difficulty,
    val conditions: List<StoryCondition>,
    val effects: List<StoryEffect>,
    /** 對話框上掛誰的國旗。 */
    val speaker: String
) {
    val titleKey: String get() = "story_${id}_title"
    val textKey: String get() = "story_$id"

    /** 只在宣布勝利的那一刻檢查，不跟其他事件一起輪。 */
    val isFinale: Boolean get() = conditions.any { it is StoryCondition.Won }
}

/** 劇情事件的判定與執行。狀態（發生過哪些）存在 [Session.firedStory]。 */
internal object Story {

    /** 把現在該發生的事件都執行掉。事件可以引發別的事件，所以跑到沒有新的為止。 */
    fun advance(session: Session) {
        var again = true
        while (again) {
            again = false
            for (event in session.scenario.story) {
                if (event.isFinale || !isDue(session, event)) continue
                fire(session, event)
                again = true
            }
        }
    }

    /** 目標全部達成時呼叫。回傳有沒有事件發生 —— 有的話勝負要重新判定。 */
    fun finale(session: Session): Boolean {
        val event = session.scenario.story.firstOrNull { it.isFinale && isDue(session, it) } ?: return false
        fire(session, event)
        return true
    }

    private fun isDue(session: Session, event: StoryEvent): Boolean =
        event.id !in session.firedStory &&
            session.difficulty >= event.minDifficulty &&
            event.conditions.all { isMet(session, it) }

    private fun isMet(session: Session, condition: StoryCondition): Boolean = when (condition) {
        is StoryCondition.FromTurn -> session.turn >= condition.turn
        is StoryCondition.UntilTurn -> session.turn <= condition.turn
        is StoryCondition.Held -> {
            val nation = session.nationByCode(condition.code)
            nation != null && condition.provinces.all { session.isHeldBySideOf(it, nation.id) }
        }
        is StoryCondition.Fewer -> {
            val nation = session.nationByCode(condition.code)
            nation != null && session.units.count {
                it.isAlive && it.nationId == nation.id && it.kind == condition.kind
            } < condition.count
        }
        StoryCondition.Won -> true
    }

    /** 執行一則事件。測試會直接叫它，好確認每一則的效果都真的發生。 */
    fun fire(session: Session, event: StoryEvent) {
        session.firedStory.add(event.id)
        session.pendingStory.addLast(event)
        for (effect in event.effects) apply(session, effect)
        // 增援裡可能有補給卡車，盟友也可能換了一批。補給圈不重算的話，畫面上看到的跟
        // 存檔再讀回來的不一樣，AI 也會照著舊的圈走。
        session.refreshSupplyView()
    }

    private fun apply(session: Session, effect: StoryEffect) {
        when (effect) {
            is StoryEffect.Morale -> session.nationByCode(effect.code)?.let {
                it.moraleShift = effect.shift
                it.moraleUntil = session.turn + effect.turns - 1
            }
            is StoryEffect.Join -> session.nationByCode(effect.code)?.let {
                session.joinBloc(it, effect.bloc, effect.profile)
            }
            is StoryEffect.Spawn -> spawn(session, effect)
            is StoryEffect.Funds -> session.nationByCode(effect.code)?.let {
                it.funds = (it.funds + effect.amount).coerceAtLeast(0)
            }
            is StoryEffect.Cede -> session.nationByCode(effect.code)?.let {
                for (pid in effect.provinces) session.cedeProvince(pid, it.id)
            }
            is StoryEffect.Hurt -> {
                val nation = session.nationByCode(effect.code) ?: return
                for (unit in session.units) {
                    if (unit.nationId != nation.id || !unit.isAlive) continue
                    if (effect.kind != null && unit.kind != effect.kind) continue
                    unit.hp = (unit.hp - unit.maxHp * effect.percent / 100).coerceAtLeast(1)
                }
            }
            // 這兩個不改動局面：勝負判定直接從發生過的事件推出來（Session.objectives）。
            is StoryEffect.Goal, is StoryEffect.Extend -> Unit
        }
    }

    private fun spawn(session: Session, effect: StoryEffect.Spawn) {
        val nation = session.nationByCode(effect.code) ?: return
        if (nation.eliminated) return
        repeat(effect.count) {
            val tile = landingTile(session, effect, nation.id) ?: return
            session.spawnUnit(effect.kind, nation.id, tile, effect.level)?.let { it.size = effect.size }
        }
    }

    /** 從指定的格子往外找第一個站得下的空格。不會空降進別人的城。 */
    private fun landingTile(session: Session, effect: StoryEffect.Spawn, nationId: Int): Int? {
        val map = session.map
        val seen = hashSetOf(effect.tile)
        var ring = listOf(effect.tile)
        val buf = IntArray(6)
        for (distance in 0..SPAWN_RADIUS) {
            for (tile in ring) {
                if (!session.isTileFree(tile) || map.isWater(tile) != effect.kind.isNaval) continue
                if (effect.kind.vehicle && !map.terrainAt(tile).vehiclePassable) continue
                val city = session.cityProvinceAt(tile)
                if (city >= 0 && !session.isHeldBySideOf(city, nationId)) continue
                return tile
            }
            val next = ArrayList<Int>()
            for (tile in ring) {
                val n = map.neighbours(tile, buf)
                for (i in 0 until n) if (seen.add(buf[i])) next.add(buf[i])
            }
            ring = next
        }
        return null
    }

    private const val SPAWN_RADIUS = 6
}
