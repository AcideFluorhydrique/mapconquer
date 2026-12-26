# SPDX-FileCopyrightText: 2026 AcideFluorhydrique
# SPDX-License-Identifier: GPL-3.0-or-later
"""
劇情戰役的文字：鍵 → (English, 正體, 简体)。

關卡是 `scn_<關卡>` 與 `scn_<關卡>_desc`，劇情事件是 `story_<代號>_title` 與 `story_<代號>`。
關卡與事件本身在 campaign_story.py。

故事裡的史實盡量查得到（華沙電臺、303 中隊、沃伊泰克、色當的那通電話）；軸心勝利的那幾關、
冷戰最後幾關與灰燼戰爭是虛構的。

歷史人物的臺詞一部分是真的說過的話（或它的意譯，例如「虎虎虎」、「我一定會回去」、諾曼第之前的
那句「出發」），一部分是遊戲替他們寫的，例如道丁、馮·波克望著克里姆林宮的那一句、朱可夫在諾門罕，
以及山本五十六的每一句。
"""

STORY_TEXT = {
    "scn_campaign_ww2_barbarossa": ("1941 · Barbarossa", "1941 · 巴巴羅薩", "1941 · 巴巴罗萨"),
    "scn_campaign_ww2_barbarossa_desc": (
        "Three thousand kilometres of front and one summer to cross it. Take Minsk, Kyiv and Smolensk before the roads turn to mud. Moscow is for another day.",
        "三千公里的戰線，只有一個夏天可以打。在道路變成泥漿之前拿下明斯克、基輔與斯摩棱斯克。莫斯科改天再說。",
        "三千公里的战线，只有一个夏天可以打。在道路变成泥浆之前拿下明斯克、基辅与斯摩棱斯克。莫斯科改天再说。"),
    "scn_campaign_ww2_leningrad": ("1941 · Leningrad", "1941 · 列寧格勒", "1941 · 列宁格勒"),
    "scn_campaign_ww2_leningrad_desc": (
        "The city has a sea at its front and a lake at its back. Cut the lake road at Shlisselburg first, and the rest is a question of guns.",
        "這座城前面是海，背後是湖。先在施呂瑟爾堡切斷湖邊的路，剩下的就是砲的問題。",
        "这座城前面是海，背后是湖。先在施吕瑟尔堡切断湖边的路，剩下的就是炮的问题。"),
    "scn_campaign_ww2_stalingrad": ("1942 · Stalingrad", "1942 · 史達林格勒", "1942 · 斯大林格勒"),
    "scn_campaign_ww2_stalingrad_desc": (
        "One city on one river. Take Stalingrad and Kamyshin, and keep an eye on the thin Romanian line behind you: everyone else is.",
        "一條河，一座城。拿下史達林格勒與卡梅申，並且留意你背後那條單薄的羅馬尼亞防線 —— 別人都在盯著它。",
        "一条河，一座城。拿下斯大林格勒与卡梅申，并且留意你背后那条单薄的罗马尼亚防线 —— 别人都在盯着它。"),
    "scn_campaign_ww2_moscow": ("1942 · Target Moscow", "1942 · 目標莫斯科", "1942 · 目标莫斯科"),
    "scn_campaign_ww2_moscow_desc": (
        "History stopped at the tram terminus. This time the southern armies have come north to help. Moscow, before the snow.",
        "歷史停在電車總站前面。這一次，南方的部隊北上來幫忙了。在下雪之前拿下莫斯科。",
        "历史停在电车总站前面。这一次，南方的部队北上来帮忙了。在下雪之前拿下莫斯科。"),
    "scn_campaign_ww2_sealion": ("1943 · Sealion", "1943 · 強渡英吉利", "1943 · 强渡英吉利"),
    "scn_campaign_ww2_sealion_desc": (
        "The east is quiet, and thirty-three kilometres of water are all that is left. Win the Channel first, land second, and take London.",
        "東邊安靜了，剩下的只有三十三公里的海。先打贏海峽，再登陸，然後拿下倫敦。",
        "东边安静了，剩下的只有三十三公里的海。先打赢海峡，再登陆，然后拿下伦敦。"),
    "scn_campaign_ww2_dunkirk": ("1940 · Dunkirk", "1940 · 敦克爾克", "1940 · 敦刻尔克"),
    "scn_campaign_ww2_dunkirk_desc": (
        "The army has its back to the sea and every boat in England is on its way. Hold Dunkirk to turn 14, on land, at sea and in the air.",
        "大軍背對著海，全英格蘭的船都在趕來的路上。陸、海、空一起，把敦克爾克守到第 14 回合。",
        "大军背对着海，全英格兰的船都在赶来的路上。陆、海、空一起，把敦刻尔克守到第 14 回合。"),
    "scn_campaign_ww2_london": ("1940 · Hold London", "1940 · 堅守倫敦", "1940 · 坚守伦敦"),
    "scn_campaign_ww2_london_desc": (
        "In our history they never came. In this one the barges sail. Keep London to turn 20.",
        "在我們的歷史裡他們沒有來。在這一個裡，駁船出海了。把倫敦守到第 20 回合。",
        "在我们的历史里他们没有来。在这一个里，驳船出海了。把伦敦守到第 20 回合。"),
    "scn_campaign_ww2_italy": ("1943 · Italy", "1943 · 解放義大利", "1943 · 解放意大利"),
    "scn_campaign_ww2_italy_desc": (
        "Sicily first, then the boot, then Rome. Take Palermo and Syracuse and see how long Italy still wants this war.",
        "先西西里，再靴子，最後是羅馬。拿下巴勒莫與夕拉庫沙，看看義大利還想不想打下去。",
        "先西西里，再靴子，最后是罗马。拿下巴勒莫与锡拉库萨，看看意大利还想不想打下去。"),
    "scn_campaign_ww2_normandy": ("1944 · Normandy", "1944 · 諾曼第", "1944 · 诺曼底"),
    "scn_campaign_ww2_normandy_desc": (
        "The beach is only the first day. Break out of the hedgerows before the armoured reserve wakes up, and be in Paris by the end of summer.",
        "海灘只是第一天。在對方的裝甲預備隊醒來之前衝出灌木籬牆，夏天結束前要到巴黎。",
        "海滩只是第一天。在对方的装甲预备队醒来之前冲出灌木篱墙，夏天结束前要到巴黎。"),
    "scn_campaign_ww2_rhine": ("1945 · Crossing the Rhine", "1945 · 渡過萊茵河", "1945 · 渡过莱茵河"),
    "scn_campaign_ww2_rhine_desc": (
        "Cologne, Essen, Frankfurt: the workshop of the war, behind one last river. Somewhere, somebody forgot to blow a bridge.",
        "科隆、埃森、法蘭克福：這場戰爭的工廠，躲在最後一條河後面。不知道在哪裡，有人忘了炸掉一座橋。",
        "科隆、埃森、法兰克福：这场战争的工厂，躲在最后一条河后面。不知道在哪里，有人忘了炸掉一座桥。"),
    "scn_campaign_ww2_berlin": ("1945 · Fortress Berlin", "1945 · 柏林要塞", "1945 · 柏林要塞"),
    "scn_campaign_ww2_berlin_desc": (
        "They have had two extra years to pour concrete. Four armies close in from both sides, and Berlin has become the strongest fortress ever built. Take it.",
        "他們多了兩年可以灌水泥。四國大軍從兩邊合圍，而柏林已經變成有史以來最堅固的要塞。拿下它。",
        "他们多了两年可以灌水泥。四国大军从两边合围，而柏林已经变成有史以来最坚固的要塞。拿下它。"),
    "scn_campaign_ww2_pearl": ("1941 · Pearl Harbor", "1941 · 偷襲珍珠港", "1941 · 偷袭珍珠港"),
    "scn_campaign_ww2_pearl_desc": (
        "A Sunday morning, and the battleships are lined up side by side. This time the transports came too: take Honolulu.",
        "一個星期天早上，戰艦並排停在港裡。這一次運輸艦也一起來了：拿下檀香山。",
        "一个星期天早上，战舰并排停在港里。这一次运输舰也一起来了：拿下檀香山。"),
    "scn_campaign_ww2_philippines_1941": ("1941 · The Philippines", "1941 · 菲律賓", "1941 · 菲律宾"),
    "scn_campaign_ww2_philippines_1941_desc": (
        "Land in the north, race for Manila, and expect them to fall back on Bataan. Both have to be taken.",
        "在北邊登陸，搶進馬尼拉，然後他們一定會退到巴丹。兩個地方都要拿下。",
        "在北边登陆，抢进马尼拉，然后他们一定会退到巴丹。两个地方都要拿下。"),
    "scn_campaign_ww2_coral_sea_axis": ("1942 · Coral Sea", "1942 · 珊瑚海", "1942 · 珊瑚海"),
    "scn_campaign_ww2_coral_sea_axis_desc": (
        "Two fleets that never see each other, fighting with aircraft alone. Win that, and Port Moresby and Guadalcanal are open.",
        "兩支從頭到尾看不見彼此的艦隊，只用飛機交戰。打贏了，莫士比港與瓜達康納爾就在眼前。",
        "两支从头到尾看不见彼此的舰队，只用飞机交战。打赢了，莫尔兹比港与瓜达尔卡纳尔就在眼前。"),
    "scn_campaign_ww2_nomonhan": ("1942 · The Enemy in the North", "1942 · 北方之敵", "1942 · 北方之敌"),
    "scn_campaign_ww2_nomonhan_desc": (
        "In 1939 the army was beaten on this steppe. It has come back with better tanks and a longer memory. Nomonhan, Tamsag, Bayan Tumen.",
        "1939 年，陸軍在這片草原上吃了敗仗。現在它帶著更好的戰車和很長的記性回來了。諾門罕、塔木察格、巴彥圖門。",
        "1939 年，陆军在这片草原上吃了败仗。现在它带着更好的坦克和很长的记性回来了。诺门罕、塔木察格、巴彦图门。"),
    "scn_campaign_ww2_west_coast": ("1943 · The West Coast", "1943 · 登陸西海岸", "1943 · 登陆西海岸"),
    "scn_campaign_ww2_west_coast_desc": (
        "Hawaii is behind you, Vancouver is yours, and California is a very long beach. Take San Francisco and Los Angeles.",
        "夏威夷已經在身後，溫哥華在你手上，而加利福尼亞是一片很長的海灘。拿下舊金山與洛杉磯。",
        "夏威夷已经在身后，温哥华在你手上，而加利福尼亚是一片很长的海滩。拿下旧金山与洛杉矶。"),
    "scn_campaign_ww2_high_castle": ("1946 · The High Castle", "1946 · 高堡", "1946 · 高堡"),
    "scn_campaign_ww2_high_castle_desc": (
        "You hold the Rockies; Germany and Italy have landed in the east. What is left of America has turned itself into a bunker. New York, Washington, Ottawa.",
        "你已經越過洛磯山，德國與義大利在東岸登陸。剩下的美國把自己變成了一座碉堡。紐約、華盛頓、渥太華。",
        "你已经越过落基山，德国与意大利在东岸登陆。剩下的美国把自己变成了一座碉堡。纽约、华盛顿、渥太华。"),
    "scn_campaign_ww2_pearl_allies": ("1941 · Day of Infamy", "1941 · 珍珠港守衛戰", "1941 · 珍珠港保卫战"),
    "scn_campaign_ww2_pearl_allies_desc": (
        "The radar saw them, and somebody said not to worry about it. Hold Honolulu to turn 16 with whatever still floats.",
        "雷達看見了，有人說不用擔心。用還浮著的東西把檀香山守到第 16 回合。",
        "雷达看见了，有人说不用担心。用还浮着的东西把檀香山守到第 16 回合。"),
    "scn_campaign_ww2_coral_sea": ("1942 · Holding the Coral Sea", "1942 · 堅守珊瑚海", "1942 · 坚守珊瑚海"),
    "scn_campaign_ww2_coral_sea_desc": (
        "Everything north of here has fallen. Keep Port Moresby and Townsville to turn 20, and Australia stays in the war.",
        "這裡以北已經全部失守。把莫士比港與湯斯維爾守到第 20 回合，澳洲就還在這場戰爭裡。",
        "这里以北已经全部失守。把莫尔兹比港与汤斯维尔守到第 20 回合，澳洲就还在这场战争里。"),
    "scn_campaign_cw_kinmen": ("1949 · Kinmen", "1949 · 金門", "1949 · 金门"),
    "scn_campaign_cw_kinmen_desc": (
        "Ten kilometres of water and one tide. Land, take Kinmen and Mount Taiwu, and do not count on the boats coming back.",
        "十公里的水，一次潮汐。登陸，拿下金門城與太武山，而且別指望船會回來。",
        "十公里的水，一次潮汐。登陆，拿下金门城与太武山，而且别指望船会回来。"),
    "scn_campaign_cw_korea": ("1950 · Across the 38th Parallel", "1950 · 越過三八線", "1950 · 越过三八线"),
    "scn_campaign_cw_korea_desc": (
        "Seoul is a day away and Busan is a month. The world will need a few weeks to make up its mind; be finished by then.",
        "離首爾一天，離釜山一個月。全世界要花幾個星期才能下定決心，你要在那之前打完。",
        "离首尔一天，离釜山一个月。全世界要花几个星期才能下定决心，你要在那之前打完。"),
    "scn_campaign_cw_berlin_wall": ("1961 · The Wall", "1961 · 柏林圍牆", "1961 · 柏林墙"),
    "scn_campaign_cw_berlin_wall_desc": (
        "The wire went up overnight. Nobody has fired yet, in the history you know. Take the three western sectors.",
        "鐵絲網一夜之間拉了起來。在你知道的歷史裡，誰都沒有開槍。拿下西邊的三個佔領區。",
        "铁丝网一夜之间拉了起来。在你知道的历史里，谁都没有开枪。拿下西边的三个占领区。"),
    "scn_campaign_cw_conquest_europe": ("1986 · Conquest of Europe", "1986 · 征服歐洲", "1986 · 征服欧洲"),
    "scn_campaign_cw_conquest_europe_desc": (
        "The Rhine has been reached and nobody has pressed the button. Paris, Brussels, and then a short stretch of water to London.",
        "萊茵河到了，也沒有人按下按鈕。巴黎、布魯塞爾，然後渡過一小段海到倫敦。",
        "莱茵河到了，也没有人按下按钮。巴黎、布鲁塞尔，然后渡过一小段海到伦敦。"),
    "scn_campaign_cw_red_empire": ("1987 · Red Empire", "1987 · 紅色帝國", "1987 · 红色帝国"),
    "scn_campaign_cw_red_empire_desc": (
        "The landing in Florida was the easy part. Drive north along the coast to Washington and New York, and watch the hills on your left.",
        "在佛羅里達登陸是簡單的部分。沿著海岸往北打到華盛頓與紐約，並且留意左手邊的山。",
        "在佛罗里达登陆是简单的部分。沿着海岸往北打到华盛顿与纽约，并且留意左手边的山。"),
    "scn_campaign_cw_kinmen_west": ("1949 · Guningtou", "1949 · 古寧頭", "1949 · 古宁头"),
    "scn_campaign_cw_kinmen_west_desc": (
        "They will come at night, at high tide, onto the beach at Guningtou. Hold Kinmen and Mount Taiwu to turn 16.",
        "他們會在夜裡、趁著滿潮，從古寧頭的海灘上來。把金門城與太武山守到第 16 回合。",
        "他们会在夜里、趁着满潮，从古宁头的海滩上来。把金门城与太武山守到第 16 回合。"),
    "scn_campaign_cw_korea_west": ("1950 · Inchon and After", "1950 · 仁川之後", "1950 · 仁川之后"),
    "scn_campaign_cw_korea_west_desc": (
        "A hook into their rear, Seoul, and then the road north. Go as far as Pyongyang. Someone on the far side of the Yalu is counting your steps.",
        "從背後勾進去一拳，打下首爾，然後是往北的路。一路到平壤。鴨綠江對岸有人在數你的腳步。",
        "从背后勾进去一拳，打下首尔，然后是往北的路。一路到平壤。鸭绿江对岸有人在数你的脚步。"),
    "scn_campaign_cw_berlin_wall_west": ("1961 · Island Berlin", "1961 · 孤島柏林", "1961 · 孤岛柏林"),
    "scn_campaign_cw_berlin_wall_west_desc": (
        "A city surrounded on every side, a hundred and eighty kilometres from help. Hold Charlottenburg and Tempelhof to turn 18.",
        "一座四面被圍的城，離救兵一百八十公里。把夏洛滕堡與滕珀爾霍夫守到第 18 回合。",
        "一座四面被围的城，离救兵一百八十公里。把夏洛滕堡与滕珀尔霍夫守到第 18 回合。"),
    "scn_campaign_cw_moscow": ("1986 · Moscow", "1986 · 攻破莫斯科", "1986 · 攻破莫斯科"),
    "scn_campaign_cw_moscow_desc": (
        "Napoleon took it and lost. Others saw the spires and turned back. You have more fuel than either.",
        "拿破崙打下來過，然後輸了。也有人看見了尖塔，然後掉頭。你的燃料比他們都多。",
        "拿破仑打下来过，然后输了。也有人看见了尖塔，然后掉头。你的燃料比他们都多。"),
    "scn_campaign_cw_antarctica": ("1987 · Seventy-Eight South", "1987 · 南緯七十八度", "1987 · 南纬七十八度"),
    "scn_campaign_cw_antarctica_desc": (
        "Moscow fell and the war did not end. The orders were coming from under the ice. Take the Pole, then Vostok.",
        "莫斯科陷落了，戰爭卻沒有結束。命令是從冰層底下發出來的。先拿下南極點，再拿下東方站。",
        "莫斯科陷落了，战争却没有结束。命令是从冰层底下发出来的。先拿下南极点，再拿下东方站。"),
    "scn_campaign_ash_middle_east": ("1993 · Black Flags", "1993 · 黑旗", "1993 · 黑旗"),
    "scn_campaign_ash_middle_east_desc": (
        "The Cold War is over, and an army with no country has taken everything from Suez to Kuwait in eleven days. France answers first. Damascus, then Baghdad.",
        "冷戰結束了，一支沒有國家的軍隊在十一天之內拿下了從蘇伊士到科威特的一切。最先回應的是法國。大馬士革，然後是巴格達。",
        "冷战结束了，一支没有国家的军队在十一天之内拿下了从苏伊士到科威特的一切。最先回应的是法国。大马士革，然后是巴格达。"),
    "scn_campaign_ash_europe": ("1994 · The Ash Line", "1994 · 灰燼防線", "1994 · 灰烬防线"),
    "scn_campaign_ash_europe_desc": (
        "The Legion holds the Elbe. Germany, France, Britain and the Soviet Union are on the same side for the first time in fifty years. Berlin, Prague, Warsaw.",
        "灰燼軍團守在易北河。德國、法國、英國與蘇聯，五十年來第一次站在同一邊。柏林、布拉格、華沙。",
        "灰烬军团守在易北河。德国、法国、英国与苏联，五十年来第一次站在同一边。柏林、布拉格、华沙。"),
    "scn_campaign_ash_moscow": ("1994 · Not One Step", "1994 · 莫斯科不退", "1994 · 莫斯科不退"),
    "scn_campaign_ash_moscow_desc": (
        "They burned Smolensk and kept walking. Hold Moscow to turn 22. Help is coming from a direction nobody expected.",
        "他們燒了斯摩棱斯克，然後繼續走。把莫斯科守到第 22 回合。救兵會從一個誰也沒想到的方向來。",
        "他们烧了斯摩棱斯克，然后继续走。把莫斯科守到第 22 回合。救兵会从一个谁也没想到的方向来。"),
    "scn_campaign_ash_siberia": ("1995 · The Long Railway", "1995 · 漫長的鐵路", "1995 · 漫长的铁路"),
    "scn_campaign_ash_siberia_desc": (
        "The Legion went east and dug in where the map is empty. Clear Chita, Tynda and Yakutsk, and find out what they are digging for.",
        "軍團往東走，在地圖空白的地方紮了根。肅清赤塔、滕達與雅庫茨克，並且查出他們在挖什麼。",
        "军团往东走，在地图空白的地方扎了根。肃清赤塔、滕达与雅库茨克，并且查出他们在挖什么。"),
    "scn_campaign_ash_california": ("1995 · California Burning", "1995 · 燃燒的加州", "1995 · 燃烧的加州"),
    "scn_campaign_ash_california_desc": (
        "They came up from the sea in submarines that were scrapped ten years ago, on paper. Take back San Francisco and Los Angeles.",
        "他們從海裡上來，坐的是十年前就報廢的潛艦 —— 至少文件上是這麼寫的。奪回舊金山與洛杉磯。",
        "他们从海里上来，坐的是十年前就报废的潜舰 —— 至少文档上是这么写的。夺回旧金山与洛杉矶。"),
    "scn_campaign_ash_greenland": ("1996 · Under the Ice", "1996 · 冰層之下", "1996 · 冰层之下"),
    "scn_campaign_ash_greenland_desc": (
        "The submarines refuel somewhere with no harbour and no lights. Take Nuuk and Thule, and look under the ice cap.",
        "那些潛艦在一個沒有港口、沒有燈光的地方補給。拿下努克與圖勒，然後看看冰蓋底下。",
        "那些潜舰在一个没有港口、没有灯光的地方补给。拿下努克与图勒，然后看看冰盖底下。"),
    "scn_campaign_ash_south_america": ("1996 · The Nest", "1996 · 老巢", "1996 · 老巢"),
    "scn_campaign_ash_south_america_desc": (
        "Every road leads back to the river. Bogota, Caracas, and in the middle of the forest, Manaus. Their commander is said to like opera.",
        "每一條路最後都通往那條河。波哥大、卡拉卡斯，還有森林正中央的瑪瑙斯。聽說他們的指揮官喜歡歌劇。",
        "每一条路最后都通往那条河。波哥大、加拉加斯，还有森林正中央的马瑙斯。听说他们的指挥官喜欢歌剧。"),
    "scn_campaign_ash_antarctica": ("1997 · Where It Began", "1997 · 一切開始的地方", "1997 · 一切开始的地方"),
    "scn_campaign_ash_antarctica_desc": (
        "We sealed that base ourselves ten years ago. Somebody opened it from the inside. Pole and Vostok, with the Soviets beside us this time.",
        "那座基地是我們十年前親手封起來的。有人從裡面把它打開了。南極點與東方站，這一次蘇聯跟我們並肩。",
        "那座基地是我们十年前亲手封起来的。有人从里面把它打开了。南极点与东方站，这一次苏联跟我们并肩。"),
    "scn_campaign_ww2_downfall": ("1945 · Downfall", "1945 · 登陸日本", "1945 · 登陆日本"),
    "scn_campaign_ww2_downfall_desc": (
        "The last island chain. Kagoshima first, then Tokyo, and Sapporo before somebody else gets there. Four thousand ships are behind you, a burning country is in front of you, and there is a sealed envelope from New Mexico.",
        "最後一串島嶼。先拿下鹿兒島，再打進東京，還有札幌 —— 要趕在別人之前。你背後有四千艘船，前面是一個把自己燒光的國家，手上還有一封新墨西哥州來的密函。",
        "最后一串岛屿。先拿下鹿儿岛，再打进东京，还有札幌 —— 要赶在别人之前。你背后有四千艘船，前面是一个把自己烧光的国家，手上还有一封新墨西哥州来的密函。"),
    "story_poland_bzura_title": ("Counterattack on the Bzura", "布楚拉河反擊", "布祖拉河反击"),
    "story_poland_bzura": (
        "The Polish armies you drove past have turned round and hit your flank. For two days it is their war.",
        "你甩在身後的波蘭部隊掉過頭來，打在你的側翼上。有兩天的時間，這場仗是他們的。",
        "你甩在身后的波兰部队掉过头来，打在你的侧翼上。有两天的时间，这场仗是他们的。"),
    "story_poland_soviet_title": ("The Eastern Border", "東邊的國境", "东边的国境"),
    "story_poland_soviet": (
        "Soviet columns have crossed the Polish border. Moscow says it is protecting the population. The pact had a page nobody published.",
        "蘇聯的縱隊越過了波蘭國境。莫斯科說是為了保護當地居民。那份條約裡，有一頁沒有公布。",
        "苏联的纵队越过了波兰国境。莫斯科说是为了保护当地居民。那份条约里，有一页没有公布。"),
    "story_poland_warsaw_title": ("Radio Warsaw", "華沙電臺", "华沙电台"),
    "story_poland_warsaw": (
        "The station played Chopin between the bulletins for three weeks. This morning there is only static.",
        "三個星期以來，電臺在戰報之間播放蕭邦。今天早上只剩下雜訊。",
        "三个星期以来，电台在战报之间播放萧邦。今天早上只剩下杂讯。"),
    "story_poland_promise_title": ("London and Paris", "倫敦與巴黎", "伦敦与巴黎"),
    "story_poland_promise": (
        "Britain and France have declared war on Germany. In Warsaw the crowds sing outside the embassies. Nobody has asked yet when they are coming.",
        "英國與法國對德國宣戰了。華沙的人群在大使館外面唱歌。還沒有人問他們什麼時候會到。",
        "英国与法国对德国宣战了。华沙的人群在大使馆外面唱歌。还没有人问他们什么时候会到。"),
    "story_france_sedan_title": ("The Front Is Broken at Sedan", "色當被突破了", "色当被突破了"),
    "story_france_sedan": (
        "\"We have been defeated. We are beaten; we have lost the battle.\" The premier is on the telephone to London, five days in. The hills that no army could cross have let the armour through, and the whole line knows it.",
        "「我們被打敗了。我們輸了，這一仗輸了。」開戰才五天，總理在打給倫敦的電話裡這樣說。號稱誰都過不去的山地讓裝甲過去了，而整條戰線都知道了。",
        "「我们被打败了。我们输了，这一仗输了。」开战才五天，总理在打给伦敦的电话里这样说。号称谁都过不去的山地让装甲过去了，而整条战线都知道了。"),
    "story_france_guderian_title": ("A Fist, Not Fingers", "用拳頭，不要用手指", "用拳头，不要用手指"),
    "story_france_guderian": (
        "\"Hit them with the fist, not with spread fingers! Everything we have goes through one place. The fuel lasts to the Channel, and nobody is to stop and ask me whether he may go on.\"",
        "「要用拳頭打，不要張開手指去戳！所有的東西都從同一個地方過去。燃料夠開到海峽，誰都不准停下來問我能不能再往前。」",
        "「要用拳头打，不要张开手指去戳！所有的东西都从同一个地方过去。燃料够开到海峡，谁都不准停下来问我能不能再往前。」"),
    "story_france_weygand_title": ("A New Line", "新的防線", "新的防线"),
    "story_france_weygand": (
        "A new commander, a new line, and an armoured division led by a very tall colonel who has been asking for one for years.",
        "新的總司令、新的防線，還有一個裝甲師 —— 帶隊的是一位個子很高的上校，這種部隊他要求了好幾年。",
        "新的总司令、新的防线，还有一个装甲师 —— 带队的是一位个子很高的上校，这种部队他要求了好几年。"),
    "story_france_dynamo_title": ("The Beach at Dunkirk", "敦克爾克的海灘", "敦刻尔克的海滩"),
    "story_france_dynamo": (
        "The port is yours and the beach is empty. They left the trucks, the guns and the tea. They took the men.",
        "港口是你的了，海灘上空無一人。他們留下了卡車、大砲和茶葉，把人帶走了。",
        "港口是你的了，海滩上空无一人。他们留下了卡车、大炮和茶叶，把人带走了。"),
    "story_france_italy_title": ("A Speech from a Balcony", "陽臺上的演說", "阳台上的演说"),
    "story_france_italy": (
        "Italy has entered the war. The plan is to be present when the bill is divided.",
        "義大利參戰了。計畫是在分帳的時候人要在場。",
        "意大利参战了。计划是在分帐的时候人要在场。"),
    "story_france_reynaud_title": ("The Taxis", "計程車", "出租车"),
    "story_france_reynaud": (
        "In 1914 the taxis of Paris carried a brigade to the front. The drivers' sons have turned up at the barracks with the same cars.",
        "1914 年，巴黎的計程車載了一個旅上前線。司機的兒子們開著同一批車，到兵營報到了。",
        "1914 年，巴黎的出租车载了一个旅上前线。司机的儿子们开着同一批车，到兵营报到了。"),
    "story_desert_alamein_title": ("Ash Wednesday", "灰燼星期三", "灰烬星期三"),
    "story_desert_alamein": (
        "El Alamein has fallen. In Cairo the embassies are burning their files, and half-burnt secrets drift over the street vendors, who use them to wrap peanuts.",
        "阿拉曼陷落了。開羅的使館在燒檔案，燒了一半的機密飄到街上，小販撿來包花生。",
        "阿拉曼陷落了。开罗的使馆在烧文件，烧了一半的机密飘到街上，小贩捡来包花生。"),
    "story_desert_rommel_title": ("The Fox", "沙漠之狐", "沙漠之狐"),
    "story_desert_rommel": (
        "\"In the desert, ground is worth nothing. Fuel is worth something, and so is an hour. Go round them. If you get lost, drive towards the gunfire, and you will find me there.\"",
        "「在沙漠裡，土地一文不值，值錢的是燃料，還有時間。從旁邊繞過去。要是迷路了，就往有砲聲的地方開，我會在那裡。」",
        "「在沙漠里，土地一文不值，值钱的是燃料，还有时间。从旁边绕过去。要是迷路了，就往有炮声的地方开，我会在那里。」"),
    "story_desert_fuel_title": ("The Tanker", "油輪", "油轮"),
    "story_desert_fuel": (
        "The tanker went down in sight of Tobruk harbour. There goes next week's fuel.",
        "油輪在看得見托卜魯克港的地方沉了。下個星期的燃料就這樣沒了。",
        "油轮在看得见托布鲁克港的地方沉了。下个星期的燃料就这样没了。"),
    "story_desert_torch_title": ("Torch", "火炬行動", "火炬行动"),
    "story_desert_torch": (
        "American troops are ashore in French North Africa and coming east. The desert just got a second front.",
        "美軍在法屬北非上岸了，正在往東來。沙漠多了一條戰線。",
        "美军在法属北非上岸了，正在往东来。沙漠多了一条战线。"),
    "story_desert_montgomery_title": ("The New General", "新來的將軍", "新来的将军"),
    "story_desert_montgomery": (
        "\"Here we will stand and fight. There will be no further withdrawal. I have ordered all the plans for one to be burnt. If we cannot stay here alive, then let us stay here dead.\"",
        "「我們就在這裡站住，就在這裡打。不會再撤退了，撤退的計畫我已經下令全部燒掉。要是不能活著留在這裡，那就死了也留在這裡。」",
        "「我们就在这里站住，就在这里打。不会再撤退了，撤退的计划我已经下令全部烧掉。要是不能活着留在这里，那就死了也留在这里。」"),
    "story_desert_won_title": ("The Road Bends North", "路往北彎", "路往北弯"),
    "story_desert_won": (
        "The canal is closed to the enemy and the oil lies open beyond it. In Berlin a hand moves across the map, away from the sand, and stops on the Bug river.",
        "運河對敵人關上了，再過去就是石油。柏林那邊，一隻手在地圖上離開了沙漠，停在布格河上。",
        "运河对敌人关上了，再过去就是石油。柏林那边，一只手在地图上离开了沙漠，停在布格河上。"),
    "story_east_citadel_title": ("Citadel", "堡壘行動", "堡垒行动"),
    "story_east_citadel": (
        "New tanks, new guns, and a plan so late that everyone on your side has read it.",
        "新的戰車、新的砲，還有一個拖得太久的計畫 —— 久到你這邊人人都讀過了。",
        "新的坦克、新的炮，还有一个拖得太久的计划 —— 久到你这边人人都读过了。"),
    "story_east_romania_title": ("The King's Coup", "國王的政變", "国王的政变"),
    "story_east_romania": (
        "In Bucharest the young king has had the marshal arrested and locked in a vault with the stamp collection. Romania is now on your side.",
        "在布加勒斯特，年輕的國王下令逮捕了元帥，把他鎖進放集郵冊的保險庫裡。羅馬尼亞現在站在你這邊。",
        "在布加勒斯特，年轻的国王下令逮捕了元帅，把他锁进放集邮册的保险库里。罗马尼亚现在站在你这边。"),
    "story_seas_pow_title": ("Force Z", "Z 艦隊", "Z 舰队"),
    "story_seas_pow": (
        "The unsinkable flagship is at the bottom of the sea, sunk by aircraft alone. The telephone rings by the Prime Minister's bed. \"In all the war,\" he says, \"I never received a more direct shock.\"",
        "號稱不沉的旗艦躺在海底，擊沉它的只有飛機。首相床邊的電話響了。「整場戰爭裡，」他說，「我從來沒有受過這麼直接的打擊。」",
        "号称不沉的旗舰躺在海底，击沉它的只有飞机。首相床边的电话响了。「整场战争里，」他说，「我从来没有受过这么直接的打击。」"),
    "story_seas_bicycle_title": ("Bicycles", "腳踏車", "自行车"),
    "story_seas_bicycle": (
        "They do not need trucks. Two divisions are coming down the peninsula on bicycles, and when the tyres burst they ride on the rims.",
        "他們不需要卡車。兩個師騎著腳踏車沿半島南下，輪胎爆了就用鋼圈繼續騎。",
        "他们不需要卡车。两个师骑着自行车沿半岛南下，轮胎爆了就用钢圈继续骑。"),
    "story_seas_oil_title": ("The Oil Fields", "油田", "油田"),
    "story_seas_oil": (
        "Paratroops reached the refinery before the demolition crews had finished. This is what the whole war was about.",
        "爆破隊還沒弄完，傘兵就到了煉油廠。這整場戰爭，為的就是這個。",
        "爆破队还没弄完，伞兵就到了炼油厂。这整场战争，为的就是这个。"),
    "story_seas_guns_title": ("The Guns Do Turn", "砲口轉得過來", "炮口转得过来"),
    "story_seas_guns": (
        "Contrary to the legend, the big guns of Singapore can fire inland. What they were short of was the right ammunition. Somebody has found some.",
        "跟傳說不一樣，新加坡的大砲其實可以朝內陸打，缺的是合用的砲彈。有人找到了一批。",
        "跟传说不一样，新加坡的大炮其实可以朝内陆打，缺的是合用的炮弹。有人找到了一批。"),
    "story_seas_won_title": ("Yes or No?", "要，還是不要？", "要，还是不要？"),
    "story_seas_won": (
        "\"I want to hear yes or no. Do you surrender, or not?\" He bangs the table. What he does not mention is that his guns have ammunition for three more days, and that the garrison outnumbers him.",
        "「我只要聽你說，要，還是不要！投降，還是不投降？」他拍著桌子。他沒有說出口的是，他的砲彈只夠再打三天，而守軍的人數比他還多。",
        "「我只要听你说，要，还是不要！投降，还是不投降？」他拍着桌子。他没有说出口的是，他的炮弹只够再打三天，而守军的人数比他还多。"),
    "story_phil_returned_title": ("I Have Returned", "我回來了", "我回来了"),
    "story_phil_returned": (
        "\"People of the Philippines: I have returned.\" He waded ashore to say it, and then did it again for the cameras. Two and a half years late, he has kept his word.",
        "「菲律賓的人民們，我回來了！」他涉水上岸說了這句話，然後為了攝影機又走了一次。遲了兩年半，他說到做到。",
        "「菲律宾的人民们，我回来了！」他涉水上岸说了这句话，然后为了摄影机又走了一次。迟了两年半，他说到做到。"),
    "story_phil_yamato_title": ("The Biggest Ship in the World", "世界上最大的船", "世界上最大的船"),
    "story_phil_yamato": (
        "She has never fired her main guns at another ship. She is coming through the strait tonight.",
        "她的主砲從來沒有對另一艘船開過火。今天晚上她要穿過海峽。",
        "她的主炮从来没有对另一艘船开过火。今天晚上她要穿过海峡。"),
    "story_suez_blocked_title": ("Forty Ships", "四十艘船", "四十艘船"),
    "story_suez_blocked": (
        "Egypt has sunk forty ships in the canal. Whoever wins this war, nobody is sailing through it.",
        "埃及在運河裡鑿沉了四十艘船。不管這場仗誰贏，都沒有人開得過去了。",
        "埃及在运河里凿沉了四十艘船。不管这场仗谁赢，都没有人开得过去了。"),
    "story_suez_superpowers_title": ("A Telephone Call", "一通電話", "一通电话"),
    "story_suez_superpowers": (
        "Washington and Moscow agree on something for once: this has to stop. The franc is falling faster than the bombs.",
        "華盛頓與莫斯科難得意見一致：到此為止。法郎掉得比炸彈還快。",
        "华盛顿与莫斯科难得意见一致：到此为止。法郎掉得比炸弹还快。"),
    "story_indo_trail_title": ("The Trail", "小徑", "小径"),
    "story_indo_trail": (
        "It is not one road but sixteen thousand kilometres of them. For every bridge that is bombed there are two under water, where the aircraft cannot see them.",
        "那不是一條路，是一萬六千公里的路。每炸掉一座橋，就有兩座藏在水面底下，飛機看不見。",
        "那不是一条路，是一万六千公里的路。每炸掉一座桥，就有两座藏在水面底下，飞机看不见。"),
    "story_indo_tet_title": ("The New Year Offensive", "春節攻勢", "春节攻势"),
    "story_indo_tet": (
        "The firecrackers started at midnight. By one o'clock everybody understood that they were not firecrackers.",
        "半夜響起了鞭炮。到了一點鐘，大家才明白那不是鞭炮。",
        "半夜响起了鞭炮。到了一点钟，大家才明白那不是鞭炮。"),
    "story_fulda_alarm_title": ("A False Alarm", "假警報", "假警报"),
    "story_fulda_alarm": (
        "The screen south of Moscow shows five missiles coming in. The duty officer looks at it for a long time, and reports a malfunction. He is right. Nobody will thank him for years.",
        "莫斯科南邊的螢幕上顯示有五枚飛彈正在飛來。值班軍官看了很久，然後回報系統故障。他是對的。要過很多年才會有人謝謝他。",
        "莫斯科南边的屏幕上显示有五枚飞弹正在飞来。值班军官看了很久，然后回报系统故障。他是对的。要过很多年才会有人谢谢他。"),
    "story_fulda_solidarity_title": ("Solidarity", "團結", "团结"),
    "story_fulda_solidarity": (
        "With Berlin gone, the shipyards of Gdansk have stopped work and the army has gone home. Poland is out of the war.",
        "柏林一丟，格但斯克的造船廠就停工了，軍隊也回家了。波蘭退出戰爭。",
        "柏林一丢，格但斯克的造船厂就停工了，军队也回家了。波兰退出战争。"),
    "story_fulda_second_title": ("The Second Echelon", "第二梯隊", "第二梯队"),
    "story_fulda_second": (
        "That was the first wave. The second is unloading at Poznan.",
        "剛才那是第一波。第二波正在波茲南卸車。",
        "刚才那是第一波。第二波正在波兹南卸车。"),
    "story_fulda_reforger_title": ("Reforger", "重返德國", "重返德国"),
    "story_fulda_reforger": (
        "The tanks were already in Germany, greased and parked in rows. Only the crews had to be flown over, and they have just landed.",
        "戰車本來就在德國，上好了油，一排排停著。只有乘員要搭飛機過來，而他們剛剛落地了。",
        "坦克本来就在德国，上好了油，一排排停着。只有乘员要搭飞机过来，而他们刚刚落地了。"),
    "story_barb_dawn_title": ("Quarter Past Three", "三點十五分", "三点十五分"),
    "story_barb_dawn": (
        "The last grain train crossed the bridge heading west an hour ago. Then the horizon lit up from the Baltic to the Black Sea. Their aircraft are still parked wing to wing.",
        "一小時前，最後一列運糧火車還往西開過了橋。然後，從波羅的海到黑海，整條地平線亮了起來。他們的飛機還翼尖挨著翼尖停在機場上。",
        "一小时前，最后一列运粮火车还往西开过了桥。然后，从波罗的海到黑海，整条地平线亮了起来。他们的飞机还翼尖挨着翼尖停在机场上。"),
    "story_barb_minsk_title": ("The Pocket", "口袋", "口袋"),
    "story_barb_minsk": (
        "The pincers have met beyond Minsk. Inside are more men than you have trucks to carry them.",
        "兩隻鉗子在明斯克另一邊會合了。口袋裡的人，比你能載的卡車還多。",
        "两只钳子在明斯克另一边会合了。口袋里的人，比你能载的卡车还多。"),
    "story_barb_t34_title": ("Something New", "新東西", "新东西"),
    "story_barb_t34": (
        "\"Our shells bounced off.\" The report from the anti-tank battery is one line long, and it has been sent three times.",
        "「我們的砲彈彈開了。」反坦克連的報告只有一行，而且發了三次。",
        "「我们的炮弹弹开了。」反坦克连的报告只有一行，而且发了三次。"),
    "story_barb_mud_title": ("Rasputitsa", "泥濘季節", "泥泞季节"),
    "story_barb_mud": (
        "It has rained for four days. The road is where the trucks are sinking.",
        "下了四天的雨。卡車陷下去的地方，就是路。",
        "下了四天的雨。卡车陷下去的地方，就是路。"),
    "story_len_finland_title": ("Finland Marches", "芬蘭出兵", "芬兰出兵"),
    "story_len_finland": (
        "Finland wants back what it lost last winter, and says it will stop when it gets there.",
        "芬蘭要拿回去年冬天失去的東西，並且說拿回來就停。",
        "芬兰要拿回去年冬天失去的东西，并且说拿回来就停。"),
    "story_len_aurora_title": ("The Aurora's Guns", "阿芙樂爾號的砲", "阿芙乐尔号的炮"),
    "story_len_aurora": (
        "The cruiser that fired the signal for the revolution has given up her guns. They are dug in on the heights outside the city.",
        "當年為革命打響信號的那艘巡洋艦，把砲拆了下來，架在城外的高地上。",
        "当年为革命打响信号的那艘巡洋舰，把炮拆了下来，架在城外的高地上。"),
    "story_len_ring_title": ("The Ring Closes", "包圍圈", "包围圈"),
    "story_len_ring": (
        "Shlisselburg is gone and the last railway with it. There is bread for thirty-five days.",
        "施呂瑟爾堡丟了，最後一條鐵路也跟著丟了。麵包還夠三十五天。",
        "施吕瑟尔堡丢了，最后一条铁路也跟着丢了。面包还够三十五天。"),
    "story_len_road_title": ("The Road of Life", "生命之路", "生命之路"),
    "story_len_road": (
        "The lake has frozen. Trucks are crossing it with their doors open, so that the drivers can jump.",
        "湖面結冰了。卡車開著車門過湖，好讓司機來得及跳車。",
        "湖面结冰了。卡车开着车门过湖，好让司机来得及跳车。"),
    "story_stal_house_title": ("The House on the Square", "廣場上的那棟樓", "广场上的那栋楼"),
    "story_stal_house": (
        "Two dozen men are holding one apartment block. On the staff maps it is marked as a fortress.",
        "二十幾個人守著一棟公寓。在參謀的地圖上，它被標成一座要塞。",
        "二十几个人守着一栋公寓。在参谋的地图上，它被标成一座要塞。"),
    "story_stal_chuikov_title": ("No Land Beyond the Volga", "伏爾加河對岸沒有土地", "伏尔加河对岸没有土地"),
    "story_stal_chuikov": (
        "\"Tell the men there is no land for us beyond the Volga. And move the trenches closer, as close as you can throw a grenade. Their aircraft will not dare to bomb us there.\"",
        "「告訴弟兄們，對我們來說，伏爾加河對岸沒有土地了。還有，把戰壕往前挖，挖到手榴彈丟得到的地方。貼得那麼近，他們的飛機就不敢炸。」",
        "「告诉弟兄们，对我们来说，伏尔加河对岸没有土地了。还有，把战壕往前挖，挖到手榴弹丢得到的地方。贴得那么近，他们的飞机就不敢炸。」"),
    "story_stal_uranus_title": ("Uranus", "天王星", "天王星"),
    "story_stal_uranus": (
        "The attack did not come at the city. It came through the fog on both sides of it, where the Romanians were.",
        "攻擊沒有打在城裡，而是穿過大霧，打在城的兩側 —— 羅馬尼亞人守的地方。",
        "攻击没有打在城里，而是穿过大雾，打在城的两侧 —— 罗马尼亚人守的地方。"),
    "story_stal_airlift_title": ("Three Hundred Tons a Day", "每天三百噸", "每天三百吨"),
    "story_stal_airlift": (
        "The air force has promised to supply everything by air. It delivered a third of it, including a crate of pepper.",
        "空軍保證一切都可以空運。實際送到的只有三分之一，裡面還有一箱胡椒。",
        "空军保证一切都可以空运。实际送到的只有三分之一，里面还有一箱胡椒。"),
    "story_stal_storm_title": ("Winter Storm", "冬季風暴", "冬季风暴"),
    "story_stal_storm": (
        "A relief force has set out from Kotelnikovo. In our history it was stopped forty-eight kilometres short.",
        "救援部隊從科捷利尼科沃出發了。在我們的歷史裡，它停在離目標四十八公里的地方。",
        "救援部队从科捷利尼科沃出发了。在我们的历史里，它停在离目标四十八公里的地方。"),
    "story_stal_won_title": ("From Here On, Fiction", "從這裡開始是虛構的", "从这里开始是虚构的"),
    "story_stal_won": (
        "The city is taken and the ring never closed. No history book covers what happens next. The armies turn north.",
        "城打下來了，包圍圈始終沒有合上。接下來的事，沒有一本歷史書寫過。大軍轉向北方。",
        "城打下来了，包围圈始终没有合上。接下来的事，没有一本历史书写过。大军转向北方。"),
    "story_mos_workers_title": ("The Workers' Battalions", "工人營", "工人营"),
    "story_mos_workers": (
        "Moscow's factories have closed for the day. The workers have been given a rifle each, or at least one between two.",
        "莫斯科的工廠今天停工。工人每人領到一支步槍，或者至少兩個人一支。",
        "莫斯科的工厂今天停工。工人每人领到一支步枪，或者至少两个人一支。"),
    "story_mos_kremlin_title": ("The Golden Light", "金光", "金光"),
    "story_mos_kremlin": (
        "The field marshal stands at the scissor telescope for a long time. \"I can see it,\" he says. \"The sun is on the domes. I can see the golden light of the Kremlin.\" He does not say how far away it is.",
        "元帥在剪形鏡前面站了很久。「我看到了，」他說，「太陽照在圓頂上。我已經看到了克里姆林宮的金光！」他沒有說那裡還有多遠。",
        "元帅在剪形镜前面站了很久。「我看到了，」他说，「太阳照在圆顶上。我已经看到了克里姆林宫的金光！」他没有说那里还有多远。"),
    "story_mos_zhukov_title": ("Behind Us Is Moscow", "背後就是莫斯科", "背后就是莫斯科"),
    "story_mos_zhukov": (
        "\"Can we hold Moscow? Speak honestly, as a Communist.\" The answer on the line comes without a pause: \"We will hold it. But I need two more armies, and two hundred tanks.\"",
        "「我們守得住莫斯科嗎？你老實說。」電話另一頭毫不遲疑地回答：「一定守得住。但是我至少還要兩個集團軍，還有兩百輛戰車。」",
        "「我们守得住莫斯科吗？你老实说。」电话另一头毫不迟疑地回答：「一定守得住。但是我至少还要两个集团军，还有两百辆坦克。」"),
    "story_mos_siberia_title": ("The Siberians", "西伯利亞師", "西伯利亚师"),
    "story_mos_siberia": (
        "A spy in Tokyo has reported that Japan will go south. The divisions from the Far East are getting off the trains, in white coats.",
        "東京的一個間諜回報，日本會往南打。遠東的部隊正在下火車，穿著白色的大衣。",
        "东京的一个间谍回报，日本会往南打。远东的部队正在下火车，穿著白色的大衣。"),
    "story_mos_winter_title": ("General Winter", "冬將軍", "冬将军"),
    "story_mos_winter": (
        "Minus thirty. The oil has gone solid, and the sentries are lighting fires under the tanks.",
        "零下三十度。機油凍成固體，哨兵在戰車底下生火。",
        "零下三十度。机油冻成固体，哨兵在坦克底下生火。"),
    "story_mos_parade_title": ("The Parade", "閱兵", "阅兵"),
    "story_mos_parade": (
        "They held the parade anyway. The columns crossed Red Square in the snow and marched straight on to the front.",
        "閱兵照常舉行。縱隊在雪裡走過紅場，然後直接走上前線。",
        "阅兵照常举行。纵队在雪里走过红场，然后直接走上前线。"),
    "story_mos_won_title": ("The Bells", "鐘聲", "钟声"),
    "story_mos_won": (
        "The spires are yours and the offices are empty. The government moved to the Volga weeks ago, and it is still broadcasting. A city is not a country.",
        "尖塔是你的了，辦公室是空的。政府幾個星期前就搬到了伏爾加河，而且還在廣播。一座城不等於一個國家。",
        "尖塔是你的了，办公室是空的。政府几个星期前就搬到了伏尔加河，而且还在广播。一座城不等于一个国家。"),
    "story_sea_eagle_title": ("Eagle Day", "鷹日", "鹰日"),
    "story_sea_eagle": (
        "Every airfield from Brittany to Holland has launched at once. The radar masts on the far shore are still standing, but the huts below them are not.",
        "從布列塔尼到荷蘭，所有機場同時起飛。對岸的雷達天線還站著，底下的機房已經沒了。",
        "从布列塔尼到荷兰，所有机场同时起飞。对岸的雷达天线还站着，底下的机房已经没了。"),
    "story_sea_churchill_title": ("On the Beaches", "在海灘上", "在海滩上"),
    "story_sea_churchill": (
        "\"We shall fight on the beaches, we shall fight on the landing grounds, we shall fight in the fields and in the streets. We shall never surrender.\" Then he puts his hand over the microphone: \"And we will hit them with beer bottles, because that is all we have got.\"",
        "「我們將在海灘上作戰，在登陸場上作戰，在田野和街頭作戰。我們絕不投降。」然後他用手摀住麥克風：「而且要拿啤酒瓶砸他們，因為我們只剩那個了。」",
        "「我们将在海滩上作战，在登陆场上作战，在田野和街头作战。我们绝不投降。」然后他用手摀住麦克风：「而且要拿啤酒瓶砸他们，因为我们只剩那个了。」"),
    "story_sea_fleet_title": ("The Home Fleet", "本土艦隊", "本土舰队"),
    "story_sea_fleet": (
        "They had been saving the big ships in Scotland for exactly this. They are saving nothing now.",
        "他們把大艦留在蘇格蘭，為的就是這一刻。現在什麼都不留了。",
        "他们把大舰留在苏格兰，为的就是这一刻。现在什么都不留了。"),
    "story_sea_beach_title": ("Dover", "多佛", "多佛"),
    "story_sea_beach": (
        "For the first time since 1066, it has worked. Every signpost in Kent has been taken down, and old men with shotguns are walking towards London.",
        "1066 年以來頭一次有人成功。肯特郡的路標全被拆了，拿著獵槍的老人正往倫敦走。",
        "1066 年以来头一次有人成功。肯特郡的路标全被拆了，拿着猎枪的老人正往伦敦走。"),
    "story_sea_won_title": ("The Ship to Canada", "開往加拿大的船", "开往加拿大的船"),
    "story_sea_won": (
        "The King would not go, until he was carried aboard. The government will sit in Ottawa. The war has moved to the other side of the ocean.",
        "國王不肯走，最後是被抬上船的。政府會在渥太華辦公。戰爭搬到了大洋的另一邊。",
        "国王不肯走，最后是被擡上船的。政府会在渥太华办公。战争搬到了大洋的另一边。"),
    "story_dun_boats_title": ("The Little Ships", "小船", "小船"),
    "story_dun_boats": (
        "Ferries, fishing boats, a fire-float from the Thames, and a stockbroker in his yacht. None of them was ordered to come.",
        "渡輪、漁船、泰晤士河的消防船，還有一個開著自己遊艇的股票經紀人。沒有一個是奉命來的。",
        "渡轮、渔船、泰晤士河的消防船，还有一个开着自己游艇的股票经纪人。没有一个是奉命来的。"),
    "story_dun_halt_title": ("The Halt Order", "停止前進", "停止前进"),
    "story_dun_halt": (
        "The tanks have stopped fifteen kilometres away, and nobody here can think why. Do not waste it.",
        "戰車停在十五公里外，這裡沒有人想得出原因。別浪費了。",
        "坦克停在十五公里外，这里没有人想得出原因。别浪费了。"),
    "story_dun_lille_title": ("The Honours of War", "軍人的榮譽", "军人的荣誉"),
    "story_dun_lille": (
        "The French at Lille held out for four days against seven divisions. The Germans let them march out with their rifles.",
        "里爾的法軍面對七個師撐了四天。德軍讓他們扛著步槍列隊走出來。",
        "里尔的法军面对七个师撑了四天。德军让他们扛着步枪列队走出来。"),
    "story_dun_belgium_title": ("The Left Flank Is Gone", "左翼沒了", "左翼没了"),
    "story_dun_belgium": (
        "The Belgians have laid down their arms. There are thirty kilometres of nothing between you and the enemy.",
        "比利時人放下了武器。你跟敵人之間，有三十公里什麼都沒有。",
        "比利时人放下了武器。你跟敌人之间，有三十公里什么都没有。"),
    "story_dun_won_title": ("A Tall General in London", "倫敦的高個子將軍", "伦敦的高个子将军"),
    "story_dun_won": (
        "Three hundred and thirty-eight thousand men are home. One French general landed with two suitcases and asked for a microphone. \"Whatever happens, the flame of French resistance must not and shall not go out.\"",
        "三十三萬八千人回家了。一位法國將軍提著兩只皮箱落地，開口就要一支麥克風。「無論發生什麼事，法國抵抗的火焰不可以熄滅，也絕不會熄滅。」",
        "三十三万八千人回家了。一位法国将军提着两只皮箱落地，开口就要一支麦克风。「无论发生什么事，法国抵抗的火焰不可以熄灭，也绝不会熄灭。」"),
    "story_lon_blitz_title": ("The Blitz", "倫敦大轟炸", "伦敦大轰炸"),
    "story_lon_blitz": (
        "They came at tea time and stayed until morning. The shop on the corner has lost its front wall and put up a sign: More open than usual.",
        "他們在下午茶時間來，待到天亮。街角的店少了一面牆，掛出一塊牌子：比平常更開放。",
        "他们在下午茶时间来，待到天亮。街角的店少了一面墙，挂出一块牌子：比平常更开放。"),
    "story_lon_radar_title": ("Carrots", "胡蘿蔔", "胡萝卜"),
    "story_lon_radar": (
        "The papers say our night pilots see so well because they eat carrots. Please keep eating carrots. Please do not mention the masts.",
        "報紙說我們的夜間飛行員視力好，是因為吃胡蘿蔔。請繼續吃胡蘿蔔。請不要提那些天線。",
        "报纸说我们的夜间飞行员视力好，是因为吃胡萝卜。请继续吃胡萝卜。请不要提那些天线。"),
    "story_lon_landing_title": ("The Barges", "駁船", "驳船"),
    "story_lon_landing": (
        "Church bells, all along the south coast. That was the agreed signal. They are ashore.",
        "南部海岸的教堂鐘聲全響了。那是約好的信號。他們上岸了。",
        "南部海岸的教堂钟声全响了。那是约好的信号。他们上岸了。"),
    "story_lon_east_title": ("And in the East", "東邊也來了", "东边也来了"),
    "story_lon_east": (
        "The south was only half of it. There are lights off Norfolk.",
        "南邊只是一半。諾福克外海有燈光。",
        "南边只是一半。诺福克外海有灯光。"),
    "story_lon_poles_title": ("Squadron 303", "303 中隊", "303 中队"),
    "story_lon_poles": (
        "The Poles were told to finish training before they were allowed to fight. They have become the best-scoring squadron of the battle. They have not forgotten Warsaw.",
        "上級要波蘭人先受完訓才准作戰。他們成了整場戰役戰果最高的中隊。他們沒有忘記華沙。",
        "上级要波兰人先受完训才准作战。他们成了整场战役战果最高的中队。他们没有忘记华沙。"),
    "story_lon_dowding_title": ("The Air Is Ours", "天空還是我們的", "天空还是我们的"),
    "story_lon_dowding": (
        "\"We have held off the enemy's air attack. They came to break Fighter Command, and this morning Fighter Command took off again. Without the sky, they cannot cross the sea.\" He says it as if reading out a train timetable.",
        "「我們抵擋住了敵人的空襲。他們想打垮戰鬥機司令部，而今天早上，戰鬥機司令部照樣起飛。沒有天空，他們就過不了海。」他的語氣像在念火車時刻表。",
        "「我们抵挡住了敌人的空袭。他们想打垮战斗机司令部，而今天早上，战斗机司令部照样起飞。没有天空，他们就过不了海。」他的语气像在念火车时刻表。"),
    "story_lon_won_title": ("The Few", "少數人", "少数人"),
    "story_lon_won": (
        "\"Never in the field of human conflict was so much owed by so many to so few.\" In the dispersal huts the few are asleep in their chairs with their boots on.",
        "「在人類戰爭的歷史上，從來沒有這麼多人，欠這麼少的人這麼多。」而那少數人正穿著靴子，在待命室的椅子上睡著了。",
        "「在人类战争的历史上，从来没有这么多人，欠这么少的人这么多。」而那少数人正穿着靴子，在待命室的椅子上睡着了。"),
    "story_ita_mussolini_title": ("The Meeting That Ran Late", "開到半夜的會", "开到半夜的会"),
    "story_ita_mussolini": (
        "The Grand Council voted at two in the morning. By evening the Duce was in an ambulance, under arrest, and Italy was looking for the other side's telephone number.",
        "大委員會在凌晨兩點投了票。到了晚上，領袖坐在一輛救護車裡，被捕了，而義大利正在找另一邊的電話號碼。",
        "大委员会在凌晨两点投了票。到了晚上，领袖坐在一辆救护车里，被捕了，而意大利正在找另一边的电话号码。"),
    "story_ita_cassino_title": ("The Mountain", "那座山", "那座山"),
    "story_ita_cassino": (
        "There is one road to Rome, one mountain above it, and a parachute division on top of the mountain.",
        "往羅馬只有一條路，路的上面有一座山，山的上面有一個傘兵師。",
        "往罗马只有一条路，路的上面有一座山，山的上面有一个伞兵师。"),
    "story_ita_anzio_title": ("The Wildcat", "野貓", "野猫"),
    "story_ita_anzio": (
        "A second landing, behind the line. \"I want a wildcat hurled onto that shore, tearing the bowels out of them,\" says the Prime Minister. \"Not a stranded whale.\" Do not sit on the beach.",
        "在防線後面的第二次登陸。「我要的是一隻撲上岸去撕開他們肚子的野貓，」首相說，「不是一條擱淺的鯨魚。」所以，別坐在海灘上。",
        "在防线后面的第二次登陆。「我要的是一只扑上岸去撕开他们肚子的野猫，」首相说，「不是一条搁浅的鲸鱼。」所以，别坐在海滩上。"),
    "story_ita_bear_title": ("Private Wojtek", "二等兵沃伊泰克", "二等兵沃伊泰克"),
    "story_ita_bear": (
        "The Polish company that took the hill has a bear on its payroll. He carries artillery shells and is paid in beer. This is true.",
        "攻下山頭的波蘭部隊，名冊上有一頭熊。牠負責搬砲彈，薪餉是啤酒。這是真的。",
        "攻下山头的波兰部队，名册上有一头熊。牠负责搬炮弹，薪饷是啤酒。这是真的。"),
    "story_nor_dday_title": ("The Sixth of June", "六月六日", "六月六日"),
    "story_nor_dday": (
        "Five beaches, seven thousand ships, and one weather forecast. The room waits. \"OK,\" says the Supreme Commander, \"let's go.\" In his wallet there is a second note, for the other case: \"Any blame is mine alone.\"",
        "五片海灘，七千艘船，一份天氣預報。整個房間都在等。「好，」最高統帥說，「出發。」他的皮夾裡還有另一張字條，是為失敗準備的：「所有的責任，都由我一個人承擔。」",
        "五片海滩，七千艘船，一份天气预报。整个房间都在等。「好，」最高统帅说，「出发。」他的皮夹里还有另一张字条，是为失败准备的：「所有的责任，都由我一个人承担。」"),
    "story_nor_sleep_title": ("Do Not Wake Him", "別叫醒他", "别叫醒他"),
    "story_nor_sleep": (
        "The armoured reserve can move only on one man's order, and he is asleep. No one at headquarters wants to be the one to knock.",
        "裝甲預備隊只聽一個人的命令，而他在睡覺。司令部裡沒有人想去敲門。",
        "装甲预备队只听一个人的命令，而他在睡觉。司令部里没有人想去敲门。"),
    "story_nor_rommel_title": ("The Longest Day", "最長的一日", "最长的一日"),
    "story_nor_rommel": (
        "\"The first twenty-four hours will decide it. For them and for us, it will be the longest day.\" He said it on this beach in April. This morning he is at home in Germany, with a pair of shoes for his wife's birthday.",
        "「頭二十四小時就會決定一切。對他們、對我們，那都會是最長的一日。」四月的時候，他就站在這片海灘上這樣說。今天早上他人在德國的家裡，帶著要送給太太的生日禮物，一雙鞋。",
        "「头二十四小时就会决定一切。对他们、对我们，那都会是最长的一日。」四月的时候，他就站在这片海滩上这样说。今天早上他人在德国的家里，带着要送给太太的生日礼物，一双鞋。"),
    "story_nor_crossword_title": ("Seventeen Across", "橫排第十七題", "横排第十七题"),
    "story_nor_crossword": (
        "A schoolmaster's crossword has given away five of the operation's code words. Security questioned him for a day. He really had just heard the boys using them.",
        "一位校長出的填字遊戲，洩漏了行動的五個代號。保防人員問了他一整天。他真的只是聽學生在講。",
        "一位校长出的填字游戏，泄漏了行动的五个代号。保防人员问了他一整天。他真的只是听学生在讲。"),
    "story_nor_panzer_title": ("He Is Awake", "他醒了", "他醒了"),
    "story_nor_panzer": (
        "The reserve is moving, by day, on open roads, under our aircraft.",
        "預備隊動了 —— 大白天，在空曠的路上，在我們的飛機底下。",
        "预备队动了 —— 大白天，在空旷的路上，在我们的飞机底下。"),
    "story_nor_tigers_title": ("A Tiger in the Village", "村子裡的虎式", "村子里的虎式"),
    "story_nor_tigers": (
        "One tank has stopped a whole brigade in a village street. Now there are more of them.",
        "一輛戰車在村子的街上擋住了一整個旅。現在來了更多輛。",
        "一辆坦克在村子的街上挡住了一整个旅。现在来了更多辆。"),
    "story_nor_paris_title": ("Paris Rises", "巴黎起義", "巴黎起义"),
    "story_nor_paris": (
        "The police have taken their own headquarters, the barricades are up, and a French armoured division is not waiting for permission.",
        "警察佔領了自己的總部，街壘築了起來，而一個法國裝甲師不打算等誰批准。",
        "警察占领了自己的总部，街垒筑了起来，而一个法国装甲师不打算等谁批准。"),
    "story_nor_won_title": ("Paris Liberated", "巴黎解放", "巴黎解放"),
    "story_nor_won": (
        "\"Paris outraged! Paris broken! Paris martyred! But Paris liberated!\" There are still snipers on the roofs. He is the only man on the avenue who does not duck.",
        "「巴黎受盡凌辱！巴黎遍體鱗傷！巴黎飽受折磨！但是，巴黎解放了！」屋頂上還有狙擊手。整條大道上，只有他一個人沒有低頭。",
        "「巴黎受尽凌辱！巴黎遍体鳞伤！巴黎饱受折磨！但是，巴黎解放了！」屋顶上还有狙击手。整条大道上，只有他一个人没有低头。"),
    "story_rhi_ardennes_title": ("The Quiet Sector", "平靜的地段", "平静的地段"),
    "story_rhi_ardennes": (
        "They sent the tired divisions to the Ardennes to rest, because nothing ever happens there. That was the idea in 1940 as well.",
        "疲憊的師被送到阿登休息，因為那裡從來不會有事。1940 年的時候也是這麼想的。",
        "疲惫的师被送到阿登休息，因为那里从来不会有事。1940 年的时候也是这么想的。"),
    "story_rhi_patton_title": ("Forty-Eight Hours", "四十八小時", "四十八小时"),
    "story_rhi_patton": (
        "\"I can attack with three divisions in forty-eight hours.\" The other generals laugh. He has already given the orders; he only needs to telephone one code word. \"This time the Kraut has stuck his head in the meat grinder, and I have hold of the handle.\"",
        "「我四十八小時內就能用三個師發動進攻。」其他將軍笑了。他其實早就把命令下好了，只差打電話說出一個暗號。「這一次，他們把頭伸進了絞肉機，而握著把手的是我。」",
        "「我四十八小时内就能用三个师发动进攻。」其他将军笑了。他其实早就把命令下好了，只差打电话说出一个暗号。「这一次，他们把头伸进了绞肉机，而握着把手的是我。」"),
    "story_rhi_nuts_title": ("One Word", "一個字", "一个字"),
    "story_rhi_nuts": (
        "Bastogne is surrounded, and two officers have come under a white flag to ask for its surrender. The general's typed reply is one word long: \"NUTS!\" The Germans ask whether that is a yes or a no.",
        "巴斯通被包圍了，兩個軍官舉著白旗來勸降。將軍用打字機打的答覆只有一個字：「呸！」德國人問，這算是答應還是不答應。",
        "巴斯托涅被包围了，两个军官举著白旗来劝降。将军用打字机打的答复只有一个字：「呸！」德国人问，这算是答应还是不答应。"),
    "story_rhi_remagen_title": ("The Bridge", "那座橋", "那座桥"),
    "story_rhi_remagen": (
        "They pressed the plunger. The bridge rose into the air, and settled back down onto its piers. Go.",
        "他們按下了起爆器。橋整個彈到空中，然後又落回橋墩上。快過去。",
        "他们按下了起爆器。桥整个弹到空中，然后又落回桥墩上。快过去。"),
    "story_rhi_dams_title": ("The Dams", "水壩", "水坝"),
    "story_rhi_dams": (
        "They have opened the dams on the Roer. The tanks are up to their tracks in it.",
        "他們打開了魯爾河上的水壩。水淹到了戰車的履帶。",
        "他们打开了鲁尔河上的水坝。水淹到了坦克的履带。"),
    "story_ber_fortress_title": ("Three Rings", "三道防線", "三道防线"),
    "story_ber_fortress": (
        "The flak towers have walls three metres thick, and there are three rings of them. Prisoners say the inner one runs on its own power station.",
        "高射砲塔的牆有三公尺厚，而且一共圍了三圈。俘虜說，最裡面那一圈有自己的發電廠。",
        "高射炮塔的墙有三公尺厚，而且一共围了三圈。俘虏说，最里面那一圈有自己的发电厂。"),
    "story_ber_konev_title": ("Who Will Take Berlin?", "誰來拿下柏林？", "谁来拿下柏林？"),
    "story_ber_konev": (
        "\"Well, who is going to take Berlin, we or the Allies?\" \"We will take Berlin,\" says Konev, before Zhukov can open his mouth. On the map, the line between their two fronts stops short of the city. Whoever gets there first may have it.",
        "「那麼，誰來拿下柏林？是我們，還是盟軍？」「柏林會由我們拿下。」科涅夫搶在朱可夫開口之前回答。地圖上，兩個方面軍的分界線在城外就斷了。誰先到，就是誰的。",
        "「那么，谁来拿下柏林？是我们，还是盟军？」「柏林会由我们拿下。」科涅夫抢在朱可夫开口之前回答。地图上，两个方面军的分界线在城外就断了。谁先到，就是谁的。"),
    "story_ber_seelow_title": ("The Heights", "高地", "高地"),
    "story_ber_seelow": (
        "A hundred and forty searchlights were meant to blind them, and lit up our own men instead. We took the heights anyway.",
        "一百四十具探照燈本來要照瞎他們，結果照亮的是自己人。高地還是打下來了。",
        "一百四十具探照灯本来要照瞎他们，结果照亮的是自己人。高地还是打下来了。"),
    "story_ber_militia_title": ("The Last Reserve", "最後的預備隊", "最后的预备队"),
    "story_ber_militia": (
        "Old men with armbands and boys on bicycles, two grenades each.",
        "戴著臂章的老人，騎著腳踏車的少年，每個人兩顆榴彈。",
        "戴着臂章的老人，骑着自行车的少年，每个人两颗榴弹。"),
    "story_ber_elbe_title": ("The Elbe", "易北河", "易北河"),
    "story_ber_elbe": (
        "Two patrols met on a broken bridge at Torgau and shared a bottle. Take the photograph. It will look strange in ten years.",
        "兩支巡邏隊在托爾高的斷橋上相遇，分喝了一瓶酒。把照片拍下來吧。十年後看起來會很奇怪。",
        "两支巡逻队在托尔高的断桥上相遇，分喝了一瓶酒。把照片拍下来吧。十年后看起来会很奇怪。"),
    "story_ber_steiner_title": ("Steiner's Attack", "施坦納的攻擊", "施泰纳的攻击"),
    "story_ber_steiner": (
        "In the bunker a finger moves across the map. Steiner will attack from the north and everything will be all right. The generals look at each other. Steiner has no divisions.",
        "地堡裡，一根手指在地圖上移動。施坦納會從北邊進攻，一切都會沒事的。將軍們互相看了看。施坦納手上沒有部隊。",
        "地堡里，一根手指在地图上移动。施泰纳会从北边进攻，一切都会没事的。将军们互相看了看。施泰纳手上没有部队。"),
    "story_ber_won_title": ("Four Flags", "四面旗", "四面旗"),
    "story_ber_won": (
        "There are four flags over Berlin tonight and four sets of maps being drawn. The lines do not match.",
        "今晚柏林上空有四面旗，也有四份地圖正在畫。畫出來的線對不上。",
        "今晚柏林上空有四面旗，也有四份地图正在画。画出来的线对不上。"),
    "story_pearl_dawn_title": ("Sunday, 7:55", "星期天，七點五十五分", "星期天，七点五十五分"),
    "story_pearl_dawn": (
        "A band was playing the anthem on the deck of a battleship when the first aircraft came over. They finished the last bar before they ran.",
        "第一批飛機飛過來的時候，戰艦甲板上的樂隊正在奏國歌。他們奏完最後一個小節才跑。",
        "第一批飞机飞过来的时候，战舰甲板上的乐队正在奏国歌。他们奏完最后一个小节才跑。"),
    "story_pearl_tora_title": ("Tora! Tora! Tora!", "虎！虎！虎！", "虎！虎！虎！"),
    "story_pearl_tora": (
        "The flight leader looks down through a gap in the clouds. Not one fighter in the air, and the whole battle line at its moorings. He turns to the radio operator. \"Tora! Tora! Tora!\" Surprise is complete.",
        "飛行隊長從雲縫裡往下看。天上沒有一架戰鬥機，整排戰艦都還繫在泊位上。他轉頭對通信員說：「虎！虎！虎！」奇襲成功。",
        "飞行队长从云缝里往下看。天上没有一架战斗机，整排战舰都还系在泊位上。他转头对通信员说：「虎！虎！虎！」奇袭成功。"),
    "story_pearl_arizona_title": ("The Arizona", "亞利桑那號", "亚利桑那号"),
    "story_pearl_arizona": (
        "One bomb went through to the forward magazine. The Arizona is gone, in nine seconds, with more than eleven hundred men.",
        "一枚炸彈穿進了前彈藥庫。九秒鐘，亞利桑那號沒了，帶走了一千一百多人。",
        "一枚炸弹穿进了前弹药库。九秒钟，亚利桑那号没了，带走了一千一百多人。"),
    "story_pearl_infamy_title": ("A Date Which Will Live in Infamy", "國恥日", "国耻日"),
    "story_pearl_infamy": (
        "\"Yesterday, December 7th, 1941, a date which will live in infamy...\" The speech lasts six minutes. By the evening there are queues round the block at every recruiting office in the country.",
        "「昨天，1941 年 12 月 7 日，一個將永遠背負恥辱的日子……」演說只有六分鐘。到了晚上，全國每一間募兵處的門口，隊伍都繞過了街角。",
        "「昨天，1941 年 12 月 7 日，一个将永远背负耻辱的日子……」演说只有六分钟。到了晚上，全国每一间募兵处的门口，队伍都绕过了街角。"),
    "story_pearl_carriers_title": ("The Empty Berths", "空的泊位", "空的泊位"),
    "story_pearl_carriers": (
        "The carriers were not in harbour. Now we know where they are.",
        "航空母艦不在港裡。現在我們知道它們在哪裡了。",
        "航空母舰不在港里。现在我们知道它们在哪里了。"),
    "story_pearl_second_title": ("The Second Strike", "第二波攻擊", "第二波攻击"),
    "story_pearl_second": (
        "In our history the admiral turned for home. This one has read the critics.",
        "在我們的歷史裡，那位提督掉頭回家了。這一位讀過後人的批評。",
        "在我们的历史里，那位提督掉头回家了。这一位读过后人的批评。"),
    "story_pearl_won_title": ("The Sleeping Giant", "沉睡的巨人", "沉睡的巨人"),
    "story_pearl_won": (
        "The staff are drinking to the victory. Yamamoto is not. \"I fear that all we have done is to wake a sleeping giant,\" he says. In our history only the films have him say it. Here he has a captured harbour to say it in.",
        "參謀們舉杯慶祝，山本五十六沒有。「我擔心，我們只是驚醒了一個沉睡的巨人。」在我們的歷史裡，這句話是電影替他寫的。在這裡，他站在一座打下來的港口裡，親口說了出來。",
        "参谋们举杯庆祝，山本五十六没有。「我担心，我们只是惊醒了一个沉睡的巨人。」在我们的历史里，这句话是电影替他写的。在这里，他站在一座打下来的港口里，亲口说了出来。"),
    "story_phi_clark_title": ("Clark Field", "克拉克機場", "克拉克机场"),
    "story_phi_clark": (
        "They had nine hours' warning. The bombers were lined up on the runway being refuelled.",
        "他們有九個小時的預警。轟炸機在跑道上排成一列，正在加油。",
        "他们有九个小时的预警。轰炸机在跑道上排成一列，正在加油。"),
    "story_phi_open_city_title": ("Open City", "不設防城市", "不设防城市"),
    "story_phi_open_city": (
        "Manila has been declared an open city. The garrison is on the road to Bataan, on half rations.",
        "馬尼拉宣布為不設防城市。守軍正在往巴丹的路上，口糧減半。",
        "马尼拉宣布为不设防城市。守军正在往巴丹的路上，口粮减半。"),
    "story_phi_guns_title": ("The Rock", "岩石", "岩石"),
    "story_phi_guns": (
        "The mortars on Corregidor were cast in 1890. They still reach Bataan.",
        "科雷希多島的臼砲是 1890 年鑄的，照樣打得到巴丹。",
        "科雷希多岛的臼炮是 1890 年铸的，照样打得到巴丹。"),
    "story_phi_return_title": ("I Shall Return", "我會回來", "我会回来"),
    "story_phi_return": (
        "The general left at night, by torpedo boat, and reached Australia with one suitcase. \"I came through,\" he tells the reporters on the platform, \"and I shall return.\" Washington asks him to change it to \"we\". He declines.",
        "將軍在夜裡搭魚雷艇離開，到澳洲時只剩一只皮箱。「我突圍出來了，」他在月臺上對記者說，「而我一定會回去。」華盛頓請他把「我」改成「我們」。他拒絕了。",
        "将军在夜里搭鱼雷艇离开，到澳洲时只剩一只皮箱。「我突围出来了，」他在月台上对记者说，「而我一定会回去。」华盛顿请他把「我」改成「我们」。他拒绝了。"),
    "story_cor_codes_title": ("They Read the Mail", "他們在讀信", "他们在读信"),
    "story_cor_codes": (
        "In a cellar in Hawaii, a man in a dressing gown has read the enemy's orders before the enemy's captains did.",
        "夏威夷的一間地下室裡，一個穿著睡袍的人，比敵方的艦長更早讀到了敵方的命令。",
        "夏威夷的一间地下室里，一个穿着睡袍的人，比敌方的舰长更早读到了敌方的命令。"),
    "story_cor_flattop_title": ("Scratch One Flat Top", "劃掉一艘平頂船", "划掉一艘平顶船"),
    "story_cor_flattop": (
        "\"Scratch one flat top,\" says the radio. For the first time in this war, a Japanese carrier is on the bottom.",
        "無線電裡傳來：「劃掉一艘平頂船。」開戰以來，頭一次有日本航艦沉到海底。",
        "无线电里传来：「划掉一艘平顶船。」开战以来，头一次有日本航舰沉到海底。"),
    "story_cor_lady_title": ("Lady Lex", "列克星敦夫人", "列克星敦夫人"),
    "story_cor_lady": (
        "The crew lined up their shoes on the deck and ate all the ice cream before they left her.",
        "棄艦之前，水兵把鞋子在甲板上排好，並且吃光了船上的冰淇淋。",
        "弃舰之前，水兵把鞋子在甲板上排好，并且吃光了船上的冰淇淋。"),
    "story_cor_kokoda_title": ("The Track", "小徑上的人", "小径上的人"),
    "story_cor_kokoda": (
        "The Australians holding the mountain track are boys and clerks who had never fired a rifle in July. They are still there.",
        "守著山路的澳洲人是一群少年和文書兵，七月的時候還沒開過槍。他們還在那裡。",
        "守着山路的澳洲人是一群少年和文书兵，七月的时候还没开过枪。他们还在那里。"),
    "story_cor_track_title": ("Over the Mountains", "翻過山來", "翻过山来"),
    "story_cor_track": (
        "The fleet was turned back, so they are walking.",
        "艦隊被擋了回去，於是他們改用走的。",
        "舰队被挡了回去，于是他们改用走的。"),
    "story_cor_won_title": ("The Lights of Queensland", "昆士蘭的燈火", "昆士兰的灯火"),
    "story_cor_won": (
        "From the deck you can see the lights of the Australian coast. The staff want to go on. The army would rather settle an old account in the north.",
        "站在甲板上，看得見澳洲海岸的燈火。參謀想繼續往前。陸軍倒是想先去北邊算一筆舊帳。",
        "站在甲板上，看得见澳洲海岸的灯火。参谋想继续往前。陆军倒是想先去北边算一笔旧帐。"),
    "story_dow_landing_title": ("Downfall", "沒落行動", "没落行动"),
    "story_dow_landing": (
        "\"Kyushu in the autumn, and Tokyo in the spring.\" The general draws two arrows on the chart. Someone in the medical corps has ordered half a million Purple Hearts. They will still be handing out that batch in the next century.",
        "「秋天打九州，春天打東京。」將軍在海圖上畫了兩個箭頭。軍醫部門訂了五十萬枚紫心勳章。那一批到了下個世紀都還沒發完。",
        "「秋天打九州，春天打东京。」将军在海图上画了两个箭头。军医部门订了五十万枚紫心勋章。那一批到了下个世纪都还没发完。"),
    "story_dow_scorched_title": ("Scorched Earth", "焦土", "焦土"),
    "story_dow_scorched": (
        "\"Even if we must eat grass, swallow dirt and sleep in the fields, we will fight to the end.\" The war minister signs the order: whatever cannot be held is to be burnt. Bridges, granaries, everything. Schoolgirls are being drilled with bamboo spears.",
        "「就算啃草、吞土、睡在荒野裡，也要戰鬥到底！」陸軍大臣簽下了命令：守不住的就燒掉，一座橋、一粒米都不留給敵人。女學生正在操場上練習竹槍。",
        "「就算啃草、吞土、睡在荒野里，也要战斗到底！」陆军大臣签下了命令：守不住的就烧掉，一座桥、一粒米都不留给敌人。女学生正在操场上练习竹枪。"),
    "story_dow_burnt_title": ("Nothing Left Standing", "什麼都沒留下", "什么都没留下"),
    "story_dow_burnt": (
        "The city is yours, and there is nothing in it. The wells have been filled in and the rice has been burnt. Every sack of flour has to come across the Pacific, and now there are civilians to feed as well.",
        "城是你的了，裡面什麼都沒有。井填了，米燒了。每一袋麵粉都得從太平洋對岸運來，而現在還多了平民要養。",
        "城是你的了，里面什么都没有。井填了，米烧了。每一袋面粉都得从太平洋对岸运来，而现在还多了平民要养。"),
    "story_dow_ketsugo_title": ("Ketsu-Go", "決號作戰", "决号作战"),
    "story_dow_ketsugo": (
        "They worked out which beaches you would use. There are only so many beaches. Ten thousand aircraft have been hidden in barns and tunnels, with fuel for one way.",
        "他們推算出了你會用哪幾片海灘。能用的海灘本來就只有那幾片。一萬架飛機藏在穀倉和隧道裡，燃料只加單程。",
        "他们推算出了你会用哪几片海滩。能用的海滩本来就只有那几片。一万架飞机藏在谷仓和隧道里，燃料只加单程。"),
    "story_dow_ike_title": ("A Dissent", "反對的人", "反对的人"),
    "story_dow_ike": (
        "A letter from Europe. \"I have told the Secretary of my grave misgivings. Japan is already defeated, and is looking for some way to surrender. It is not necessary to hit them with that awful thing.\"",
        "歐洲來了一封信。「我已經向部長表達了我深深的疑慮。日本其實已經戰敗，正在找一個可以投降的辦法。沒有必要用那個可怕的東西去打他們。」",
        "欧洲来了一封信。「我已经向部长表达了我深深的疑虑。日本其实已经战败，正在找一个可以投降的办法。没有必要用那个可怕的东西去打他们。」"),
    "story_dow_bomb_title": ("The Decision", "決定", "决定"),
    "story_dow_bomb": (
        "A cable from New Mexico: the test worked. One aircraft, one bomb, one city. The target on the first line is Hiroshima, headquarters of the Second General Army, and home to three hundred thousand people. Anything within two hexes will be hit, your own troops included. It is your decision.",
        "新墨西哥州來了電報：試爆成功。一架飛機，一枚炸彈，一座城市。目標的第一行寫著廣島：第二總軍司令部所在地，也住著三十萬人。兩格之內的部隊都會被波及，包括你自己的。由你決定。",
        "新墨西哥州来了电报：试爆成功。一架飞机，一枚炸弹，一座城市。目标的第一行写着广岛：第二总军司令部所在地，也住着三十万人。两格之内的部队都会被波及，包括你自己的。由你决定。"),
    "story_dow_hiroshima_title": ("8:15", "八點十五分", "八点十五分"),
    "story_dow_hiroshima": (
        "Every watch found in the city has stopped at the same minute. A man's shadow is still on the steps of the bank. In the aircraft, the co-pilot writes in his log: \"My God, what have we done?\"",
        "在那座城裡找到的每一只錶，都停在同一分鐘。銀行門口的石階上，還留著一個人的影子。飛機上，副駕駛在日誌裡寫道：「天啊，我們做了什麼？」",
        "在那座城里找到的每一只表，都停在同一分钟。银行门口的石阶上，还留着一个人的影子。飞机上，副驾驶在日志里写道：「天啊，我们做了什么？」"),
    "story_dow_second_title": ("The Second Bomb", "第二枚", "第二枚"),
    "story_dow_second": (
        "Tokyo has not answered. The second bomb is meant for Kokura, but there is cloud and smoke over Kokura today. The alternative is Nagasaki. Once more, everything within two hexes. Once more, it is your decision.",
        "東京沒有回覆。第二枚本來是給小倉的，但是今天小倉上空有雲，還有煙。備用目標是長崎。一樣，兩格之內都會被波及。一樣，由你決定。",
        "东京没有回复。第二枚本来是给小仓的，但是今天小仓上空有云，还有烟。备用目标是长崎。一样，两格之内都会被波及。一样，由你决定。"),
    "story_dow_nagasaki_title": ("A Gap in the Clouds", "雲縫", "云缝"),
    "story_dow_nagasaki": (
        "The cloud opened for twenty seconds. The bomb fell over the valley of Urakami, above the largest cathedral in the Far East. Some of the people there had come from Hiroshima, by train, two days before.",
        "雲只開了二十秒。炸彈落在浦上的山谷，底下是遠東最大的教堂。那裡有些人，是兩天前才從廣島搭火車過來的。",
        "云只开了二十秒。炸弹落在浦上的山谷，底下是远东最大的教堂。那里有些人，是两天前才从广岛搭火车过来的。"),
    "story_dow_soviets_title": ("August Storm", "八月風暴", "八月风暴"),
    "story_dow_soviets": (
        "Three months after Berlin, to the day, as promised. The Soviet Union has declared war on Japan. Their landing craft are off Hokkaido, and nobody in Washington remembers offering them that. Nor has anyone agreed what happens if they reach one of your objectives first.",
        "柏林之後整整三個月，說到做到。蘇聯對日本宣戰了。他們的登陸艇已經到了北海道外海，而華盛頓沒有人記得答應過這件事。也沒有人談過，要是你的目標被他們先拿下，該怎麼算。",
        "柏林之后整整三个月，说到做到。苏联对日本宣战了。他们的登陆艇已经到了北海道外海，而华盛顿没有人记得答应过这件事。也没有人谈过，要是你的目标被他们先拿下，该怎么算。"),
    "story_dow_broadcast_title": ("The Voice on the Radio", "收音機裡的聲音", "收音机里的声音"),
    "story_dow_broadcast": (
        "At noon the whole country stands in front of its radios. Nobody has ever heard this voice before. \"We have resolved to endure the unendurable and suffer what is insufferable.\" Some officers tried to steal the recording last night. Some units are still fighting.",
        "正午，全國的人站在收音機前面。這個聲音，從來沒有人聽過。「忍其所難忍，耐其所難耐。」昨天晚上，有幾個軍官想把錄音盤搶走。有些部隊還在打。",
        "正午，全国的人站在收音机前面。这个声音，从来没有人听过。「忍其所难忍，耐其所难耐。」昨天晚上，有几个军官想把录音盘抢走。有些部队还在打。"),
    "story_dow_cabinet_title": ("Three to Three", "三比三", "三比三"),
    "story_dow_cabinet": (
        "Kyushu has gone and Osaka with it. In the shelter under the palace the council votes on peace: three for, three against. For the first time, someone turns to the Emperor and asks him what he thinks.",
        "九州丟了，大阪也丟了。皇居底下的防空洞裡，會議表決要不要談和：三票贊成，三票反對。第一次，有人轉過頭去，問天皇的意見。",
        "九州丢了，大阪也丢了。皇居底下的防空洞里，会议表决要不要谈和：三票赞成，三票反对。第一次，有人转过头去，问天皇的意见。"),
    "story_dow_coronet_title": ("Coronet", "冠冕行動", "冠冕行动"),
    "story_dow_coronet": (
        "The second landing, on the long beach east of Tokyo: more divisions than Normandy, brought all the way from Europe. Some of them had already bought tickets home.",
        "第二次登陸，在東京東邊那片長長的海灘上。部隊比諾曼第還多，從歐洲一路載過來。其中有些人，本來已經買好了回家的票。",
        "第二次登陆，在东京东边那片长长的海滩上。部队比诺曼底还多，从欧洲一路载过来。其中有些人，本来已经买好了回家的票。"),
    "story_dow_matsushiro_title": ("Under the Mountains", "山底下", "山底下"),
    "story_dow_matsushiro": (
        "Tokyo is empty. The throne, the general staff and the radio station have gone to Matsushiro, where ten kilometres of tunnels were dug under three mountains. You did not know about it. Take Nagano.",
        "東京是空的。御座、大本營和電臺都搬到了松代，那裡的三座山底下，早就挖好了十公里長的地道。你事前完全不知道。拿下長野。",
        "东京是空的。御座、大本营和电台都搬到了松代，那里的三座山底下，早就挖好了十公里长的地道。你事前完全不知道。拿下长野。"),
    "story_dow_curtain_title": ("The Iron Curtain", "鐵幕", "铁幕"),
    "story_dow_curtain": (
        "Japan is beaten. You ask for the city, and the marshal pours you a glass of vodka first. \"The Red Army paid for it in blood. We do not hand back what we have paid for.\" The road-blocks close behind you. The last war ended this morning. The reserve is already going ashore near Hakodate. Take the city back.",
        "日本已經戰敗了。你來接收那座城，元帥先替你倒了一杯伏特加。「這座城是紅軍用血換來的。付過帳的東西，我們不會還。」你身後的路障一道一道關上。上一場戰爭，今天早上才結束。預備隊已經在函館附近上岸了。把城搶回來。",
        "日本已经战败了。你来接收那座城，元帅先替你倒了一杯伏特加。「这座城是红军用血换来的。付过帐的东西，我们不会还。」你身后的路障一道一道关上。上一场战争，今天早上才结束。预备队已经在函馆附近上岸了。把城抢回来。"),
    "story_dow_won_title": ("On the Deck", "甲板上", "甲板上"),
    "story_dow_won": (
        "It takes eighteen minutes to sign. \"It is my earnest hope,\" the general says, \"that a better world shall emerge out of the blood and carnage of the past.\" He hands away the pens. \"These proceedings are closed.\" Then the sun comes out.",
        "簽字只花了十八分鐘。「我衷心希望，」將軍說，「從過去的鮮血與屠殺之中，會誕生一個更好的世界。」他把用過的筆一枝一枝送了出去。「儀式到此結束。」這時候，太陽出來了。",
        "签字只花了十八分钟。「我衷心希望，」将军说，「从过去的鲜血与屠杀之中，会诞生一个更好的世界。」他把用过的笔一枝一枝送了出去。「仪式到此结束。」这时候，太阳出来了。"),
    "story_dow_divided_title": ("A Line Across Hokkaido", "北海道的一條線", "北海道的一条线"),
    "story_dow_divided": (
        "A colonel with a ruler and a school atlas has drawn a line across the island. In Wakkanai they are changing the street signs into Russian. The line is only temporary, everyone says. In Berlin they said the same.",
        "一位上校拿著尺和一本學生地圖集，在島上畫了一條線。稚內的路牌正在換成俄文。大家都說那條線只是暫時的。在柏林，他們也是這麼說的。",
        "一位上校拿着尺和一本学生地图集，在岛上画了一条线。稚内的路牌正在换成俄文。大家都说那条线只是暂时的。在柏林，他们也是这么说的。"),
    "story_nom_river_title": ("The River Again", "又是這條河", "又是这条河"),
    "story_nom_river": (
        "The same river, the same sandhills, and in the grass the wrecks from three summers ago. This time you are on the right side of it.",
        "同一條河，同一片沙丘，草裡還有三年前夏天的殘骸。這一次你在河的對的那一邊。",
        "同一条河，同一片沙丘，草里还有三年前夏天的残骸。这一次你在河的对的那一边。"),
    "story_nom_trucks_title": ("Four Thousand Trucks", "四千輛卡車", "四千辆卡车"),
    "story_nom_trucks": (
        "The nearest railway is six hundred kilometres away. It should have been impossible to supply an army here. It was impossible for us.",
        "最近的鐵路在六百公里外。照理說這裡養不起一支大軍。養不起的是我們。",
        "最近的铁路在六百公里外。照理说这里养不起一支大军。养不起的是我们。"),
    "story_nom_zhukov_title": ("The Same General", "同一位將軍", "同一位将军"),
    "story_nom_zhukov": (
        "The man who won here in 1939 has been sent back to do it again. \"I know this river,\" he says, taking off his coat. \"I know where they will be standing. They have not changed the plan. Neither have I.\"",
        "1939 年在這裡打贏的那個人，被派回來再打一次。「這條河我認得，」朱可夫脫下大衣說，「他們會站在哪裡我也知道。他們的計畫沒有變，我的也沒有。」",
        "1939 年在这里打赢的那个人，被派回来再打一次。「这条河我认得，」朱可夫脱下大衣说，「他们会站在哪里我也知道。他们的计划没有变，我的也没有。」"),
    "story_nom_won_title": ("The Other Ending", "另一個結局", "另一个结局"),
    "story_nom_won": (
        "In our history this steppe convinced Japan to go south, and that decided the war. Here the northern road is open, and nobody is looking at Siberia any more. The fleet has the next word.",
        "在我們的歷史裡，這片草原讓日本決定南進，而那決定了整場戰爭。在這裡，北邊的路打通了，再也沒有人盯著西伯利亞。接下來輪到艦隊說話。",
        "在我们的历史里，这片草原让日本决定南进，而那决定了整场战争。在这里，北边的路打通了，再也没有人盯着西伯利亚。接下来轮到舰队说话。"),
    "story_wc_searchlights_title": ("The Battle of Los Angeles", "洛杉磯之戰", "洛杉矶之战"),
    "story_wc_searchlights": (
        "The guns fired fourteen hundred shells at the night sky. There was nothing there. It may have been a weather balloon.",
        "高射砲朝夜空打了一千四百發。那裡什麼都沒有。可能是一顆氣象氣球。",
        "高射炮朝夜空打了一千四百发。那里什么都没有。可能是一颗气象气球。"),
    "story_wc_balloons_title": ("Fire Balloons", "氣球炸彈", "气球炸弹"),
    "story_wc_balloons": (
        "Paper balloons, glued by schoolgirls, have crossed the Pacific on a wind that only we knew about.",
        "女學生用紙糊的氣球，乘著只有我們知道的風，越過了太平洋。",
        "女学生用纸糊的气球，乘着只有我们知道的风，越过了太平洋。"),
    "story_wc_farthest_title": ("The Farthest Landing", "最遠的登陸", "最远的登陆"),
    "story_wc_farthest": (
        "Yamamoto looks at the bridge in the fog for a long time. \"We have never landed farther from home than this,\" he says, \"and we never will. Whatever is left, we do on foot.\"",
        "山本五十六望著霧裡的大橋，看了很久。「這是我們離家最遠的一次登陸，」他說，「以後也不會有更遠的了。剩下的路，用走的。」",
        "山本五十六望着雾里的大桥，看了很久。「这是我们离家最远的一次登陆，」他说，「以后也不会有更远的了。剩下的路，用走的。」"),
    "story_wc_rockies_title": ("Over the Rockies", "翻過洛磯山", "翻过落基山"),
    "story_wc_rockies": (
        "Detroit stopped making cars a year ago. What it makes now has just arrived in Salt Lake City by rail.",
        "底特律一年前就不造汽車了。它現在造的東西，剛剛坐火車抵達鹽湖城。",
        "底特律一年前就不造汽车了。它现在造的东西，刚刚坐火车抵达盐湖城。"),
    "story_hc_bunkers_title": ("Fortress East", "東部要塞", "东部要塞"),
    "story_hc_bunkers": (
        "They have poured more concrete between the Potomac and the Hudson than in every dam in the country. Bring artillery.",
        "從波多馬克河到哈德遜河，他們灌下的水泥比全國的水壩加起來還多。帶上火砲。",
        "从波托马克河到哈得孙河，他们灌下的水泥比全国的水坝加起来还多。带上火炮。"),
    "story_hc_film_title": ("The Newsreel", "新聞片", "新闻片"),
    "story_hc_film": (
        "A reel of film is going round, from cellar to cellar. It shows a world in which we lost. The censors have watched it eleven times and cannot find the splice.",
        "有一卷膠片在地下室之間流傳。片子裡，輸的是我們。審查員看了十一遍，找不到剪接的痕跡。",
        "有一卷胶片在地下室之间流传。片子里，输的是我们。审查员看了十一遍，找不到剪接的痕迹。"),
    "story_hc_washington_title": ("The Empty Pedestal", "空了的臺座", "空了的台座"),
    "story_hc_washington": (
        "They took Lincoln with them. The chair is still there.",
        "他們把林肯帶走了。椅子還在。",
        "他们把林肯带走了。椅子还在。"),
    "story_hc_betrayal_title": ("The Neutral Zone", "中立區", "中立区"),
    "story_hc_betrayal": (
        "The ceremony was to be at noon. At eleven the German liaison officers left without a word, and at half past the first shells fell on our bridgehead. There was only ever going to be one winner. Take Halifax and Charleston.",
        "典禮訂在中午。十一點，德國的聯絡官一句話沒說就走了；十一點半，第一批砲彈落在我們的橋頭堡上。贏家從來就只會有一個。拿下哈利法克斯與查爾斯頓。",
        "典礼订在中午。十一点，德国的联系官一句话没说就走了；十一点半，第一批炮弹落在我们的桥头堡上。赢家从来就只会有一个。拿下哈利法克斯与查尔斯顿。"),
    "story_hc_won_title": ("The Grasshopper", "蚱蜢", "蚱蜢"),
    "story_hc_won": (
        "It is quiet from ocean to ocean. In a shop in San Francisco an old man tosses three coins and reads the answer: this is not the real world. He puts the book away and opens the shutters.",
        "從大洋到大洋，一片安靜。舊金山的一家店裡，老人擲了三枚銅錢，讀出答案：這不是真正的世界。他把書收起來，打開了店門。",
        "从大洋到大洋，一片安静。旧金山的一家店里，老人掷了三枚铜钱，读出答案：这不是真正的世界。他把书收起来，打开了店门。"),
    "story_kin_tide_title": ("The Tide Goes Out", "退潮", "退潮"),
    "story_kin_tide": (
        "The boats came in at high water. The water has gone, the boats have not, and the second wave is still on the other side.",
        "船是趁滿潮來的。水退了，船沒有退，而第二波還在對岸。",
        "船是趁满潮来的。水退了，船没有退，而第二波还在对岸。"),
    "story_kin_bears_title": ("The Bear of Kinmen", "金門之熊", "金门之熊"),
    "story_kin_bears": (
        "A light tank had broken down on the beach the evening before. Its crew was still aboard when the landing craft came in, straight in front of the gun.",
        "前一天傍晚，一輛輕戰車在海灘上拋錨。登陸船開進來的時候，乘員還在車上，而船就停在砲口前面。",
        "前一天傍晚，一辆轻坦克在海滩上抛锚。登陆船开进来的时候，乘员还在车上，而船就停在炮口前面。"),
    "story_kin_reinforce_title": ("The Twelfth Army Group", "十二兵團", "十二兵团"),
    "story_kin_reinforce": (
        "The ships that were taking a whole army to Taiwan have been told to stop here first.",
        "載著一整個兵團去臺灣的船，接到命令先在這裡靠岸。",
        "载着一整个兵团去台湾的船，接到命令先在这里靠岸。"),
    "story_kin_crossing_title": ("Lights on the Water", "水面上的燈", "水面上的灯"),
    "story_kin_crossing": (
        "Three regiments are across, onto the beach north-west of Guningtou. The village will be fought over house by house.",
        "三個團過來了，上了古寧頭西北邊的海灘。村子要一棟一棟地打。",
        "三个团过来了，上了古宁头西北边的海滩。村子要一栋一栋地打。"),
    "story_kin_second_title": ("A Second Beach", "第二片海灘", "第二片海滩"),
    "story_kin_second": (
        "They found more boats after all.",
        "他們終究還是找到了更多的船。",
        "他们终究还是找到了更多的船。"),
    "story_kin_knives_title": ("Kitchen Knives", "菜刀", "菜刀"),
    "story_kin_knives": (
        "Over the next thirty years nearly half a million shells will land on this island. The blacksmiths will turn them into very good kitchen knives.",
        "接下來的三十年，將近五十萬發砲彈會落在這座島上。鐵匠會把它們打成很好用的菜刀。",
        "接下来的三十年，将近五十万发炮弹会落在这座岛上。铁匠会把它们打成很好用的菜刀。"),
    "story_kor_un_title": ("An Empty Chair", "一張空椅子", "一张空椅子"),
    "story_kor_un": (
        "The Soviet delegate was boycotting the Security Council, so nobody was there to say no. American troops are landing at Busan.",
        "蘇聯代表正在杯葛安理會，所以沒有人在場說不。美軍正在釜山登陸。",
        "苏联代表正在杯葛安理会，所以没有人在场说不。美军正在釜山登陆。"),
    "story_kor_inchon_title": ("Five Thousand to One", "五千分之一", "五千分之一"),
    "story_kor_inchon": (
        "A ten-metre tide, a sea wall and a two-hour window. The admirals list everything that can go wrong. \"It is a five-thousand-to-one gamble,\" the general answers, \"but I am used to taking such odds. We shall land at Inchon, and I shall crush them.\" They are ashore.",
        "十公尺的潮差、一道海堤、兩個小時的窗口。海軍把每一件可能出錯的事都列了出來。「這是五千比一的賭注，」將軍回答，「但是我習慣了這種賠率。我們會在仁川登陸，我會粉碎他們。」他們上岸了。",
        "十公尺的潮差、一道海堤、两个小时的窗口。海军把每一件可能出错的事都列了出来。「这是五千比一的赌注，」将军回答，「但是我习惯了这种赔率。我们会在仁川登陆，我会粉碎他们。」他们上岸了。"),
    "story_kor_jets_title": ("The Sky Belongs to Someone Else", "天空是別人的", "天空是别人的"),
    "story_kor_jets": (
        "There is a carrier off the east coast. From now on, move at night.",
        "東岸外海來了一艘航空母艦。從現在起，只在夜裡行軍。",
        "东岸外海来了一艘航空母舰。从现在起，只在夜里行军。"),
    "story_kor_yalu_title": ("Volunteers", "志願軍", "志愿军"),
    "story_kor_yalu": (
        "They crossed the Yalu at night, without lights, and swept their own footprints from the snow. The reports said there were no Chinese in Korea. There are three hundred thousand.",
        "他們在夜裡過了鴨綠江，不點燈，還把雪地上的腳印掃掉。報告說朝鮮境內沒有中國軍隊。有三十萬。",
        "他们在夜里过了鸭绿江，不点灯，还把雪地上的脚印扫掉。报告说朝鲜境内没有中国军队。有三十万。"),
    "story_kor_chosin_title": ("The Reservoir", "長津湖", "长津湖"),
    "story_kor_chosin": (
        "Minus thirty-seven at the reservoir. The plasma has frozen and so have the rifles. The hills on both sides of the only road are moving.",
        "湖邊零下三十七度。血漿凍住了，步槍也凍住了。唯一的那條路，兩邊的山都在動。",
        "湖边零下三十七度。血浆冻住了，步枪也冻住了。唯一的那条路，两边的山都在动。"),
    "story_wall_night_title": ("Barbed Wire Sunday", "鐵絲網星期天", "铁丝网星期天"),
    "story_wall_night": (
        "People went to a party on Saturday night. On Sunday morning they could not go home.",
        "有人星期六晚上去參加派對。星期天早上，他們回不了家。",
        "有人星期六晚上去参加派对。星期天早上，他们回不了家。"),
    "story_wall_leap_title": ("The Leap", "縱身一跳", "纵身一跳"),
    "story_wall_leap": (
        "A border guard of nineteen looked at the wire, looked at the photographer, and jumped.",
        "一個十九歲的邊防兵看了看鐵絲網，看了看攝影師，然後跳了過去。",
        "一个十九岁的边防兵看了看铁丝网，看了看摄影师，然后跳了过去。"),
    "story_wall_charlie_title": ("Checkpoint Charlie", "查理檢查哨", "查理检查站"),
    "story_wall_charlie": (
        "For sixteen hours the tanks had stood here a hundred metres apart with their engines running. This time nobody backed away.",
        "戰車曾經在這裡隔著一百公尺對峙，引擎開了十六個小時。這一次，沒有人往後退。",
        "坦克曾经在这里隔着一百公尺对峙，引擎开了十六个小时。这一次，没有人往后退。"),
    "story_wall_airlift_title": ("The Raisin Bombers", "葡萄乾轟炸機", "葡萄干轰炸机"),
    "story_wall_airlift": (
        "One lands at Tempelhof every ninety seconds, with coal, flour and ammunition. One of the pilots is dropping chocolate on handkerchief parachutes.",
        "滕珀爾霍夫每九十秒降落一架，載著煤、麵粉和彈藥。有個飛行員用手帕做成降落傘，往下丟巧克力。",
        "滕珀尔霍夫每九十秒降落一架，载着煤、面粉和弹药。有个飞行员用手帕做成降落伞，往下丢巧克力。"),
    "story_wall_hotline_title": ("A Private Letter", "一封私人信件", "一封私人信件"),
    "story_wall_hotline": (
        "The two leaders have started writing to each other, past their own generals. A wall, one of them says, is a great deal better than a war.",
        "兩位領袖開始繞過自己的將軍互相寫信。其中一位說，一道牆總比一場戰爭好得多。",
        "两位领袖开始绕过自己的将军互相写信。其中一位说，一道墙总比一场战争好得多。"),
    "story_wall_tunnel_title": ("The Tunnel", "地道", "地道"),
    "story_wall_tunnel": (
        "Students have dug a hundred and forty-five metres, from a bakery to an outside toilet. The password tonight is \"Tokyo\".",
        "學生們挖了一百四十五公尺，從一間麵包店挖到一間戶外廁所。今晚的通關密語是「東京」。",
        "学生们挖了一百四十五公尺，从一间面包店挖到一间户外厕所。今晚的通关密语是「东京」。"),
    "story_wall_guards_title": ("The Guards Tank Army", "近衛坦克集團軍", "近卫坦克集团军"),
    "story_wall_guards": (
        "The units around Potsdam have taken their training rounds out of the racks and put in the other kind.",
        "波茨坦附近的部隊，把彈架上的訓練彈換成了另一種。",
        "波茨坦附近的部队，把弹架上的训练弹换成了另一种。"),
    "story_eur_rhine_title": ("Across the Rhine", "渡過萊茵河", "渡过莱茵河"),
    "story_eur_rhine": (
        "Every plan ever written stopped at this river. From here on there is no plan.",
        "歷來寫過的每一份計畫，都停在這條河。從這裡開始沒有計畫了。",
        "历来写过的每一份计划，都停在这条河。从这里开始没有计划了。"),
    "story_eur_reforger_title": ("The Atlantic Bridge", "大西洋橋", "大西洋桥"),
    "story_eur_reforger": (
        "Every airliner in America has been requisitioned. The first armoured division has reached Paris.",
        "美國的每一架客機都被徵用了。第一個裝甲師到了巴黎。",
        "美国的每一架客机都被征用了。第一个装甲师到了巴黎。"),
    "story_eur_paris_title": ("Paris, Again", "又是巴黎", "又是巴黎"),
    "story_eur_paris": (
        "The President has left by helicopter. On the Champs-Elysees, the third army in a century and a half to do so is marching past the Arch.",
        "總統搭直升機走了。一個半世紀以來，第三支外國軍隊正在香榭麗舍大道上走過凱旋門。",
        "总统搭直升机走了。一个半世纪以来，第三支外国军队正在香榭丽舍大道上走过凯旋门。"),
    "story_eur_banksy_title": ("Keep Calm", "保持冷靜", "保持冷静"),
    "story_eur_banksy": (
        "Someone has found the posters from 1939 in a warehouse. They were printed for an invasion and never used.",
        "有人在倉庫裡找到 1939 年印的海報。那是為了本土遭到入侵準備的，從來沒有用過。",
        "有人在仓库里找到 1939 年印的海报。那是为了本土遭到入侵准备的，从来没有用过。"),
    "story_red_school_title": ("The School in Colorado", "科羅拉多的學校", "科罗拉多的学校"),
    "story_red_school": (
        "The history teacher saw the parachutes first. By evening six of his pupils had taken a truck into the mountains, with every rifle from the sports shop.",
        "第一個看見降落傘的是歷史老師。到了傍晚，他的六個學生開著卡車進了山，帶著體育用品店裡所有的步槍。",
        "第一个看见降落伞的是历史老师。到了傍晚，他的六个学生开着卡车进了山，带着体育用品店里所有的步枪。"),
    "story_red_mexico_title": ("South of the River", "河的南邊", "河的南边"),
    "story_red_mexico": (
        "Mexico declares that it is neutral, and that its railways are open to paying customers.",
        "墨西哥宣布中立，並且表示鐵路對付得起錢的客人開放。",
        "墨西哥宣布中立，并且表示铁路对付得起钱的客人开放。"),
    "story_red_guard_title": ("Every State", "每一個州", "每一个州"),
    "story_red_guard": (
        "The National Guard of thirty states has been called up in one night. Some of them came with their own tanks.",
        "三十個州的國民兵一夜之間全部動員。有些人是開著自己的戰車來的。",
        "三十个州的国民兵一夜之间全部动员。有些人是开着自己的坦克来的。"),
    "story_red_washington_title": ("The Mall", "國家廣場", "国家广场"),
    "story_red_washington": (
        "The missiles stayed in their silos. The President wrote only one sentence about why: there would have been nothing left to win back.",
        "飛彈留在發射井裡。關於為什麼，總統只寫了一句話：那樣就沒有東西可以奪回來了。",
        "飞弹留在发射井里。关于为什么，总统只写了一句话：那样就没有东西可以夺回来了。"),
    "story_red_won_title": ("The Other Base", "另一座基地", "另一座基地"),
    "story_red_won": (
        "The war is won and a commission is closing files. One of them concerns a station in Antarctica: eleven thousand men, no longer needed. Nobody can say who last spoke to them.",
        "仗打贏了，委員會在歸檔結案。其中一份是關於南極的一座站：一萬一千人，不再需要了。沒有人說得出，最後一次跟他們聯絡的是誰。",
        "仗打赢了，委员会在归档结案。其中一份是关于南极的一座站：一万一千人，不再需要了。没有人说得出，最后一次跟他们联系的是谁。"),
    "story_mos86_plane_title": ("The Little Aeroplane", "小飛機", "小飞机"),
    "story_mos86_plane": (
        "A sports plane has flown through the whole air defence network and landed next to Red Square. The pilot is signing autographs. Several marshals have retired.",
        "一架運動飛機穿過了整個防空網，降落在紅場旁邊。飛行員正在簽名。有好幾位元帥退休了。",
        "一架运动飞机穿过了整个防空网，降落在红场旁边。飞行员正在签名。有好几比特帅退休了。"),
    "story_mos86_reserves_title": ("The Reserves from Gorky", "高爾基的預備隊", "高尔基的预备队"),
    "story_mos86_reserves": (
        "The divisions that were kept for China are coming down the Volga.",
        "留著防備中國的那幾個師，沿著伏爾加河過來了。",
        "留着防备中国的那几个师，沿着伏尔加河过来了。"),
    "story_mos86_metro_title": ("The Second Metro", "第二條地鐵", "第二条地铁"),
    "story_mos86_metro": (
        "There is a line that is not on the map. It runs from the Kremlin to a place with no name, and tonight it is running tanks.",
        "有一條地鐵不在路線圖上。它從克里姆林宮通往一個沒有名字的地方，而今晚它運的是戰車。",
        "有一条地铁不在路线图上。它从克里姆林宫通往一个没有名字的地方，而今晚它运的是坦克。"),
    "story_mos86_won_title": ("Coordinates", "座標", "座标"),
    "story_mos86_won": (
        "The bunker under the Kremlin is empty. The orders are still going out. The signal comes from 78 degrees south, 106 degrees east. There is nothing there but ice.",
        "克里姆林宮底下的地堡是空的。命令卻還在發出去。訊號來自南緯 78 度、東經 106 度。那裡除了冰什麼都沒有。",
        "克里姆林宫底下的地堡是空的。命令却还在发出去。信号来自南纬 78 度、东经 106 度。那里除了冰什么都没有。"),
    "story_ant_penguins_title": ("Contact Report", "接觸報告", "接触报告"),
    "story_ant_penguins": (
        "Four hundred contacts, moving in column, slowly, towards the fuel dump. Stand down. They are penguins.",
        "發現四百個目標，成縱隊，緩慢朝油料庫移動。解除警報。是企鵝。",
        "发现四百个目标，成纵队，缓慢朝油料库移动。解除警报。是企鹅。"),
    "story_ant_base_title": ("Object 78", "78 號設施", "78 号设施"),
    "story_ant_base": (
        "It is not a station. It is a city, four hundred metres down, with a railway and a tank factory. The ice above it has just opened.",
        "那不是考察站，是一座城，在四百公尺底下，有鐵路，還有一間戰車工廠。上面的冰剛剛打開了。",
        "那不是考察站，是一座城，在四百公尺底下，有铁路，还有一间坦克工厂。上面的冰刚刚打开了。"),
    "story_ant_night_title": ("The Long Night", "極夜", "极夜"),
    "story_ant_night": (
        "The sun went down today. It will be back in four months.",
        "今天太陽下山了。四個月後才會再出來。",
        "今天太阳下山了。四个月后才会再出来。"),
    "story_ant_silos_title": ("The Doors", "井蓋", "井盖"),
    "story_ant_silos": (
        "Under the Pole there are doors. They were not built to keep the snow out.",
        "南極點底下有一扇扇的門。它們不是用來擋雪的。",
        "南极点底下有一扇扇的门。它们不是用来挡雪的。"),
    "story_ant_won_title": ("The Lowest Level", "最底層", "最底层"),
    "story_ant_won": (
        "The base has surrendered. The lowest level is sealed from the inside, and nobody down there answers. We have poured concrete over the shaft and drawn a black flag on the map. That should be the end of it.",
        "基地投降了。最底層從裡面封死，底下沒有人回應。我們在豎井上灌了水泥，在地圖上畫了一面黑旗。應該就這樣結束了。",
        "基地投降了。最底层从里面封死，底下没有人回应。我们在竖井上灌了水泥，在地图上画了一面黑旗。应该就这样结束了。"),
    "story_me_rise_title": ("The Ashen Legion", "灰燼軍團", "灰烬军团"),
    "story_me_rise": (
        "No country, no demands, no ambassador. Their flag is black, and their tanks are a type that was never exported. Someone has given an army away.",
        "沒有國家，沒有條件，沒有大使。他們的旗是黑的，他們的戰車是從來沒有外銷過的型號。有人送出了一整支軍隊。",
        "没有国家，没有条件，没有大使。他们的旗是黑的，他们的坦克是从来没有外销过的型号。有人送出了一整支军队。"),
    "story_me_canal_title": ("The Canal Opens", "運河通了", "运河通了"),
    "story_me_canal": (
        "Eighty merchant ships have been waiting in the lake for a month. They have painted the word \"Merci\" on the first one through.",
        "八十艘商船在湖裡等了一個月。第一艘通過的船身上漆著「Merci」。",
        "八十艘商船在湖里等了一个月。第一艘通过的船身上漆着「Merci」。"),
    "story_me_saudi_title": ("The Desert Road", "沙漠公路", "沙漠公路"),
    "story_me_saudi": (
        "Saudi Arabia has joined the United Nations forces, and its columns are moving up from the south.",
        "沙烏地阿拉伯加入了聯合國軍，縱隊正從南邊上來。",
        "沙特阿拉伯加入了联合国军，纵队正从南边上来。"),
    "story_me_wells_title": ("The Wells", "油井", "油井"),
    "story_me_wells": (
        "They have set fire to six hundred wells. It is noon, and the headlights are on.",
        "他們點燃了六百口油井。現在是中午，車子都開著大燈。",
        "他们点燃了六百口油井。现在是中午，车子都开着大灯。"),
    "story_me_won_title": ("The Crates", "木箱", "木箱"),
    "story_me_won": (
        "In the cellars of Baghdad we have found crates by the thousand, packed in 1986, stencilled in Russian. The wood is still wet. That is not water damage. It is frost.",
        "在巴格達的地窖裡，我們找到了成千上萬個木箱，1986 年裝箱，印著俄文。木頭還是濕的。那不是泡過水，是霜。",
        "在巴格达的地窖里，我们找到了成千上万个木箱，1986 年装箱，印着俄文。木头还是湿的。那不是泡过水，是霜。"),
    "story_eu_berlin_title": ("The Wall, Again", "又是圍牆", "又是柏林墙"),
    "story_eu_berlin": (
        "They had started building it again. Berliners of all ages have come out with hammers. They know how.",
        "他們又開始蓋牆了。男女老少的柏林人都帶著鐵鎚出來。這件事他們很熟練。",
        "他们又开始砌墙了。男女老少的柏林人都带着铁锤出来。这件事他们很熟练。"),
    "story_eu_swiss_title": ("Swiss Neutrality", "瑞士的中立", "瑞士的中立"),
    "story_eu_swiss": (
        "Switzerland has not fought a foreign war since 1815. The Legion shelled a bank. The mountains have opened, and there are guns inside.",
        "瑞士從 1815 年起就沒有打過對外戰爭。軍團砲擊了一家銀行。山打開了，裡面有砲。",
        "瑞士从 1815 年起就没有打过对外战争。军团炮击了一家银行。山打开了，里面有炮。"),
    "story_eu_hidden_title": ("Sleepers", "潛伏者", "潜伏者"),
    "story_eu_hidden": (
        "They had been here for years. They ran a garage, a bakery and a chess club.",
        "他們在這裡住了好幾年，開了一間修車廠、一家麵包店和一個西洋棋社。",
        "他们在这里住了好几年，开了一间修车厂、一家面包店和一个西洋棋社。"),
    "story_mash_plinths_title": ("Off the Plinths", "走下臺座", "走下台座"),
    "story_mash_plinths": (
        "There is a T-34 on a plinth in half the towns of Russia. The veterans have filled the tanks with diesel and pressed the starter. They all start.",
        "俄羅斯有一半的城鎮，臺座上都擺著一輛 T-34。老兵們加滿柴油，按下啟動鈕。每一輛都發動了。",
        "俄罗斯有一半的城镇，台座上都摆着一辆 T-34。老兵们加满柴油，按下启动钮。每一辆都发动了。"),
    "story_mash_tunnel_title": ("They Know the Tunnels", "他們認得地道", "他们认得地道"),
    "story_mash_tunnel": (
        "The Legion has come up inside the ring road. Whoever is leading them has a map of the second metro.",
        "軍團從環城公路裡面冒了出來。帶隊的人手上有第二條地鐵的地圖。",
        "军团从环城公路里面冒了出来。带队的人手上有第二条地铁的地图。"),
    "story_mash_allies_title": ("An Unlikely Relief", "沒想到的救兵", "没想到的救兵"),
    "story_mash_allies": (
        "American tanks are unloading at Yaroslavl. The last time they got this close they were not invited. \"Where do you want us?\" asks the colonel.",
        "美國的戰車正在雅羅斯拉夫爾卸車。上一次他們離這裡這麼近的時候，沒有人邀請。上校問：「你要我們守哪裡？」",
        "美国的坦克正在雅罗斯拉夫尔卸车。上一次他们离这里这么近的时候，没有人邀请。上校问：「你要我们守哪里？」"),
    "story_sib_train_title": ("The Armoured Train", "裝甲列車", "装甲列车"),
    "story_sib_train": (
        "It was a museum piece last week. It has eleven carriages, forty guns and a samovar.",
        "它上個星期還是博物館的展品。十一節車廂，四十門砲，還有一個茶炊。",
        "它上个星期还是博物馆的展品。十一节车厢，四十门炮，还有一个茶炊。"),
    "story_sib_china_title": ("From the South", "從南邊來", "从南边来"),
    "story_sib_china": (
        "China has joined. \"The house next door is on fire,\" says the ambassador. \"We have brought buckets.\"",
        "中國加入了。大使說：「隔壁房子著火了，我們帶了水桶來。」",
        "中国加入了。大使说：「隔壁房子着火了，我们带了水桶来。」"),
    "story_sib_tunguska_title": ("Flattened Trees", "倒下的樹", "倒下的树"),
    "story_sib_tunguska": (
        "A Legion column has driven into a forest where every tree lies flat, pointing away from the same spot. It happened in 1908. Their compasses have not worked since they went in.",
        "軍團的一支縱隊開進了一片森林，裡面每一棵樹都倒著，背向同一個點。那是 1908 年的事。進去之後，他們的指南針就沒有正常過。",
        "军团的一支纵队开进了一片森林，里面每一棵树都倒着，背向同一个点。那是 1908 年的事。进去之后，他们的指南针就没有正常过。"),
    "story_sib_drill_title": ("The Drill Site", "鑽井", "钻井"),
    "story_sib_drill": (
        "They were not digging for ore. The shaft at Yakutsk goes down to a cold store, and there are tanks in it, in rows.",
        "他們挖的不是礦。雅庫茨克的豎井通往一座冷庫，裡面一排一排停的都是戰車。",
        "他们挖的不是矿。雅库茨克的竖井通往一座冷库，里面一排一排停的都是坦克。"),
    "story_sib_won_title": ("Cold Storage", "冷藏", "冷藏"),
    "story_sib_won": (
        "The same frost, the same crates, and a delivery note: received from the south, by submarine. How far south, it does not say.",
        "一樣的霜，一樣的木箱，還有一張交貨單：自南方收訖，經由潛艦。多南的南方，上面沒有寫。",
        "一样的霜，一样的木箱，还有一张交货单：自南方收讫，经由潜舰。多南的南方，上面没有写。"),
    "story_na_desert_title": ("The Base That Does Not Exist", "不存在的基地", "不存在的基地"),
    "story_na_desert": (
        "An officer with no name badge would like to lend you two tanks. You have not seen them, and please do not ask what they run on.",
        "一位沒有名牌的軍官想借你兩輛戰車。你沒有見過它們，也請不要問它們燒什麼。",
        "一位没有名牌的军官想借你两辆坦克。你没有见过它们，也请不要问它们烧什么。"),
    "story_na_quake_title": ("The Fault", "斷層", "断层"),
    "story_na_quake": (
        "Magnitude six point nine. The Legion's headquarters was on the wrong side of the fault.",
        "規模六點九。軍團的指揮部蓋在斷層不對的那一邊。",
        "规模六点九。军团的指挥部盖在断层不对的那一边。"),
    "story_na_hollywood_title": ("The Sign", "山坡上的字", "山坡上的字"),
    "story_na_hollywood": (
        "The Legion had taken down four of the letters. A film crew has already put them back up, and would like you to retake the hill once more, from the left.",
        "軍團拆掉了其中四個字母。攝影隊已經把它們裝回去了，並且希望你從左邊再攻一次山頭。",
        "军团拆掉了其中四个字母。摄影队已经把它们装回去了，并且希望你从左边再攻一次山头。"),
    "story_na_dam_title": ("The Dam", "大壩", "大坝"),
    "story_na_dam": (
        "They have blown the spillways. Las Vegas is dark for the first time since 1935.",
        "他們炸開了溢洪道。拉斯維加斯從 1935 年以來第一次沒有燈光。",
        "他们炸开了溢洪道。拉斯维加斯从 1935 年以来第一次没有灯光。"),
    "story_gr_whisky_title": ("The Whisky War", "威士忌戰爭", "威士忌战争"),
    "story_gr_whisky": (
        "For years Canada and Denmark have fought over a rock in the strait, by leaving each other bottles. The Danish sledge patrol has come to say that this one is on them.",
        "多年來，加拿大與丹麥為了海峽裡的一塊岩石打仗，方式是互相留下一瓶酒。丹麥的雪橇巡邏隊來了，說這一瓶算他們的。",
        "多年来，加拿大与丹麦为了海峡里的一块岩石打仗，方式是互相留下一瓶酒。丹麦的雪橇巡逻队来了，说这一瓶算他们的。"),
    "story_gr_century_title": ("Camp Century", "世紀營", "世纪营"),
    "story_gr_century": (
        "The Americans dug this city under the ice in 1959, with a church, a cinema and a reactor, and abandoned it when the ice began to move. The beds are warm.",
        "這座冰下的城是美國人在 1959 年挖的，有教堂、電影院和反應爐，後來冰開始移動就廢棄了。床鋪還是溫的。",
        "这座冰下的城是美国人在 1959 年挖的，有教堂、电影院和反应炉，后来冰开始移动就废弃了。床铺还是温的。"),
    "story_gr_wolfpack_title": ("The Wolfpack", "狼群", "狼群"),
    "story_gr_wolfpack": (
        "Three periscopes off Cape Farewell.",
        "費爾韋爾角外海，三支潛望鏡。",
        "费尔韦尔角外海，三支潜望镜。"),
    "story_gr_won_title": ("The Log Book", "航海日誌", "航海日志"),
    "story_gr_won": (
        "The submarines' log books all begin in the same harbour, and it is a river harbour, a thousand miles from the sea. There is only one river in the world like that.",
        "每一本潛艦日誌都從同一個港口開始。那是一座河港，離海一千多公里。全世界只有一條河是那樣的。",
        "每一本潜舰日志都从同一个港口开始。那是一座河港，离海一千多公里。全世界只有一条河是那样的。"),
    "story_sa_match_title": ("Ninety Minutes", "九十分鐘", "九十分钟"),
    "story_sa_match": (
        "Brazil and Argentina have stopped to play a match behind the front. It finished three all. Both sides say the referee was with the Legion.",
        "巴西與阿根廷在前線後方停下來踢了一場球。三比三。兩邊都說裁判是軍團的人。",
        "巴西与阿根廷在前线后方停下来踢了一场球。三比三。两边都说裁判是军团的人。"),
    "story_sa_river_title": ("The River Road", "河上的路", "河上的路"),
    "story_sa_river": (
        "The river pilots of Belem have never lost a boat. They will take you as far as you dare to go.",
        "貝倫的領航員從來沒有丟過一艘船。你敢走多遠，他們就帶你走多遠。",
        "贝伦的领航员从来没有丢过一艘船。你敢走多远，他们就带你走多远。"),
    "story_sa_opera_title": ("The Opera House", "歌劇院", "歌剧院"),
    "story_sa_opera": (
        "In the middle of the jungle is an opera house of Italian marble. The radio room was in the royal box. The last record is still turning.",
        "叢林的正中央有一座義大利大理石的歌劇院。無線電室設在皇家包廂。最後一張唱片還在轉。",
        "丛林的正中央有一座意大利大理石的歌剧院。无线电室设在皇家包厢。最后一张唱片还在转。"),
    "story_sa_guard_title": ("The Old Guard", "老衛隊", "老卫队"),
    "story_sa_guard": (
        "They wear no insignia. They speak Russian to each other, with a vocabulary ten years out of date.",
        "他們身上沒有任何標誌。彼此說的是俄語，用的是十年前的詞彙。",
        "他们身上没有任何标志。彼此说的是俄语，用的是十年前的词汇。"),
    "story_sa_won_title": ("Eleven Thousand Men", "一萬一千人", "一万一千人"),
    "story_sa_won": (
        "The commander left a letter. \"You poured concrete on us and drew a black flag on the map. We thought it was a good flag.\" It is postmarked 78 degrees south.",
        "指揮官留下了一封信。「你們把水泥灌在我們頭上，在地圖上畫了一面黑旗。我們覺得那面旗不錯。」郵戳是南緯 78 度。",
        "指挥官留下了一封信。「你们把水泥灌在我们头上，在地图上画了一面黑旗。我们觉得那面旗不错。」邮戳是南纬 78 度。"),
    "story_af_door_title": ("The Concrete Is Broken", "水泥破了", "水泥破了"),
    "story_af_door": (
        "The seal was broken from below, years ago. The snow over the shaft has been swept. They were expecting us.",
        "封口好幾年前就從下面打破了。豎井上的雪有人掃過。他們在等我們。",
        "封口好几年前就从下面打破了。竖井上的雪有人扫过。他们在等我们。"),
    "story_af_lights_title": ("Lights Under the Ice", "冰底下的光", "冰底下的光"),
    "story_af_lights": (
        "The factory is running. You can see it at night, a long way down, the colour of a stove.",
        "工廠還在運轉。晚上看得見，在很深的地方，像爐火的顏色。",
        "工厂还在运转。晚上看得见，在很深的地方，像炉火的颜色。"),
    "story_af_penguins_title": ("Witnesses", "目擊者", "目击者"),
    "story_af_penguins": (
        "The penguins at the old fuel dump have not moved in ten years. One of them is wearing a Soviet officer's cap.",
        "舊油料庫的企鵝，十年來沒有搬過家。其中一隻戴著蘇聯的軍官帽。",
        "旧油料库的企鹅，十年来没有搬过家。其中一只戴着苏联的军官帽。"),
    "story_af_betrayal_title": ("The Last Order", "最後的命令", "最后的命令"),
    "story_af_betrayal": (
        "The Legion is finished. The Soviet commander shakes your hand, reads a telegram, and steps back. \"This was our base,\" he says. \"I am told it still is.\" His tanks have started their engines. Take Mirny and Molodyozhnaya.",
        "灰燼軍團完了。蘇聯的指揮官跟你握了手，讀了一封電報，然後退後一步。「這是我們的基地，」他說，「上面告訴我，現在也還是。」他的戰車發動了引擎。拿下和平站與青年站。",
        "灰烬军团完了。苏联的指挥官跟你握了手，读了一封电报，然后退后一步。「这是我们的基地，」他说，「上面告诉我，现在也还是。」他的坦克发动了引擎。拿下和平站与青年站。"),
    "story_af_won_title": ("Snow", "雪", "雪"),
    "story_af_won": (
        "It is snowing on all the flags. The treaty will be signed again, and this time the shaft will be filled to the top. Counting the submarines in the ice dock, an engineer reaches seven. The plans say eight.",
        "雪落在所有的旗子上。條約會重新簽一次，而這一次，豎井會一路填到頂。工程師在冰塢裡清點潛艦，數到七艘。圖紙上寫的是八艘。",
        "雪落在所有的旗子上。条约会重新签一次，而这一次，竖井会一路填到顶。工程师在冰坞里清点潜舰，数到七艘。图纸上写的是八艘。"),
    "story_dow_bomb_yes": ("Drop the bomb", "投下", "投下"),
    "story_dow_bomb_no": ("Do not use it", "不使用", "不使用"),
    "story_dow_second_yes": ("Drop the bomb", "投下", "投下"),
    "story_dow_second_no": ("No more", "到此為止", "到此为止"),
    "person_reynaud": ("Reynaud", "雷諾", "雷诺"),
    "person_guderian": ("Guderian", "古德林", "古德林"),
    "person_rommel": ("Rommel", "隆美爾", "隆美尔"),
    "person_montgomery": ("Montgomery", "蒙哥馬利", "蒙哥马利"),
    "person_chuikov": ("Chuikov", "崔可夫", "崔可夫"),
    "person_bock": ("von Bock", "馮·波克", "冯·博克"),
    "person_zhukov": ("Zhukov", "朱可夫", "朱可夫"),
    "person_churchill": ("Churchill", "邱吉爾", "丘吉尔"),
    "person_degaulle": ("de Gaulle", "戴高樂", "戴高乐"),
    "person_dowding": ("Dowding", "道丁", "道丁"),
    "person_eisenhower": ("Eisenhower", "艾森豪", "艾森豪威尔"),
    "person_patton": ("Patton", "巴頓", "巴顿"),
    "person_mcauliffe": ("McAuliffe", "麥考利夫", "麦考利夫"),
    "person_konev": ("Konev", "科涅夫", "科涅夫"),
    "person_fuchida": ("Fuchida", "淵田美津雄", "渊田美津雄"),
    "person_roosevelt": ("Roosevelt", "羅斯福", "罗斯福"),
    "person_yamamoto": ("Yamamoto", "山本五十六", "山本五十六"),
    "person_yamashita": ("Yamashita", "山下奉文", "山下奉文"),
    "person_macarthur": ("MacArthur", "麥克阿瑟", "麦克阿瑟"),
    "person_anami": ("Anami", "阿南惟幾", "阿南惟几"),
    "person_vasilevsky": ("Vasilevsky", "華西列夫斯基", "华西列夫斯基"),
    "person_truman": ("Truman", "杜魯門", "杜鲁门"),
    "scn_campaign_ww2_norway": (
        "1940 · Weser Exercise",
        "1940 · 威瑟演習",
        "1940 · 威瑟演习"),
    "scn_campaign_ww2_norway_desc": (
        "The landing force is already at sea, in three groups along two thousand kilometres of coast. Take Oslo, Trondheim and Narvik before the Royal Navy finds you.",
        "登陸部隊已經在海上，分成三群，散在兩千公里的海岸線外。在皇家海軍找到你之前，拿下奧斯陸、特隆赫姆與納爾維克。",
        "登陆部队已经在海上，分成三群，散在两千公里的海岸线外。在皇家海军找到你之前，拿下奥斯陆、特隆赫姆与纳尔维克。"),
    "scn_campaign_ww2_balkans": (
        "1941 · Balkans and Crete",
        "1941 · 巴爾幹與克里特",
        "1941 · 巴尔干与克里特"),
    "scn_campaign_ww2_balkans_desc": (
        "Belgrade has changed its mind, and the timetable for the east has to wait. Strike from four borders at once, take Belgrade and Athens, then cross to Crete.",
        "貝爾格勒反悔了，東線的時間表只好延後。從四面國境同時出擊，拿下貝爾格勒與雅典，再渡海去克里特。",
        "贝尔格莱德反悔了，东线的时间表只好延后。从四面国境同时出击，拿下贝尔格莱德与雅典，再渡海去克里特。"),
    "scn_campaign_ww2_guadalcanal": (
        "1942 · Guadalcanal",
        "1942 · 瓜達康納爾",
        "1942 · 瓜达尔卡纳尔"),
    "scn_campaign_ww2_guadalcanal_desc": (
        "The first step back. The marines are in the boats off an island nobody had heard of last month. Take its airfield, then climb the Solomons to Bougainville while the Australians push on Lae.",
        "反攻的第一步。陸戰隊已經在船上，外面是一座上個月還沒人聽過的島。先拿下島上的機場，再沿著所羅門群島打上布干維爾；澳軍會往萊城推進。",
        "反攻的第一步。陆战队已经在船上，外面是一座上个月还没人听过的岛。先拿下岛上的机场，再沿着所罗门群岛打上布干维尔；澳军会往莱城推进。"),
    "scn_campaign_ww2_okinawa": (
        "1945 · Okinawa",
        "1945 · 沖繩",
        "1945 · 冲绳"),
    "scn_campaign_ww2_okinawa_desc": (
        "The last island before Japan. Nobody will stop you on the beach. They are waiting in the hills around Naha, and at an airfield you cannot see.",
        "日本本土前面的最後一座島。海灘上不會有人攔你，他們在那霸周圍的山裡等著，還有一些在你看不見的機場上等著。",
        "日本本土前面的最后一座岛。海滩上不会有人拦你，他们在那霸周围的山里等着，还有一些在你看不见的机场上等着。"),
    "story_nor_oscarsborg_title": (
        "Moses and Aaron",
        "摩西與亞倫",
        "摩西与亚伦"),
    "story_nor_oscarsborg": (
        "The guns at Oscarsborg were made in 1893, and somebody named them Moses and Aaron. \"Either I will be decorated or I will be court-martialled. Fire!\" Germany's newest cruiser is at the bottom of the fjord.",
        "奧斯卡堡的大砲是 1893 年造的，有人替它們取名叫摩西與亞倫。「我不是受勳，就是上軍事法庭。開火！」德國最新的巡洋艦沉到了峽灣底下。",
        "奥斯卡堡的大炮是 1893 年造的，有人替它们取名叫摩西与亚伦。「我不是受勋，就是上军事法庭。开火！」德国最新的巡洋舰沉到了峡湾底下。"),
    "story_nor_denmark_title": (
        "Before Breakfast",
        "早餐之前",
        "早餐之前"),
    "story_nor_denmark": (
        "Denmark's war lasted about six hours. Most of the country learned of it from leaflets, in very bad Danish.",
        "丹麥的戰爭打了大約六個小時。大多數人是從傳單上知道的，上面的丹麥文寫得很糟。",
        "丹麦的战争打了大约六个小时。大多数人是从传单上知道的，上面的丹麦文写得很糟。"),
    "story_nor_king_title": (
        "The King Says No",
        "國王說不",
        "国王说不"),
    "story_nor_king": (
        "The envoy wants a new government. The king tells his ministers he cannot appoint it, and that he will abdicate if they disagree. Nobody disagrees. The gold reserve has already left by fish lorry.",
        "特使要求換一個政府。國王告訴大臣們，他不能任命那個人；如果他們不同意，他就退位。沒有人不同意。國庫的黃金已經用運魚的卡車載走了。",
        "特使要求换一个政府。国王告诉大臣们，他不能任命那个人；如果他们不同意，他就退位。没有人不同意。国库的黄金已经用运鱼的卡车载走了。"),
    "story_nor_narvik_title": (
        "Warspite in the Fjord",
        "厭戰號進峽灣",
        "厌战号进峡湾"),
    "story_nor_narvik": (
        "A battleship has no business inside a fjord. Warspite went in anyway, behind nine destroyers, and the British are ashore near Narvik.",
        "戰艦沒有道理開進峽灣。厭戰號還是跟在九艘驅逐艦後面開進去了，英軍在納爾維克附近上了岸。",
        "战列舰没有道理开进峡湾。厌战号还是跟在九艘驱逐舰后面开进去了，英军在纳尔维克附近上了岸。"),
    "story_nor_aandalsnes_title": (
        "A Landing with No Skis",
        "沒帶雪板的登陸",
        "没带滑雪板的登陆"),
    "story_nor_aandalsnes": (
        "Another British brigade has landed at Andalsnes. They have brought no skis, no maps, and a school geography book.",
        "又有一個英國旅在翁達爾斯內斯上岸。他們沒帶雪板，沒帶地圖，帶了一本學校的地理課本。",
        "又有一个英国旅在翁达尔斯内斯上岸。他们没带滑雪板，没带地图，带了一本学校的地理课本。"),
    "story_nor_leave_title": (
        "Called Home",
        "被叫回去了",
        "被叫回去了"),
    "story_nor_leave": (
        "France is falling, and London wants its men back. The Norwegians are told after the ships are loaded.",
        "法國快撐不住了，倫敦要把部隊叫回去。挪威人是在船都裝好之後才被通知的。",
        "法国快撑不住了，伦敦要把部队叫回去。挪威人是在船都装好之后才被通知的。"),
    "story_nor_won_title": (
        "Iron and Heavy Water",
        "鐵礦與重水",
        "铁矿与重水"),
    "story_nor_won": (
        "The ore trains run again. So does a small factory at Rjukan that makes nothing but water. Somebody in London has just asked for its floor plan.",
        "運礦砂的火車又開動了。尤坎有一座只生產水的小工廠，也重新開工。倫敦有人剛剛要了它的平面圖。",
        "运矿砂的火车又开动了。尤坎有一座只生产水的小工厂，也重新开工。伦敦有人刚刚要了它的平面图。"),
    "story_bal_coup_title": (
        "Better War than the Pact",
        "寧要戰爭，不要條約",
        "宁要战争，不要条约"),
    "story_bal_coup": (
        "Yugoslavia signed on Tuesday. On Thursday there was a new government, a seventeen-year-old king, and the whole of Belgrade in the street shouting: \"Better war than the pact!\"",
        "南斯拉夫星期二簽了約。星期四換了政府，國王十七歲，整個貝爾格勒都在街上喊：「寧要戰爭，不要條約！」",
        "南斯拉夫星期二签了约。星期四换了政府，国王十七岁，整个贝尔格莱德都在街上喊：「宁要战争，不要条约！」"),
    "story_bal_zagreb_title": (
        "Flowers in Zagreb",
        "札格雷布的花",
        "萨格勒布的花"),
    "story_bal_zagreb": (
        "Part of the crowd in Zagreb is throwing flowers at the tanks. The army that was supposed to stop them is coming apart along its own borders.",
        "札格雷布有一部分人在向戰車丟花。本來該擋住它們的那支軍隊，正沿著自己內部的界線裂開。",
        "萨格勒布有一部分人在向坦克丢花。本来该挡住它们的那支军队，正沿着自己内部的界线裂开。"),
    "story_bal_metaxas_title": (
        "The Metaxas Line",
        "梅塔克薩斯防線",
        "梅塔克萨斯防线"),
    "story_bal_metaxas": (
        "One fort on the line held to the end. When its garrison finally walked out, the Germans presented arms.",
        "防線上有一座要塞守到最後。守軍終於走出來的時候，德軍向他們舉槍致敬。",
        "防线上有一座要塞守到最后。守军终于走出来的时候，德军向他们举枪致敬。"),
    "story_bal_acropolis_title": (
        "The Flag on the Acropolis",
        "衛城上的旗",
        "卫城上的旗"),
    "story_bal_acropolis": (
        "The flag went up over the Acropolis in April. One night in May two students climbed a crack in the rock and took it down again. It has not been found.",
        "旗子四月升上了衛城。五月的一個晚上，兩個學生從岩縫爬上去，又把它拿了下來。到現在還沒找到。",
        "旗子四月升上了卫城。五月的一个晚上，两个学生从岩缝爬上去，又把它拿了下来。到现在还没找到。"),
    "story_bal_crete_title": (
        "The Graveyard of the Parachutists",
        "傘兵的墳場",
        "伞兵的坟场"),
    "story_bal_crete": (
        "The islanders came out with kitchen knives and their grandfathers' rifles. Crete is yours, and there will never be another airborne operation like it.",
        "島民拿著菜刀和祖父的步槍出來了。克里特是你的，可是再也不會有第二次這樣的空降了。",
        "岛民拿着菜刀和祖父的步枪出来了。克里特是你的，可是再也不会有第二次这样的空降了。"),
    "story_bal_won_title": (
        "Five Weeks",
        "五個星期",
        "五个星期"),
    "story_bal_won": (
        "The south is quiet. The tanks are going back to Poland by rail, five weeks behind schedule. In Russia, five weeks is the distance between dust and mud.",
        "南邊安靜了。戰車正搭火車回波蘭，比時間表晚了五個星期。在俄國，五個星期就是塵土與泥漿之間的距離。",
        "南边安静了。坦克正搭火车回波兰，比时间表晚了五个星期。在俄国，五个星期就是尘土与泥浆之间的距离。"),
    "story_gua_airfield_title": (
        "Henderson Field",
        "韓德森機場",
        "亨德森机场"),
    "story_gua_airfield": (
        "They left a runway almost finished, a refrigeration plant and a great deal of rice. The marines have put up a sign: \"Tojo Ice Factory, under new management.\"",
        "他們留下一條快鋪好的跑道、一座製冰廠和很多米。陸戰隊掛了一塊牌子：「東條製冰廠，換人經營。」",
        "他们留下一条快铺好的跑道、一座制冰厂和很多米。陆战队挂了一块牌子：「东条制冰厂，换人经营。」"),
    "story_gua_savo_title": (
        "Savo Island",
        "薩沃島",
        "萨沃岛"),
    "story_gua_savo": (
        "It took thirty-two minutes, in the dark. Four cruisers are gone, and sailors have started calling this stretch of water Ironbottom Sound.",
        "只花了三十二分鐘，而且是在黑夜裡。四艘巡洋艦沒了，水兵開始把這片海叫做「鐵底灣」。",
        "只花了三十二分钟，而且是在黑夜里。四艘巡洋舰没了，水兵开始把这片海叫做「铁底湾」。"),
    "story_gua_express_title": (
        "The Tokyo Express",
        "東京快車",
        "东京快车"),
    "story_gua_express": (
        "Every night the destroyers come down the Slot, put soldiers on the beach, and are gone before the aircraft wake up. The marines set their watches by it.",
        "每天晚上，驅逐艦沿著「槽海」下來，把士兵放上海灘，在飛機起床之前就走了。陸戰隊拿它來對錶。",
        "每天晚上，驱逐舰沿着「槽海」下来，把士兵放上海滩，在飞机起床之前就走了。陆战队拿它来对表。"),
    "story_gua_kokoda_title": (
        "The Kokoda Track",
        "科科達小徑",
        "科科达小径"),
    "story_gua_kokoda": (
        "One man wide, and up or down all the way. The wounded are carried out by Papuan bearers, who have not dropped a single stretcher.",
        "路只有一個人寬，不是上坡就是下坡。傷兵由巴布亞的挑夫抬出來，他們一副擔架都沒有掉過。",
        "路只有一个人宽，不是上坡就是下坡。伤兵由巴布亚的挑夫抬出来，他们一副担架都没有掉过。"),
    "story_gua_battleships_title": (
        "Two Battleships by Night",
        "夜裡的兩艘戰艦",
        "夜里的两艘战列舰"),
    "story_gua_battleships": (
        "Fourteen-inch shells are falling on the runway. Those are not destroyers.",
        "十四吋砲彈正落在跑道上。那不是驅逐艦。",
        "十四英寸炮弹正落在跑道上。那不是驱逐舰。"),
    "story_gua_yamamoto_title": (
        "On Schedule",
        "準時",
        "准时"),
    "story_gua_yamamoto": (
        "The admiral was famous for being punctual. Somebody had read his timetable. His aircraft is in the jungle on Bougainville, and he is still holding his sword.",
        "那位司令官出了名的準時，而有人讀到了他的行程表。他的座機掉在布干維爾的叢林裡，他手上還握著軍刀。",
        "那位司令官出了名的准时，而有人读到了他的行程表。他的座机掉在布干维尔的丛林里，他手上还握着军刀。"),
    "story_gua_won_title": (
        "The Way North",
        "往北的路",
        "往北的路"),
    "story_gua_won": (
        "\"Guadalcanal is no longer merely the name of an island,\" a Japanese officer writes. \"It is the name of the graveyard of the army.\"",
        "一位日本軍官寫道：「瓜達康納爾不再只是一座島的名字，它是陸軍墳場的名字。」",
        "一位日本军官写道：「瓜达尔卡纳尔不再只是一座岛的名字，它是陆军坟场的名字。」"),
    "story_oki_easter_title": (
        "Love Day",
        "L 日",
        "L 日"),
    "story_oki_easter": (
        "Easter Sunday, and April Fools' Day. Sixty thousand men walk ashore and nobody shoots. The veterans like it less than anything they have ever seen.",
        "今天是復活節，也是愚人節。六萬人走上岸，沒有人開槍。老兵們從來沒有這麼不安過。",
        "今天是复活节，也是愚人节。六万人走上岸，没有人开枪。老兵们从来没有这么不安过。"),
    "story_oki_kamikaze_title": (
        "Floating Chrysanthemums",
        "菊水",
        "菊水"),
    "story_oki_kamikaze": (
        "They come in low out of the sun, hundreds of them. One destroyer has put up a sign with a huge arrow: \"Carriers this way.\"",
        "他們從太陽的方向低空飛來，一來就是幾百架。有一艘驅逐艦掛了一塊牌子，上面畫著大箭頭：「航空母艦往這邊。」",
        "他们从太阳的方向低空飞来，一来就是几百架。有一艘驱逐舰挂了一块牌子，上面画着大箭头：「航空母舰往这边。」"),
    "story_oki_yamato_title": (
        "A One-Way Ticket",
        "單程票",
        "单程票"),
    "story_oki_yamato": (
        "The largest battleship ever built has left the Inland Sea with no air cover. Her orders are to run aground on Okinawa and fight as a fort until nothing is left.",
        "史上最大的戰艦駛出了瀨戶內海，沒有任何飛機掩護。它的命令是衝上沖繩的海灘擱淺，當一座要塞打到什麼都不剩。",
        "史上最大的战列舰驶出了濑户内海，没有任何飞机掩护。它的命令是冲上冲绳的海滩搁浅，当一座要塞打到什么都不剩。"),
    "story_oki_yamato_sunk_title": (
        "The Cloud over Yamato",
        "大和上空的雲",
        "大和上空的云"),
    "story_oki_yamato_sunk": (
        "The smoke could be seen from Kyushu. The age of the battleship is over, and everybody who saw it knew.",
        "那道煙在九州都看得見。戰艦的時代結束了，看到的人都知道。",
        "那道烟在九州都看得见。战列舰的时代结束了，看到的人都知道。"),
    "story_oki_ridge_title": (
        "The Far Side of the Ridge",
        "山脊的另一面",
        "山脊的另一面"),
    "story_oki_ridge": (
        "The guns were never on this side of the hill. The whole garrison is dug into the back slope, and now it is coming over the top.",
        "大砲從來不在山的這一面。整支守軍都挖在反斜面裡，現在他們翻過來了。",
        "大炮从来不在山的这一面。整支守军都挖在反斜面里，现在他们翻过来了。"),
    "story_oki_doss_title": (
        "One More",
        "再救一個",
        "再救一个"),
    "story_oki_doss": (
        "A medic who refuses to carry a rifle stayed on the escarpment all night, lowering wounded men on a rope. He says he prayed for one more each time. There were about seventy-five.",
        "有個不肯拿槍的醫護兵整晚留在懸崖上，用繩子把傷兵一個個放下來。他說他每次都祈禱再救一個。總共大約七十五個。",
        "有个不肯拿枪的医护兵整晚留在悬崖上，用绳子把伤兵一个个放下来。他说他每次都祈祷再救一个。总共大约七十五个。"),
    "story_oki_won_title": (
        "Five Hundred and Fifty Kilometres",
        "五百五十公里",
        "五百五十公里"),
    "story_oki_won": (
        "The guns have stopped. A quarter of the island's people are dead. Kyushu is five hundred and fifty kilometres away, and the planners are reading the casualty lists again.",
        "砲聲停了。島上四分之一的居民死了。九州在五百五十公里外，參謀們又把傷亡名單讀了一遍。",
        "炮声停了。岛上四分之一的居民死了。九州在五百五十公里外，参谋们又把伤亡名单读了一遍。"),
    "story_indo_cuchi_title": (
        "Under Cu Chi",
        "古芝地下",
        "古芝地下"),
    "story_indo_cuchi": (
        "The Americans built their base at Cu Chi and could not work out who was shooting at them from inside it. There are two hundred kilometres of tunnel under the mess hall.",
        "美軍把基地蓋在古芝，卻想不通是誰在基地裡面朝他們開槍。餐廳底下有兩百公里的地道。",
        "美军把基地盖在古芝，却想不通是谁在基地里面朝他们开枪。餐厅底下有两百公里的地道。"),
}

# 有臺詞的歷史人物。事件的說話者寫成「國家/代號」，字串是 `person_<代號>`。
PEOPLE = {
    "reynaud",
    "guderian",
    "rommel",
    "montgomery",
    "chuikov",
    "bock",
    "zhukov",
    "churchill",
    "degaulle",
    "dowding",
    "eisenhower",
    "patton",
    "mcauliffe",
    "konev",
    "fuchida",
    "roosevelt",
    "yamamoto",
    "yamashita",
    "macarthur",
    "anami",
    "vasilevsky",
    "truman",
}
