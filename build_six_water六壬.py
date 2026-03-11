# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8') 
from initial import IniConfig
ini = IniConfig() 
"""
class课 usage用神 mission传 first初传 media中传 last末传 
"""
class sixWaterBulider:

    def get_class_lst(self, day_stem, day_brch, offset):
        """获取四课lst"""
        day_live = ini.brch2stem4attach(ini.LIVE, day_stem)[0]

        day_stem_yang = ini.get_offset_elem(day_live, offset, ini.brch)
        class_1 = (day_stem, day_stem_yang)

        day_stem_yin = ini.get_offset_elem(day_stem_yang, offset, ini.brch)
        class_2 = (day_stem_yang, day_stem_yin)

        day_brch_yang = ini.get_offset_elem(day_brch, offset, ini.brch)
        class_3 = (day_brch, day_brch_yang)

        day_brch_yin = ini.get_offset_elem(day_brch_yang, offset, ini.brch)
        class_4 = (day_brch_yang, day_brch_yin)

        return [class_1, class_2, class_3, class_4]

    def _collect_rester(self, class_lst):
        """获得贼克lst"""
        rest_list, berest_list= [], [] 
        for idx, class_ in enumerate(class_lst):
            relat = ini.phase2phase4relat(ini.key2phase(class_[0]), ini.key2phase(class_[1]))
            if ini.REST in relat:  # 下克上 → 贼
                rest_list.append((class_[1], idx))
            elif ini.BEREST in relat:  # 上克下 → 克
                berest_list.append((class_[1], idx))
        if rest_list:  
            return rest_list
        else:  
            return berest_list

    def _collect_farester(self, class_lst):
        """获得遥克lst"""
        rest_list, berest_list = [], []
        for idx, class_ in enumerate(class_lst[1:]):
            relat = ini.phase2phase4relat(ini.key2phase(class_[1]), ini.key2phase(class_lst[0][0]))

            if ini.REST in relat:  # 上克干
                rest_list.append((class_[1], idx))
            elif ini.BEREST in relat:  # 干克上
                berest_list.append((class_[1], idx))
        if rest_list:
            return rest_list
        else:
            return berest_list
        
    def rest_or_farest_usage(self, class_lst, resters_idx, stem_polar, offset):
        """贼克, 遥克取用"""
        resters = [r[0] for r in resters_idx]               
        if len(resters) == 1:   # 贼克 
            usage = resters[0]  
        else:   
            propers = [r for r in resters if ini.polar2polar4approp(ini.key2polar(r), stem_polar)[0]]
            if len(propers) == 1:    # 比用 
                usage = propers[0]  
            else:
                eld_lst = [r for r in resters if ini.brch2rank(ini.get_offset_elem(r, -offset, ini.brch)) == ini.rank[0]]
                mid_lst = [r for r in resters if ini.brch2rank(ini.get_offset_elem(r, -offset, ini.brch)) == ini.rank[1]]
                if eld_lst and len(eld_lst) == 1:  # 见机
                    usage = eld_lst[0]      
                else:
                    if mid_lst and len(mid_lst) == 1: # 察微
                        usage = mid_lst[0]     
                    else:
                        if stem_polar == ini.polar[1]: # 缀瑕
                            usage = class_lst[0][1] # 支阳发用，阳不备
                        else:
                            usage = class_lst[2][1] # 干阳发用，阴不备
        return usage

    def rest_or_farest(self, class_lst, rester_lst, base_data, offset):
        """贼克, 遥克获取三传"""
        stem_polar = base_data["day_stem_polar"] 
        mission_1 = self.rest_or_farest_usage(class_lst, rester_lst, stem_polar, offset)
        mission_2 = ini.get_offset_elem(mission_1, offset, ini.brch)
        mission_3 = ini.get_offset_elem(mission_2, offset, ini.brch)
        return (mission_1, mission_2, mission_3)

    def maoxing(self, class_lst, offset):
        """昴星获取三传"""
        day_stem_polar = ini.key2polar(class_lst[0][0])
        if day_stem_polar == ini.polar[1]: # 刚
            mission_1 = ini.get_offset_elem(ini.brch[9], offset, ini.brch) # 初_酉上神
            mission_2, mission_3 = class_lst[2][1], class_lst[0][1]  # 中_支阳, 末_干阳
        else:                             # 柔日
            mission_1 = ini.get_offset_elem(ini.brch[9], -offset, ini.brch) # 初_酉下神
            mission_2, mission_3 = class_lst[0][1], class_lst[2][1]  # 中_干阳, 末_支阳
        return (mission_1, mission_2, mission_3)

    def bazhuan(self, class_lst):
        """八专获取三传"""
        if ini.key2polar(class_lst[0][0]) == ini.polar[1]: #刚日
            mission_1 = ini.get_offset_elem(class_lst[0][1], 2, ini.brch) #  初_干阳顺3
        else:                                              # 柔日
            mission_1 = ini.get_offset_elem(class_lst[3][1], -2, ini.brch) #  初_支阴逆3
        mission_2 = mission_3 = class_lst[0][1] # 中_干阳, 末_干阳
        return (mission_1, mission_2, mission_3)

    def bieze(self, class_lst, offset):
        """别责获取三传"""
        bieze_offset = 4
        if ini.key2polar(class_lst[0][0]) == ini.polar[1]:
            pair_stem = ini.stem2stem4bind(class_lst[0][0], v='pair')[0]
            mission_1 = ini.get_offset_elem(ini.brch2stem4attach(pair_stem, 'live'), offset, ini.brch)[0] # 刚日: 干合神
        else:
            mission_1 = ini.get_offset_elem(class_lst[2][0], bieze_offset, ini.brch) #  柔日: 支顺4
        mission_2 = mission_3 = class_lst[0][1] # 中_干阳, 末_干阳
        return (mission_1, mission_2, mission_3)

    def fuyin(self, class_lst, rester_lst, offset):
        """伏吟获得三传"""
        day_stem = class_lst[0][0]
        stem_polar = ini.key2polar(day_stem)  # polar[1] = 'yang'
        if rester_lst:
            mission_1 = self.rest_or_farest_usage(class_lst, rester_lst, stem_polar, offset)
        else:
            if stem_polar == ini.YANG:
                mission_1 = class_lst[0][1]  # 干上神
            else:
                mission_1 = class_lst[2][1]  # 支上神
        def get_punish(elem):
            return ini.brch2brch4act(elem, ini.PUNISH)[0]
        def get_clash(elem):
            return ini.brch2brch4act(elem, ini.CLASH)[0]
        def check_self_punish(elem):
            return get_punish(elem) == elem
        
        if check_self_punish(mission_1):
            if mission_1 == class_lst[0][1]:  # 初_干阳
                mission_2 = class_lst[2][1]   # 中_支阳
            else:  # 初传是支上神
                mission_2 = class_lst[0][1]   # 中_干阳
        else:
            mission_2 = get_punish(mission_1)  # 初传不自刑，用刑


        if check_self_punish(mission_2):
            mission_3 = get_clash(mission_2)   # 中传自刑，用冲
        else:
            mission_3 = get_punish(mission_2)  # 中传不自刑，用刑

        return (mission_1, mission_2, mission_3)

    def fanyin(self, class_lst, rester_lst, offset):
        """反吟获取三传"""
        day_stem = class_lst[0][0]
        day_brch = class_lst[2][0]
        stem_polar = ini.key2polar(day_stem)  # polar[1] = 'yang'
        if rester_lst:
            mission_1 = self.rest_or_farest_usage(class_lst, rester_lst, stem_polar, offset)
            mission_2 = ini.get_offset_elem(mission_1, offset, ini.brch)
            mission_3 = ini.get_offset_elem(mission_2, offset, ini.brch)
        else:
            post_horse = ini.get_uniteset_star(day_brch, '驿马')

            mission_1 = post_horse # 支驿马
            mission_2 = class_lst[2][1] # 支阳
            mission_3 = class_lst[0][1] # 干阳
        return (mission_1, mission_2, mission_3)

    def get_mission_brch_lst(self, class_lst, offset):
        """获取三传地支"""
        def _init_base_data(class_lst):
            """初始化基础数据：日干/日支/五行/阴阳/寄宫"""
            day_stem, day_brch = class_lst[0][0], class_lst[2][0]
            return {
                "day_stem": day_stem,
                "day_brch": day_brch,
                "day_stem_phase": ini.key2phase(day_stem),
                "day_stem_polar": ini.key2polar(day_stem),
                "day_live": ini.brch2stem4attach(day_stem, ini.LIVE)[0]
            }
        base_data = _init_base_data(class_lst)
        rester_lst = self._collect_rester(class_lst)
        farester_lst = self._collect_farester(class_lst)
        if ini.act[6] in ini.brch2brch4act(class_lst[1][0], class_lst[1][1]): # 伏吟(并) 
            return self.fuyin(class_lst, rester_lst, offset)
        elif ini.act[0] in ini.brch2brch4act(class_lst[1][0], class_lst[1][1]): # 反吟(冲)
            return self.fanyin(class_lst, rester_lst, offset)
        elif rester_lst:                            # 贼克
            return self.rest_or_farest(class_lst, rester_lst, base_data, offset)
        elif base_data["day_live"] == base_data["day_brch"]: # 八专
            return self.bazhuan(class_lst)
        elif not rester_lst and farester_lst:     # 遥克
            return self.rest_or_farest(class_lst, farester_lst, base_data, offset)
        elif class_lst[1][1] == class_lst[2][1] or class_lst[0][1] == class_lst[3][1]: # 别责
            return self.bieze(class_lst, offset)
        elif not rester_lst and not farester_lst: # 昴星
            return self.maoxing(class_lst, offset)
        else:
            return None  
        
    def get_mission_stem_lst(self, mission_brch_lst):
        """获取三传遁干lst"""
        mission_stem_lst = [ini.decade2brch4key(mission_brch_lst[0], mission_brch_lst[1], mission_brch_lst[2])]
        return mission_stem_lst

    def get_mission_offical_lst(self, mission_brch_lst, heaven_tpl, offical_tpl):
        """获取三传天将lst"""
        brch_idx_lst = [heaven_tpl.index(b) for b in mission_brch_lst]
        mission_offical_lst = [offical_tpl[i] for i in brch_idx_lst]
        return mission_offical_lst

    def get_mission_relative_lst(self, mission_brch_lst, day_brch):
        """获取三传六亲lst"""
        day_brch_phase = ini.key2phase(day_brch)
        mission_brch_phase_lst = [ini.key2phase(b) for b in mission_brch_lst]
        relat_lst = [ini.phase2phase4relat(day_brch_phase ,p) for p in mission_brch_phase_lst]
        relative_idx_lst = [ini.relat.index(r) for r in relat_lst]
        mission_relative_lst = [ini.relative[i] for i in relative_idx_lst]
        return mission_relative_lst

    def get_offical_tpl(self, day_stem, hour_brch, heaven_tpl):
        """
        根据日干、时支和天盘起始地支获取天将（十二天将）的排列顺序
        :param day_stem: 日干
        :param hour_brch: 时支
        :param heaven_start_brch: 天盘起始地支（即地盘日支对应的天盘）
        :return: 一个元组，长度为12，元素为天将名称，按顺时针方向从贵人所临地支开始排列
        """
        # 1. 获取贵人所在的天盘地支
        noble_heaven_brch = ini.get_nobleman(day_stem, hour_brch)[0]
        # 3. 找到贵人索引
        noble_idx = heaven_tpl.index(noble_heaven_brch)
        # 4. 贵人对应的地盘地支
        noble_earth_brch = ini.brch[noble_idx]

        # 5. 判断顺逆（贵人落在地盘亥~辰为顺，巳~戌为逆）
        day_range = {'亥', '子', '丑', '寅', '卯', '辰'}
        offical_base_lst = list(ini.offical)  # ['贵人','腾蛇','朱雀','六合','勾陈','青龙','天空','白虎','太常','玄武','太阴','天后']

        if noble_earth_brch in day_range:
            # 顺时针：顺序与 offical_base 一致
            is_forward = True
            offical_list = offical_base_lst
        else:
            # 逆时针：顺序为 [贵人, 天后, 太阴, 玄武, 太常, 白虎, 天空, 青龙, 勾陈, 六合, 朱雀, 腾蛇]
            offical_list = [offical_base_lst[0]] + offical_base_lst[:0:-1]
            is_forward = False
        # 6. 旋转使贵人在 noble_idx 位置
        # 左移 noble_idx 等价于右移 len - noble_idx，用切片实现
        rotated = offical_list[-noble_idx:] + offical_list[:-noble_idx]
        return is_forward, tuple(rotated)

    def get_pattern_lst(self,
four_pillar_lst, general_brch, annual_brch, birth_brch,
day_live, offset, heaven_tpl, is_forward, offical_tpl, noble_heaven_brch,
class_lst, usage, mission_brch_lst, mission_offical_lst, mission_relative_lst, term_datatime_lst
        ):
        """获取课传格局lst"""
        class_type_lst = []  # 初始化
        year_stem, year_brch, month_stem, month_brch, day_stem, day_brch, hour_stem, hour_brch = four_pillar_lst

        hour_brch_phase = ini.key2phase(hour_brch)
        day_stem_phase = ini.key2phase(day_stem)
        day_brch_phase = ini.key2phase(day_brch)
        day_live_phase = ini.key2phase(day_live)
        usage_phase =ini.key2phase(usage)
        general_phase = ini.key2phase(general_brch)          # 月将五行
        month_brch_phase = ini.key2phase(month_brch)         # 月建五行
        month_relat_usage = ini.phase2phase4relat(month_brch_phase, usage_phase)
        
        # 三传五行列表
        mission_phases = [ini.key2phase(b) for b in mission_brch_lst]

        # 干支上神
        day_stem_yang = class_lst[0][1]      # 日干阳神
        day_stem_yin = class_lst[1][1]       # 日干阴神
        day_brch_yang = class_lst[2][1]      # 日支阳神
        day_brch_yin = class_lst[3][1]       # 日支阴神
        day_stem_yang_phase = ini.key2phase(day_stem_yang)
        day_brch_yang_phase = ini.key2phase(day_brch_yang)

        day_stem_yin_phase = ini.key2phase(day_stem_yin)
        day_brch_yin_phase = ini.key2phase(day_brch_yin)

        decade, _ = ini.get_decade_vacat(day_stem, day_brch) # 旬
        lichun_four_pillar = ini.get_four_pillar(term_datatime_lst[0])
        lixia_four_pillar = ini.get_four_pillar(term_datatime_lst[6])
        liqiu_four_pillar = ini.get_four_pillar(term_datatime_lst[12])
        lidong_four_pillar = ini.get_four_pillar(term_datatime_lst[18])
        chunfen_four_pillar = ini.get_four_pillar(term_datatime_lst[3])
        xiazhi_four_pillar = ini.get_four_pillar(term_datatime_lst[9])
        qiufen_four_pillar = ini.get_four_pillar(term_datatime_lst[15])
        dongzhi_four_pillar = ini.get_four_pillar(term_datatime_lst[21])

        # 各种德
        dayvirtue = ini.get_dayvirtue(day_stem)                     # 日德
        brchvirtue = ini.get_brchvirtue(day_brch)                  # 支德
        heavenvirtue_brch = ini.key2brch(ini.get_heavenvirtue(month_brch))  # 天德地支
        monthvirtue_brch = ini.key2brch(ini.get_monthvirtue(month_brch))    # 月德地支
        virtue_set = {dayvirtue, brchvirtue, heavenvirtue_brch, monthvirtue_brch} - {None}

        daysalary = ini.get_daysalary(day_stem)    # 禄神     
        day_noble, night_noble = ini.get_nobleman(day_stem)        # 日贵、夜贵
        # 5驿马
        year_horse = ini.get_travelhorse(year_brch)
        month_horse = ini.get_travelhorse(month_brch)
        day_horse = ini.get_travelhorse(day_brch)
        annual_horse = ini.get_travelhorse(annual_brch)
        birth_horse = ini.get_travelhorse(birth_brch)
        # 天马、丁马
        heaven_horse = ini.get_heavenhorse(month_brch)
        ding_horse = ini.getdinghorse(decade)
        # 年命乘神
        annual_heaven = ini.get_offset_elem(annual_brch, offset, heaven_tpl)
        birth_heaven = ini.get_offset_elem(birth_brch, offset, heaven_tpl)
        # 集合(用于快速成员判断)
        class_set = {b for tpl in class_lst for b in tpl}
        mission_set = set(mission_brch_lst)
        plant_set = {year_brch, month_brch, day_brch, hour_brch}

        # 三阳(天将顺排, 日干日支皆在贵人前, 用神旺or相)
        sanyang_cond1 = is_forward
        sanyang_cond2_a = ini.check_precede(heaven_tpl, noble_heaven_brch, day_brch)
        sanyang_cond2_b = ini.check_precede(heaven_tpl, noble_heaven_brch, day_live)
        sanyang_cond2 = sanyang_cond2_a and sanyang_cond2_b
        sanyang_relat = ini.phase2phase4relat(general_phase, usage_phase)
        sanyang_cond3 = (ini.SAME in sanyang_relat) or (ini.GEN in sanyang_relat)
        if sanyang_cond1 and sanyang_cond2 and sanyang_cond3:
            class_type_lst.append("三阳")

        # 三奇(用神是旬奇)
        if ini.get_xunji(decade) == usage:
            class_type_lst.append("三奇")

        # 六仪(用神是旬仪/旬首地支)
        if ini.get_xunyi(decade) == usage:
            class_type_lst.append("六仪")

        # 时泰(1用神太岁or月建, 2用神青龙or六合, 3用神妻财or日德)
        shitai_cond1_a = year_brch == usage
        shitai_cond1_b = month_brch == usage
        shitai_cond1 = shitai_cond1_a or shitai_cond1_b
        shitai_cond2_a = mission_offical_lst[0] == ini.offical[3]
        shitai_cond2_b = mission_offical_lst[0] == ini.offical[5]
        shitai_cond2 = shitai_cond2_a or shitai_cond2_b
        shitai_cond3_a = mission_relative_lst[0] == ini.relative[2]
        shitai_cond3_b = usage == dayvirtue
        shitai_cond3 = shitai_cond3_a or shitai_cond3_b
        if shitai_cond1 and shitai_cond2 and shitai_cond3:
            class_type_lst.append("时泰")

        # 龙德(用神太岁, 月将入传, 用神贵人)
        longde_cond1 = mission_brch_lst[0] == year_brch
        longde_cond2 = general_brch in mission_brch_lst
        longde_cond3 = mission_offical_lst[0] == ini.offical[0]
        if longde_cond1 and longde_cond2 and longde_cond3:
            class_type_lst.append("龙德")

        # 官爵(用神戌or太常or驿马, 戌入传, 太常入传, 驿马入传(驿马为岁月年命之驿马))
        guanjue_horse_set = {year_horse, month_horse, annual_horse, birth_horse} - {None}
        guanjue_cond1 = (mission_brch_lst[0] == ini.B_XU) or (mission_offical_lst[0] == ini.offical[8]) or (mission_brch_lst[0] in guanjue_horse_set)
        guanjue_cond2_a = ini.B_XU in mission_brch_lst
        guanjue_cond2_b = ini.offical[8] in mission_offical_lst
        guanjue_cond2_c = any(h in mission_brch_lst for h in guanjue_horse_set)
        guanjue_cond2 = guanjue_cond2_a or guanjue_cond2_b or guanjue_cond2_c
        if guanjue_cond1 and guanjue_cond2:
            class_type_lst.append("官爵")

        # 富贵(贵人发用, 天将顺行, 贵人乘神旺or相, 贵人临日干or日支or行年or本命, 贵人乘神临神相生)
        fugui_cond1 = (ini.SAME in month_relat_usage) or (ini.BEGEN in month_relat_usage)  # 修正原代码歧义
        fugui_cond2 = is_forward
        fugui_cond3 = usage == mission_offical_lst[0]
        fugui_idx = offical_tpl.index(ini.offical[0])
        fugui_earth_brch = ini.brch[fugui_idx]
        fugui_cond4 = (fugui_earth_brch == day_brch) or (fugui_earth_brch == day_live) or (fugui_earth_brch == annual_brch) or (fugui_earth_brch == birth_brch)
        fugui_earth_phase = ini.key2phase(fugui_earth_brch)
        fugui_earth_relat = ini.phase2phase4relat(fugui_earth_phase, usage_phase)
        fugui_cond5 = (ini.GEN in fugui_earth_relat) or (ini.BEGEN in fugui_earth_relat)
        if fugui_cond1 and fugui_cond2 and fugui_cond3 and fugui_cond4 and fugui_cond5:
            class_type_lst.append("富贵")

        # 轩盖(1用神午, 2子入传, 3卯入传)
        xuangai_cond1 = usage == ini.B_WU
        xuangai_cond2 = {ini.B_ZI, ini.B_MAO} <= set(mission_brch_lst)
        if xuangai_cond1 and xuangai_cond2:
            class_type_lst.append("轩盖")

        # 铸印(1戌入传, 2巳入传, 3卯入传)
        zhuyin_cond1 = ini.B_XU in mission_brch_lst
        zhuyin_cond2 = ini.B_SI in mission_brch_lst
        zhuyin_cond3 = ini.B_MAO in mission_brch_lst
        if zhuyin_cond1 and zhuyin_cond2 and zhuyin_cond3:
            class_type_lst.append("铸印")

        # 斫轮(用神卯, 卯临庚辛申酉)
        zhuolun_cond1 = usage == ini.B_MAO
        zhuolun_earth_brch = ini.get_offset_elem(ini.B_MAO, -offset, ini.brch)
        zhuolun_cond2 = zhuolun_earth_brch in {ini.S_GEN, ini.S_XIN, ini.B_SHEN, ini.B_YOU}
        if zhuolun_cond1 and zhuolun_cond2:
            class_type_lst.append("斫轮")

        # 亨通(用神生日干or三传递生日干or干支各乘帝旺or干支互乘帝旺or干支互乘生神or干支各乘生神or支临干生干)
        hengtong_condA = ini.GEN in ini.phase2phase4relat(usage_phase, day_stem_phase)  # 用神生日干
        # 三传递生
        hengtong_relat_1to2 = ini.phase2phase4relat(mission_phases[0], mission_phases[1])
        hengtong_relat_2to3 = ini.phase2phase4relat(mission_phases[1], mission_phases[2])
        hengtong_relat_3toUSE = ini.phase2phase4relat(mission_phases[2], day_stem_phase)
        hengtong_relat_USEto1 = ini.phase2phase4relat(mission_phases[0], day_stem_phase)
        hengtong_condB_a = all(ini.GEN in r for r in [hengtong_relat_1to2, hengtong_relat_2to3, hengtong_relat_3toUSE])
        hengtong_condB_b = all(ini.BEGEN in r for r in [hengtong_relat_1to2, hengtong_relat_2to3, hengtong_relat_USEto1])
        hengtong_condB = hengtong_condB_a or hengtong_condB_b
        # 干支各乘帝旺
        hengtong_condC_1 = ini.FLOURISH in ini.brch2phase4stage(day_stem_yang, day_stem_phase)
        hengtong_condC_2 = ini.FLOURISH in ini.brch2phase4stage(day_brch_yang, day_brch_phase)
        hengtong_condC = hengtong_condC_1 and hengtong_condC_2
        # 干支互乘帝旺
        hengtong_condD_1 = ini.FLOURISH in ini.brch2phase4stage(day_brch_yang, day_stem_phase)
        hengtong_condD_2 = ini.FLOURISH in ini.brch2phase4stage(day_stem_yang, day_brch_phase)
        hengtong_condD = hengtong_condD_1 and hengtong_condD_2
        # 干支各乘生
        hengtong_condE_1 = ini.GEN in ini.phase2phase4relat(day_stem_yang_phase, day_stem_phase)
        hengtong_condE_2 = ini.GEN in ini.phase2phase4relat(day_brch_yang_phase, day_brch_phase)
        hengtong_condE = hengtong_condE_1 and hengtong_condE_2
        # 干支互乘生
        hengtong_condF_1 = ini.GEN in ini.phase2phase4relat(day_brch_yang_phase, day_stem_phase)
        hengtong_condF_2 = ini.GEN in ini.phase2phase4relat(day_stem_yang_phase, day_brch_phase)
        hengtong_condF = hengtong_condF_1 and hengtong_condF_2
        # 支临干生干
        hengtong_condG_1 = ini.GEN in ini.phase2phase4relat(day_brch_yang_phase, day_stem_phase)
        hengtong_condG_2 = day_stem_yang == day_brch
        hengtong_condG = hengtong_condG_1 and hengtong_condG_2
        if any([hengtong_condA, hengtong_condB, hengtong_condC, hengtong_condD, hengtong_condE, hengtong_condF, hengtong_condG]):
            class_type_lst.append("亨通")

        # 荣华(1{驿马,禄神,贵人}临{干,支,年,命}, 2用神旺相)
        ronghua_cond1 = (ini.GEN in month_relat_usage) or (ini.SAME in month_relat_usage)
        ronghua_cond2_a = {day_horse, daysalary, day_noble} <= {day_stem_yang, day_brch_yang, annual_heaven, birth_heaven}
        ronghua_cond2_b = {day_horse, daysalary, night_noble} <= {day_stem_yang, day_brch_yang, annual_heaven, birth_heaven}
        ronghua_cond2 = ronghua_cond2_a or ronghua_cond2_b
        if ronghua_cond1 and ronghua_cond2:
            class_type_lst.append("荣华")

        # 合欢(1日支上神与用神半合or六合, 2日干与日干上神遁干五合)
        hehuan_conceal_stem = ini.decade2brch4key(decade, class_lst[2][0])
        hehuan_cond1 = ini.PAIR in ini.stem2stem4bind(class_lst[0][0], hehuan_conceal_stem)
        hehuan_cond2_a = ini.UNITE in ini.brch2brch4act(class_lst[2][0], usage)
        hehuan_cond2_b = ini.COMBO in ini.brch2brch4act(class_lst[2][0], usage)
        hehuan_cond2 = hehuan_cond2_a or hehuan_cond2_b
        if hehuan_cond1 and hehuan_cond2:
            class_type_lst.append("合欢")

        # 和美判断(
        #    干合干上神且支合支上神or干合支上神且支合干上神or干上神合支上神or支临干且合干
        #    or干寄宫临支且合支or三传三合且某传合干上神or三传三合且某传合支上神
        # )
        hemei_condA = (ini.COMBO in ini.brch2brch4act(day_live, day_stem_yang)) and (ini.COMBO in ini.brch2brch4act(day_brch, day_brch_yang))
        hemei_condB = (ini.COMBO in ini.brch2brch4act(day_brch, day_stem_yang)) and (ini.COMBO in ini.brch2brch4act(day_live, day_brch_yang))
        hemei_condC = ini.COMBO in ini.brch2brch4act(day_stem_yang, day_brch_yang)
        hemei_condD_a = (day_live == day_brch_yang) and (ini.COMBO in ini.brch2brch4act(day_brch, day_brch_yang))
        hemei_condD_b = (day_brch == day_stem_yang) and (ini.COMBO in ini.brch2brch4act(day_live, day_stem_yang))
        hemei_condD = hemei_condD_a or hemei_condD_b
        hemei_condE_a = ini.check_uniteset(mission_brch_lst) and any(ini.brch2brch4act(day_stem_yang, b) for b in mission_brch_lst)
        hemei_condE_b = ini.check_uniteset(mission_brch_lst) and any(ini.brch2brch4act(day_brch_yang, b) for b in mission_brch_lst)
        hemei_condE = hemei_condE_a or hemei_condE_b
        if any([hemei_condA, hemei_condB, hemei_condC, hemei_condD, hemei_condE]):
            class_type_lst.append("和美")

        # 德庆(1用神为德, 2行年乘德or本命乘德. //德: 天德or月德or日德or支德)
        deqing_cond1 = usage in virtue_set
        deqing_cond2_a = annual_heaven in virtue_set
        deqing_cond2_b = birth_heaven in virtue_set
        deqing_cond2 = deqing_cond2_a or deqing_cond2_b
        if deqing_cond1 and deqing_cond2:
            class_type_lst.append("德庆")

        # 天心(四值地支皆在四课), 回环(三传地支皆在四课), 盘珠(天心且回环)
        is_huihuan = mission_set <= class_set
        is_tianxin = plant_set <= class_set
        is_panzhu = is_huihuan and is_tianxin
        if is_panzhu:
            class_type_lst.append("盘珠")
        elif is_huihuan:
            class_type_lst.append("回环")
        elif is_tianxin:
            class_type_lst.append("天心")

        # 连珠(三传为孟仲季or季仲孟or年月日or日月年)
        lianzhu_rank_idx_lst = [ini.rank.index(ini.brch2rank(b)) for b in mission_brch_lst]
        lianzhu_plant_lst = [year_brch, month_brch, day_brch]
        lianzhu_plant_reserve_lst = [day_brch, year_brch, month_brch]
        lianzhu_condA_a = mission_brch_lst == lianzhu_plant_lst
        lianzhu_condA_b = mission_brch_lst == lianzhu_plant_reserve_lst
        lianzhu_condA = lianzhu_condA_a or lianzhu_condA_b
        lianzhu_condB_a = lianzhu_rank_idx_lst == [ini.rank[i] for i in lianzhu_rank_idx_lst]  # 原代码有问题，此处保持原样
        lianzhu_condB_b = lianzhu_rank_idx_lst == [ini.rank[i] for i in lianzhu_rank_idx_lst[::-1]]
        lianzhu_condB = lianzhu_condB_a or lianzhu_condB_b
        if lianzhu_condA or lianzhu_condB:
            class_type_lst.append("连珠")

        # 连茹(三传地支循环连续  //如亥子丑, 丑子亥)
        if ini.check_continuous(ini.brch, mission_brch_lst):
            class_type_lst.append("连茹")

        # 玄胎(三传地支皆孟)
        if {ini.brch2rank(b) for b in mission_brch_lst} == {ini.SENIOR}:
            class_type_lst.append("玄胎")

        # 励德(贵人临卯or酉), 
        # 蹉跎(励德且日干阴神, 日干阳神, 日支阳神, 日支阴神都在贵人前),
        # 微服(励德且日干阴神, 日干阳神,日支阳神, 日支阴神都在贵人后)
        lide_condA = ini.get_offset_elem(noble_heaven_brch, -offset, ini.brch) == ini.B_YOU
        lide_condB = ini.get_offset_elem(noble_heaven_brch, -offset, ini.brch) == ini.B_MAO
        is_lide = lide_condA or lide_condB
        lide_cond_pro_1 = ini.check_precede(heaven_tpl, noble_heaven_brch, day_brch_yang)
        lide_cond_pro_2 = ini.check_precede(heaven_tpl, noble_heaven_brch, day_brch_yin)
        lide_cond_pro_3 = ini.check_precede(heaven_tpl, noble_heaven_brch, day_stem_yang)
        lide_cond_pro_4 = ini.check_precede(heaven_tpl, noble_heaven_brch, day_stem_yin)
        is_cuotuo = all([lide_cond_pro_1, lide_cond_pro_2, lide_cond_pro_3, lide_cond_pro_4])
        is_weifu = not all([lide_cond_pro_1, lide_cond_pro_2, lide_cond_pro_3, lide_cond_pro_4])
        if is_cuotuo:
            class_type_lst.append("蹉跎")
        elif is_weifu:
            class_type_lst.append("微服")
        elif is_lide:
            class_type_lst.append("励德")

        # 龙战(1卯or酉日, 2用神卯or酉, 3行年临卯or酉)
        longzhan_target_lst = [ini.B_MAO, ini.B_YOU]
        longzhan_cond1 = day_brch in longzhan_target_lst
        longzhan_cond2 = ini.get_offset_elem(annual_brch, -offset, heaven_tpl) in longzhan_target_lst
        longzhan_cond3 = usage in longzhan_target_lst
        if longzhan_cond1 and longzhan_cond2 and longzhan_cond3:
            class_type_lst.append("龙战")

        # 游子(1三传地支为季, 2用神为天马or丁马)
        youzi_cond1 = all(ini.brch2rank(b) == ini.JUNIOR for b in mission_brch_lst)
        youzi_cond2 = mission_brch_lst[0] in [heaven_horse, ding_horse]
        if youzi_cond1 and youzi_cond2:
            class_type_lst.append("游子")

        # 六纯(四课三传皆阳)
        liuchun_item_lst = [b for tpl in class_lst for b in tpl] + mission_brch_lst
        if all(ini.key2polar(item) == ini.YANG for item in liuchun_item_lst):
            class_type_lst.append("六纯")

        # 赘婿(日干寄宫临日支, 日干寄宫克日支, 用神日干寄宫 or 日支临日干, 日干克日支, 用神日支)
        zhuixu_condA_1 = (day_live == day_brch_yang) and (usage == day_live)
        zhuixu_condA_2 = ini.REST in ini.phase2phase4relat(day_live_phase, day_brch_phase)
        zhuixu_condA = zhuixu_condA_1 and zhuixu_condA_2
        zhuixu_condB_1 = (day_brch == day_stem_yang) and (usage == day_brch)
        zhuixu_condB_2 = ini.REST in ini.phase2phase4relat(day_stem_phase, day_brch_phase)
        zhuixu_condB = zhuixu_condB_1 and zhuixu_condB_2
        if zhuixu_condA or zhuixu_condB:
            class_type_lst.append("赘婿")

        # 乱首(日干寄宫临日支, 日支克日干寄宫, 用神日干寄宫 or 日支临日干, 日支克日干, 用神日支)
        luanshou_condA_1 = (day_live == day_brch_yang) and (usage == day_live)
        luanshou_condA_2 = ini.BEREST in ini.phase2phase4relat(day_live_phase, day_brch_phase)
        luanshou_condA = luanshou_condA_1 and luanshou_condA_2
        luanshou_condB_1 = (day_brch == day_stem_yang) and (usage == day_brch)
        luanshou_condB_2 = ini.BEREST in ini.phase2phase4relat(day_stem_phase, day_brch_phase)
        luanshou_condB = luanshou_condB_1 and luanshou_condB_2
        if luanshou_condA or luanshou_condB:
            class_type_lst.append("乱首")

        # 偃蹇(日干寄宫临日支, 日干寄宫生日支, 用神为日干寄宫)
        # 俯就(日干寄宫临日支, 日支生日干寄宫, 用神为日干寄宫)
        # 培本(日干寄宫临日支, 日干寄宫比日支, 用神为日干寄宫)
        daylive_is_usage = (day_live == day_brch_yang) and (usage == day_live)
        yanjian_cond_2 = ini.GEN in ini.phase2phase4relat(day_live_phase, day_brch_phase)
        yanjian = daylive_is_usage and yanjian_cond_2
        fujiu_cond_2 = ini.BEGEN in ini.phase2phase4relat(day_live_phase, day_brch_phase)
        fujiu = daylive_is_usage and fujiu_cond_2
        peiben_cond_2 = ini.SAME in ini.phase2phase4relat(day_live_phase, day_brch_phase)
        peiben = daylive_is_usage and peiben_cond_2 
        if yanjian:
            class_type_lst.append("偃蹇")   
        if fujiu:
            class_type_lst.append("俯就")
        if peiben:
            class_type_lst.append("培本")       

        # 淫泆(1用神酉or卯, 2初传天后or六合)
        # 狡童(1用神酉or卯, 2初传六合 3末传天后)
        # 泆女(1用神酉or卯, 2初传天后 3末传六合)
        usage_in_youmao = usage in [ini.B_MAO, ini.B_YOU]
        yinyi_cond_2 = mission_offical_lst[0] in ["六合", "天后"]
        is_yinyi = usage_in_youmao and yinyi_cond_2
        jiaotong_cond_2 = mission_offical_lst[0] in ["六合"]
        jiaotong_cond_3 = mission_offical_lst[2] in ["天后"]
        is_jiaotong = all([usage_in_youmao , jiaotong_cond_2, jiaotong_cond_3])
        yinv_cond_2 = mission_offical_lst[2] in ["六合"]
        yinv_cond_3 = mission_offical_lst[0] in ["天后"] 
        is_yinv = all([usage_in_youmao , yinv_cond_2, yinv_cond_3])
        if is_jiaotong:
            class_type_lst.append("狡童")
        elif is_yinv:
            class_type_lst.append("泆女")  
        elif is_yinyi:
            class_type_lst.append("淫泆")
        
        # 芜淫(1干上生干, 2支上生支, 3干上克支, 4支上克干)
        wuyin_cond1 = ini.GEN in ini.phase2phase4relat(day_stem_yang_phase, day_stem_phase)
        wuyin_cond2 = ini.GEN in ini.phase2phase4relat(day_brch_yang_phase, day_brch_phase)
        wuyin_cond3 = ini.REST in ini.phase2phase4relat(day_stem_yang_phase, day_brch_phase)
        wuyin_cond4 = ini.REST in ini.phase2phase4relat(day_brch_yang_phase, day_stem_phase)
        is_wuyin = all([wuyin_cond1, wuyin_cond2, wuyin_cond3, wuyin_cond4])
        if is_wuyin:
            class_type_lst.append("芜淫")

        # 斩关(辰临日干or戌临日支or辰临日支or戌临日干)
        zhanguan_condA = day_stem_yang in [ini.B_CHEN, ini.B_XU] and usage == day_stem_yang
        zhanguan_condB = day_brch_yang in [ini.B_CHEN, ini.B_XU] and usage == day_brch_yang
        is_zhanguan = zhanguan_condA or zhanguan_condB
        if is_zhanguan:
            class_type_lst.append("斩关")
        
        # 闭口(旬尾乘旬首且旬尾发用or玄武乘旬首且旬首发用or玄武乘旬首乘神且旬首乘神发用)
        end_brch = ini.decade2brch4key(decade, ini.S_GUI)
        start_brch = ini.decade2brch4key(decade, ini.S_JIA)
        bikou_condA_1 = ini.get_offset_elem(start_brch, offset, ini.brch) == end_brch
        bikou_condA_2 = usage == end_brch
        bikou_condA = bikou_condA_1 and bikou_condA_2
        bikou_condB_1 = offical_tpl.index("玄武") == heaven_tpl.index(start_brch)
        bikou_condB_2 = usage == start_brch
        bikou_condB = bikou_condB_1 and bikou_condB_2
        bikou_condC_1 = ini.get_offset_elem(start_brch, offset, ini.brch) == usage
        bikou_condC_2 = heaven_tpl.index(usage) == offical_tpl.index("玄武")
        bikou_condC = bikou_condC_1 and bikou_condC_2
        is_bikou =  any([bikou_condA, bikou_condB, bikou_condC])
        if is_bikou:
            class_type_lst.append("闭口")

        # 孤寡()

        # 三交(1日支为仲, 2仲乘仲, 3三传皆仲 4太阴乘仲or六合乘仲)
        sanjiao_cond1 = {[ini.brch2rank(b) for b in [day_brch, day_brch_yang] + mission_brch_lst]} == {ini.MIDDLE}
        sanjiao_cond2_a = ini.brch2rank(heaven_tpl[offical_tpl.index("太阴")]) == ini.MIDDLE
        sanjiao_cond2_b = ini.brch2rank(heaven_tpl[offical_tpl.index("六合")]) == ini.MIDDLE
        sanjiao_cond2 = sanjiao_cond2_a or sanjiao_cond2_b
        is_sanjiao = sanjiao_cond1 and sanjiao_cond1
        if is_sanjiao:
            class_type_lst.append("三交")

        # 三阴(1用神囚死, 2初传为白虎or玄武, 3天将逆排, 4日干寄宫在贵人后 5 日支在贵人后)
        sanyin_cond1 = not is_forward
        sanyin_cond2 = not ini.check_precede(heaven_tpl, noble_heaven_brch, day_brch)
        sanyin_cond3 = not ini.check_precede(heaven_tpl, noble_heaven_brch, day_live)
        sanyin_cond4 = mission_offical_lst[0] in ["白虎","玄武"]
        sanyin_cond5 = ini.REST in month_relat_usage or ini.BEREST in month_relat_usage
        is_sanyin = all([sanyin_cond1, sanyin_cond2, sanyin_cond3, sanyin_cond4, sanyin_cond5])
        if is_sanyin:
            class_type_lst.append("三阴")

        #九丑(
        #1.戊子, 戊午, 壬子, 壬午, 乙卯, 乙酉, 巳卯, 巳酉, 辛卯, 辛酉日 
        #2.时支为仲 3.丑临日支or丑临日干且用神为丑 4.丑临仲
        #)
        jiuchou_cond1 = day_stem + day_brch in ["戊子, 戊午, 壬子, 壬午, 乙卯, 乙酉, 巳卯, 巳酉, 辛卯, 辛酉"]
        jiuchou_cond2 = ini.brch2rank(hour_brch) == ini.MIDDLE
        jiuchou_cond3_a = day_brch_yang == ini.B_CHOU and ini.brch2rank(day_brch) == ini.MIDDLE
        jiuchou_cond3_b = day_stem_yang == ini.B_CHOU and usage == ini.B_CHOU and ini.brch2rank(day_live) == ini.MIDDLE
        jiuchou_cond3 = jiuchou_cond3_b and jiuchou_cond3_a
        is_jiuchou = all([jiuchou_cond3, jiuchou_cond2, jiuchou_cond1])
        if is_jiuchou:
            class_type_lst.append("九丑")
        
        #度厄(四课三下贼上or三上克下)
        rest_1 = ini.phase2phase4relat(day_stem_phase, day_stem_yang_phase) 
        rest_2 = ini.phase2phase4relat(day_stem_yang_phase, day_stem_yin_phase) 
        rest_3 = ini.phase2phase4relat(day_brch_phase, day_brch_yang_phase)
        rest_4 = ini.phase2phase4relat(day_brch_yang_phase, day_brch_yin_phase)
        rest_lst = [rest_1, rest_2, rest_3, rest_4]
        due_condA = rest_lst.count(ini.REST) == 3
        due_condB = rest_lst.count(ini.BEREST) == 3
        is_due = due_condA or due_condB
        if is_due:
            class_type_lst.append("度厄")

        # 无禄(四课四上克下) 绝嗣(四课四下克上)
        is_juesi = rest_lst.count(ini.REST) == 4
        is_wulu = rest_lst.count(ini.BEREST) == 4
        if is_juesi:
            class_type_lst.append("绝嗣")
        if is_wulu:
            class_type_lst.append("无禄")
        
        # 天网(1时支克日干, 2用神克日干)
        tianwang_cond_1 = ini.REST in ini.phase2phase4relat(hour_brch_phase, day_stem_phase)
        tianwang_cond_2 = ini.REST in ini.phase2phase4relat(usage_phase, day_stem_phase)        
        is_tianwang = tianwang_cond_1 and tianwang_cond_2
        if is_tianwang:
            class_type_lst.append("天网")

        # 天狱(1用神囚死, 2辰临日干长生地支, 3用神墓日干)
        tianyu_cond_1 = month_relat_usage in [ini.REST, ini.BEREST] 
        sprout_brch = ini.brch2stem4attach(ini.SPROUT, day_stem)
        tianyu_cond_2 = ini.get_offset_elem(ini.B_CHEN, -offset, heaven_tpl) == sprout_brch
        tianyu_cond_3 = ini.brch2stem4attach(ini.GRAVE, day_stem) == usage
        is_tianyu = all([tianyu_cond_1, tianyu_cond_2, tianyu_cond_3])
        if is_tianyu:
            class_type_lst.append("天狱")

        # 天祸(1立春or立夏or立秋or立冬日, 日干寄宫or日支-临or乘-昨日干寄宫or昨日支)
        yday_stem = ini.get_offset_elem(day_stem, -1, ini.stem)
        yday_brch = ini.get_offset_elem(day_brch, -1, ini.brch)
        yday_live = ini.brch2stem4attach(ini.LIVE, yday_stem)
        tianhuo_cond1 = any([
            ini.get_offset_elem(yday_live, offset, ini.brch) in [day_brch, day_live],
            ini.get_offset_elem(yday_brch, offset, ini.brch) in [day_brch, day_live],
            ini.get_offset_elem(day_live, offset, ini.brch) in [yday_brch, yday_live],
            ini.get_offset_elem(day_brch, offset, ini.brch) in [yday_brch, yday_live]
        ])
        tianhuo_cond2 = any([
            lichun_four_pillar[:6] == four_pillar_lst[:6], 
            lixia_four_pillar[:6] == four_pillar_lst[:6], 
            liqiu_four_pillar[:6] == four_pillar_lst[:6], 
            lidong_four_pillar[:6] == four_pillar_lst[:6], 
        ])
        is_tianhuo = all([tianhuo_cond1, tianhuo_cond2])
        if is_tianhuo:
            class_type_lst.append("天祸")

        # 天寇(1.四离日(春分, 夏至, 秋分, 冬至各前一天), 2.月宿加日支)
        chunfen_yday_four_pillar = chunfen_four_pillar
        xiazhi_yday_four_pillar = xiazhi_four_pillar
        qiufen_yday_four_pillar = qiufen_four_pillar
        dongzhi_yday_four_pillar = dongzhi_four_pillar
        chunfen_yday_four_pillar[4, 6] = [
    ini.get_offset_elem(chunfen_four_pillar[4], -1, ini.stem), ini.get_offset_elsm(chunfen_four_pillar[5], -1, ini.brch)]
        xiazhi_yday_four_pillar[4, 6] = [
    ini.get_offset_elem(xiazhi_four_pillar[4], -1, ini.stem), ini.get_offset_elsm(xiazhi_four_pillar[5], -1, ini.brch)]
        qiufen_yday_four_pillar[4, 6] = [
    ini.get_offset_elem(qiufen_four_pillar[4], -1, ini.stem), ini.get_offset_elsm(qiufen_four_pillar[5], -1, ini.brch)]
        dongzhi_yday_four_pillar[4, 6] = [
    ini.get_offset_elem(dongzhi_four_pillar[4], -1, ini.stem), ini.get_offset_elsm(dongzhi_four_pillar[5], -1, ini.brch)]
        tiankou_cond1 = any([
            chunfen_yday_four_pillar[:6] == four_pillar_lst[:6], 
            xiazhi_yday_four_pillar[:6] == four_pillar_lst[:6], 
            qiufen_yday_four_pillar[:6] == four_pillar_lst[:6], 
            dongzhi_yday_four_pillar[:6] == four_pillar_lst[:6], 
        ])
        tiankou_cond2 = None# !!!!!!!!!!!!!!!!!!!!!!!!!!
        ##!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

    


    def get_six_water_result(self, data_time=None, pillar_tpl=None, general_brch=None, birth_brch=None, is_male=None):
        """
        大六壬手动测试接口：输入月将、时支、日干支，输出四课列表和最终用神
        :param general_brch: 月将地支（必填，如"寅""辰"）
        :param hour_brch: 时地支（必填，如"午""亥"）
        :param day_pillar: 日干支（可选，默认"甲子"，格式如"甲子""乙酉"）
        :return: dict - 包含四课列表、用神、计算过程关键信息
        """
        # 1. 输入校验
        if day_stem not in ini.stem:
            return {"error": f"日天干{day_stem}无效！有效天干：{ini.stem}"}
        if day_brch not in ini.brch:
            return {"error": f"日地支{day_brch}无效！有效地支：{ini.brch}"}
        if general_brch not in ini.brch:
            return {"error": f"月将{general_brch}无效！有效地支：{ini.brch}"}
        if hour_brch not in ini.brch:
            return {"error": f"时支{hour_brch}无效！有效地支：{ini.brch}"}
        if birth_brch not in ini.brch:
            return {"error": f"命支{birth_brch}无效！有效地支：{ini.brch}"}
        if isinstance(is_male, bool) != True:
            return {"error": f"性别{is_male}无效！有效值：True/False"}
        
        term_datatime_lst = []
        if data_time:
            (year_stem, year_brch, 
            month_stem, month_brch,
            day_stem, day_brch,
            hour_stem, hour_brch) = ini.get_four_pillar(data_time)
            term_datatime_lst = [ini.get_term_datetime(data_time.year, term) for term in ini.TERM]
    
        elif pillar_tpl:
            (year_stem, year_brch, 
            month_stem, month_brch,
            day_stem, day_brch,
            hour_stem, hour_brch) = pillar_tpl
        else:
            raise ValueError("参数错误!请提供data_time或pillar_tpl")

        if birth_brch and is_male:
            annual_brch = ini.get_annual_brch(birth_brch, is_male, year_brch)

        # 2. 计算核心偏移量
        offset = ini._get_offset(general_brch, hour_brch, ini.brch)
        if offset is None:
            return {"error": "偏移量计算失败！"} 
        earth_brch_tpl = ini.brch
        heaven_start_brch = ini.get_offset_elem(earth_brch_tpl[0], offset, earth_brch_tpl)   
        heaven_tpl = ini.rotate(ini.brch, heaven_start_brch)
        is_forward, offical_tpl = self.get_offical_tpl(day_stem, hour_brch, heaven_tpl)
        day_live = ini.brch2stem4attach(ini.LIVE, day_stem)[0]
        class_lst = self.get_class_lst(day_stem, day_brch, offset)
        if class_lst is None:
            return {"error": "四课计算失败！"}
        mission_brch_lst = self.get_mission_brch_lst(class_lst, offset)
        mission_stem_lst = self.get_mission_stem_lst(mission_brch_lst)
        mission_offical_lst = self.get_mission_offical_lst(mission_brch_lst, heaven_tpl, offical_tpl)
        mission_relative_lst = self.get_mission_relative_lst(mission_brch_lst, day_brch)
        noble_heaven_brch = ini.get_nobleman(day_stem, hour_brch)[0]  # 获取贵人天盘
        pattren_lst = self.get_pattern_lst(self,
hour_brch, general_brch, day_stem, day_brch, year_brch, month_brch, annual_brch, birth_brch,
day_live, offset, heaven_tpl, is_forward, offical_tpl, noble_heaven_brch,
class_lst, usage, mission_brch_lst, mission_offical_lst, mission_relative_lst
        )

        result = {
            "输入参数": {
                "日干": day_stem,
                "日支": day_brch,
                "时支": hour_brch,
                "月将": general_brch,
                "计算偏移量": offset
            },
            "四课列表": {
                "第一课（干阳）": class_lst[0],
                "第二课（干阴）": class_lst[1],
                "第三课（支阳）": class_lst[2],
                "第四课（支阴）": class_lst[3]
            },
            "三传地支": mission_brch_lst if mission_brch_lst else "未获取三传地支",
            "三传遁干": mission_stem_lst if mission_stem_lst else "未获取三传遁干",
            "三传天将": mission_offical_lst if mission_offical_lst else "未获取三传天将",
            "三传六亲": mission_relative_lst if mission_relative_lst else "未获取三传六亲",
            "天盘地支": heaven_tpl,  
            "天将顺序": offical_tpl,    
            "格局": pattren_lst   
        }
        return result

if __name__ == "__main__":
    ic = sixWaterBulider()
    print("\n【check_sanyang 测试】")
    print("="*60)

    # 准备测试用的环形序列（天盘地支顺序，这里使用标准十二地支环）
    heaven_tpl = ini.brch  # 假设天盘顺序与地盘一致（简化测试）

    # 定义 check_predece 别名（如果原类中未定义，则使用之前实现的 is_before_in_ring）

    # 测试用例列表：每个用例为 (描述, is_forward, day_live, day_brch, noble_heaven_brch, usage, general_brch)
    test_cases = [
        # 用例1：全部满足（贵人顺行，日支和日干寄宫均在贵人前，月将与用神相同）
        ("全满足-同", True, '寅', '子', '丑', '甲', '寅'),
        # 用例2：全部满足（月生用神）
        ("全满足-生", True, '寅', '子', '丑', '丙', '巳'),
        # 用例3：贵人逆行（cond1=False）
        ("贵人逆行", False, '寅', '子', '丑', '甲', '寅'),
        # 用例4：仅日支在贵人前，日干寄宫在后
        ("仅日支在前", True, '午', '子', '丑', '甲', '寅'),
        # 用例5：仅日干寄宫在贵人前，日支在后
        ("仅日干在前", True, '寅', '午', '丑', '甲', '寅'),
        # 用例6：两者均在贵人后
        ("两者均后", True, '午', '未', '丑', '甲', '寅'),
        # 用例7：月将与用神关系为克（我克）
        ("用神克月", True, '寅', '子', '丑', '庚', '寅'),  # 庚金克寅木
        # 用例8：月将与用神关系为被克
        ("月克用神", True, '寅', '子', '丑', '木', '金'),  # 金克木（假设木火等已定义）
        # 用例9：距离正好半圈（相冲）应视为后
        ("贵人午，日支子（相冲）", True, '寅', '子', '午', '甲', '寅'),
        # 用例10：贵人子，日支午（相冲）同样视为后
        ("贵人子，日支午（相冲）", True, '寅', '午', '子', '甲', '寅'),
    ]

    for desc, is_forward, day_live, day_brch, noble, usage, general in test_cases:
        try:
            result = ic.check_sanyang(
                is_forward=is_forward,
                day_live=day_live,
                day_brch=day_brch,
                heaven_tpl=heaven_tpl,
                noble_heaven_brch=noble,
                usage=usage,
                general_brch=general
            )
            print(f"{desc:20} → is_forward={is_forward}, "
                f"day_live={day_live}, day_brch={day_brch}, noble={noble}, "
                f"usage={usage}, general={general} → 结果: {result}")
        except Exception as e:
            print(f"{desc:20} → 出错: {e}")

    print("="*60)
    # ========== 九宗门课例规则验证测试（增强版）==========
    print("\n\n=== 九宗门课例规则验证测试（增强版）===")
    print("="*60)
    print("丑的刑关系:", ini.brch2brch4act('丑', ini.PUNISH))
    test_cases_rules = [
        # 1. 贼克 - 重审课 (下克上) [citation:3]
        # 寅将亥时，丙戌日。四课：丙-申、申-亥、戌-丑、丑-辰。申被丙克（下克上），初传申，中传亥，末传寅
        {
            "type": "重审课",
            "general": "寅",
            "hour": "亥",
            "day": "丙戌",
            "expected_first": "申",
            "expected_second": "亥",
            "expected_third": "寅",
            "desc": "丙戌日寅将亥时，重审课（一下克上）"
        },
        
        # 2. 贼克 - 元首课 (上克下) [citation:3]
        # 寅将午时，丁丑日。四课：丁-巳、巳-丑、丑-酉、酉-巳。巳克酉（上克下），初传巳，中传丑，末传酉
        {
            "type": "元首课",
            "general": "寅",
            "hour": "午",
            "day": "丁丑",
            "expected_first": "巳",
            "expected_second": "丑",
            "expected_third": "酉",
            "desc": "丁丑日寅将午时，元首课（一上克下）"
        },
        
        # 3. 比用课 [citation:3]
        # 戌将亥时，壬辰日。四课：壬-戌、戌-酉、辰-卯、卯-寅。戌克壬（阳克阳）、卯克辰（阴克阴），壬阳取阳戌
        {
            "type": "比用课",
            "general": "戌",
            "hour": "亥",
            "day": "壬辰",
            "expected_first": "戌",
            "expected_second": "酉",
            "expected_third": "申",
            "desc": "壬辰日戌将亥时，比用课（阳日取阳克）"
        },
        
        # 4. 涉害课 [citation:10]
        # 正月丁卯日亥将丑时。涉害深浅取用，初传亥，中传酉，末传未
        {
            "type": "涉害课",
            "general": "亥",
            "hour": "丑",
            "day": "丁卯",
            "expected_first": "丑",
            "expected_second": "亥",
            "expected_third": "酉",
            "desc": "丁卯日亥将丑时，涉害课（亥涉害最深发用）"
        },
        
        # 5. 遥克 - 蒿矢课 (神克干) [citation:6]
        # 巳将寅时，壬辰日。四课无克，未戌遥克壬，取戌（阳日阳神）
        {
            "type": "蒿矢课",
            "general": "巳",
            "hour": "寅",
            "day": "壬辰",
            "expected_first": "戌",
            "expected_second": "丑",
            "expected_third": "辰",
            "desc": "壬辰日巳将寅时，蒿矢课（神克干）"
        },
        
        # 6. 遥克 - 弹射课 (干克神) [citation:6]
        # 亥将申时，庚戌日。四课无克，庚克寅，取寅
        {
            "type": "弹射课",
            "general": "亥",
            "hour": "申",
            "day": "庚戌",
            "expected_first": "寅",
            "expected_second": "巳",
            "expected_third": "申",
            "desc": "庚戌日亥将申时，弹射课（干克神）"
        },
        
        # 7. 昴星 - 虎视格 (阳日) [citation:6]
        # 辰将子时，戊寅日。无克无遥，阳日取地盘酉上神
        {
            "type": "昴星虎视",
            "general": "辰",
            "hour": "子",
            "day": "戊寅",
            "expected_first": "丑",
            "expected_second": "午",
            "expected_third": "酉",
            "desc": "戊寅日辰将子时，昴星虎视格"
        },
        
        # 8. 昴星 - 冬蛇掩目格 (阴日) [citation:6]
        # 巳将寅时，丁亥日。无克无遥，阴日取天盘酉下神
        {
            "type": "昴星掩目",
            "general": "巳",
            "hour": "寅",
            "day": "丁亥",
            "expected_first": "午",
            "expected_second": "戌",
            "expected_third": "寅",
            "desc": "丁亥日巳将寅时，昴星冬蛇掩目格"
        },
        
        # 9. 别责 - 刚日 [citation:6]
        # 午将未时，丙午日。干合神亥发用
        {
            "type": "别责刚日",
            "general": "午",
            "hour": "未",
            "day": "丙午",
            "expected_first": "卯",
            "expected_second": "寅",
            "expected_third": "丑",
            "desc": "丙午日午将未时，别责刚日"
        },
        
        # 10. 别责 - 柔日 [citation:6]
        # 申将酉时，辛酉日。支前三合丑发用
        {
            "type": "别责柔日",
            "general": "申",
            "hour": "酉",
            "day": "辛酉",
            "expected_first": "丑",
            "expected_second": "酉",
            "expected_third": "酉",
            "desc": "辛酉日申将酉时，别责柔日"
        },
        
        # 11. 八专 - 阳日 [citation:6]
        # 寅将巳时，甲寅日。干上亥顺数三位得丑
        {
            "type": "八专阳日",
            "general": "寅",
            "hour": "巳",
            "day": "甲寅",
            "expected_first": "丑",
            "expected_second": "亥",
            "expected_third": "亥",
            "desc": "甲寅日寅将巳时，八专阳日"
        },
        
        # 12. 八专 - 阴日 [citation:6]
        # 巳将寅时，丁未日。第四课上神丑逆数三位得亥
        {
            "type": "八专阴日",
            "general": "巳",
            "hour": "寅",
            "day": "丁未",
            "expected_first": "亥",
            "expected_second": "戌",
            "expected_third": "戌",
            "desc": "丁未日巳将寅时，八专阴日"
        },
        
        # 13. 伏吟 - 有克 [citation:4]
        # 午将午时，癸未日。有克取丑
        {
            "type": "伏吟有克",
            "general": "午",
            "hour": "午",
            "day": "癸未",
            "expected_first": "丑",
            "expected_second": "戌",
            "expected_third": "未",
            "desc": "癸未日午将午时，伏吟有克"
        },
        
        # 14. 伏吟 - 无克刚日 [citation:4]
        # 午将午时，庚辰日。无克取干上神申
        {
            "type": "伏吟刚日",
            "general": "午",
            "hour": "午",
            "day": "庚辰",
            "expected_first": "申",
            "expected_second": "寅",
            "expected_third": "巳",
            "desc": "庚辰日午将午时，伏吟无克刚日"
        },
        
        # 15. 伏吟 - 无克阴日 [citation:4]
        # 子将子时，辛巳日。无克取支上神巳
        {
            "type": "伏吟阴日",
            "general": "子",
            "hour": "子",
            "day": "辛巳",
            "expected_first": "巳",
            "expected_second": "申",
            "expected_third": "寅",
            "desc": "辛巳日子将子时，伏吟无克阴日"
        },
        
        # 16. 伏吟 - 初传自刑 [citation:4]
        # 巳将巳时，己亥日。亥自刑，取干上神未为中传
        {
            "type": "伏吟自刑",
            "general": "巳",
            "hour": "巳",
            "day": "己亥",
            "expected_first": "亥",
            "expected_second": "未",
            "expected_third": "丑",
            "desc": "己亥日巳将巳时，伏吟初传自刑（杜传格）"
        },
        
        # 17. 反吟 - 有克 [citation:4]
        # 申将寅时，庚戌日。返吟有克，取寅
        {
            "type": "反吟有克",
            "general": "申",
            "hour": "寅",
            "day": "庚戌",
            "expected_first": "寅",
            "expected_second": "申",
            "expected_third": "寅",
            "desc": "庚戌日申将寅时，反吟有克"
        },
        
        # 18. 反吟 - 无克（井栏射格） [citation:4]
        # 亥将巳时，辛丑日。丑日用登明亥为马
        {
            "type": "反吟无克",
            "general": "亥",
            "hour": "巳",
            "day": "辛丑",
            "expected_first": "亥",
            "expected_second": "未",
            "expected_third": "辰",
            "desc": "辛丑日亥将巳时，反吟无克（井栏射格）"
        },
        
        # 19. 全局课 - 润下格 (申子辰水局) [citation:1]
        # 具体案例：甲子日丑时子将
        {
            "type": "",
            "general": "子",
            "hour": "丑",
            "day": "甲子",
            "expected_first": "子",
            "expected_second": "亥",
            "expected_third": "戌",
            "desc": "甲子日子将丑时"
        },
        
        # 20. 全局课 - 炎上格 (寅午戌火局) [citation:1]
        # 具体案例：丙午日午将未时
        {
            "type": "",
            "general": "午",
            "hour": "未",
            "day": "丙午",
            "expected_first": "卯",
            "expected_second": "寅",
            "expected_third": "丑",
            "desc": "丙午日午将未时"
        }
    ]

    print(f"共 {len(test_cases_rules)} 个课例待验证（含完整三传）\n")

    for i, case in enumerate(test_cases_rules, 1):
        result = ic.get_six_water_result(case["general"], case["hour"], case["day"])
        actual = result.get("最终用神", "无")
        
        # 检查完整三传
        if actual and len(actual) == 3:
            actual_first, actual_second, actual_third = actual
            
            # 验证初传
            first_status = "✓" if actual_first == case["expected_first"] else "✗"
            # 验证中传
            second_status = "✓" if actual_second == case["expected_second"] else "✗"
            # 验证末传
            third_status = "✓" if actual_third == case["expected_third"] else "✗"
            
            overall_status = "✓" if (first_status == second_status == third_status == "✓") else "✗"
            
            print(f"{overall_status} 用例{i}: {case['type']}")
            print(f"   输入:  日={case['day']}, 时支={case['hour']},月将={case['general']}")
            print(f"   预期三传: ({case['expected_first']}, {case['expected_second']}, {case['expected_third']})")
            print(f"   实际三传: ({actual_first}, {actual_second}, {actual_third})")
            print(f"   验证: 初传{first_status} 中传{second_status} 末传{third_status}")
            print(f"   说明: {case['desc']}")
            
            if overall_status == "✗":
                print(f"   【警告】结果不符合预期！")
            
            # 打印四课辅助观察
            print(f"   四课: {result['四课列表']['第一课（干阳）']} {result['四课列表']['第二课（干阴）']} {result['四课列表']['第三课（支阳）']} {result['四课列表']['第四课（支阴）']}")
            print(f"   天盘: {result['天盘地支']}")   # 新增
            print(f"   天将: {result['天将顺序']}")   # 新增
            print(f"   三阳: {result['三阳']}")
        else:
            print(f"✗ 用例{i}: {case['type']} - 返回用神格式异常: {actual}")
            print()


    print("="*60)                             
