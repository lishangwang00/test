# -*- coding: utf-8 -*-
import sys
import time
import pyautogui
sys.stdout.reconfigure(encoding='utf-8') 
from initial import IniConfig
ini = IniConfig() 

class assignBuilder:   
    def get_l_base_lst(self, ininum_or_bin, state, hexabin, fly_palace_phase, 
month_phase, day_phase, year_phase, hour_phase,
month_brch, day_brch, year_brch, hour_brch,
day_stem, decade_vacat
):
        """三级方法: 封装'爻'通用信息dict"""
        l_yy_lst = [ini.key2polar(num, state=state)  for num in ininum_or_bin]
        l_mot_lst = ini._get_mot_lst(ininum_or_bin, state)
        l_stem_lst, l_brch_lst = ini.get_assign_lst(hexabin)
        l_phase_lst = [ini.key2phase(brch) for brch in l_brch_lst]
        l_relative_lst = [ini.relative[ini.relat.index(ini.phase2phase4relat(fly_palace_phase, phase)[0])] for phase in l_phase_lst]
        
        # 月日
        l_relat_month_lst = [ini.phase2phase4relat(month_phase, phase) for phase in l_phase_lst]
        l_relat_day_lst = [ini.phase2phase4relat(day_phase, phase) for phase in l_phase_lst]
        l_act_month_lst = [ini.brch2brch4act(month_brch, brch) for brch in l_brch_lst]
        l_act_day_lst = [ini.brch2brch4act(day_brch, brch) for brch in l_brch_lst]
        l_stage_month_lst = [ini.brch2phase4stage(month_brch, phase) for phase in l_phase_lst]
        l_stage_day_lst = [ini.brch2phase4stage(day_brch, phase) for phase in l_phase_lst]
        
        # 年时
        l_relat_year_lst = [ini.phase2phase4relat(year_phase, phase) for phase in l_phase_lst]
        l_relat_hour_lst = [ini.phase2phase4relat(hour_phase, phase) for phase in l_phase_lst]
        l_act_year_lst = [ini.brch2brch4act(year_brch, brch) for brch in l_brch_lst]
        l_act_hour_lst = [ini.brch2brch4act(hour_brch, brch) for brch in l_brch_lst]
        l_stage_year_lst = [ini.brch2phase4stage(year_brch, phase) for phase in l_phase_lst]
        l_stage_hour_lst = [ini.brch2phase4stage(hour_brch, phase) for phase in l_phase_lst]
        
        l_vacat_lst = [ini.check_vacat(brch, decade_vacat) for brch in l_brch_lst]
        l_animal_lst = ini._get_animal_lst(day_stem)
        
        return {
            "polar": l_yy_lst,
            "mot": l_mot_lst,
            "stem": l_stem_lst,
            "brch": l_brch_lst,
            "phase": l_phase_lst,
            "relative": l_relative_lst,
            "relat_month": l_relat_month_lst,
            "relat_day": l_relat_day_lst,
            "relat_year": l_relat_year_lst,  
            "relat_hour": l_relat_hour_lst,  
            "act_month": l_act_month_lst,
            "act_day": l_act_day_lst,
            "act_year": l_act_year_lst,       
            "act_hour": l_act_hour_lst,       
            "stage_month": l_stage_month_lst,
            "stage_day": l_stage_day_lst,
            "stage_year": l_stage_year_lst, 
            "stage_hour": l_stage_hour_lst, 
            "vacat": l_vacat_lst,
            "animal": l_animal_lst
        }
    
    def _build_line_info(self, typ, i_base, host_pos, spond_pos,
                        month_brch, day_brch, xfrm_base, fly_base
):
        """二级方法: 获取'爻'特有信息，封装'爻'全部信息dict"""
        line_info_list = []
        move_idx_lst = [idx for idx, m in enumerate(fly_base["mot"]) if m == "动"] if fly_base is not None else []
        move_brch_lst = [fly_base["brch"][i] for i in move_idx_lst] if fly_base is not None else []
        for idx, pos in enumerate(ini.pos):
            flood = ini._get_flood_lst(pos)

            check_punish_brch_lst = [month_brch, day_brch]
            check_union_brch_lst = [month_brch, day_brch]
            relat_muta = act_muta = stage_muta = relat_fly = act_fly = stage_fly = None
            relat_mov_lst = act_mov_lst = stage_mov_lst = []
            if typ == 'fly':
                check_punish_brch_lst.extend(move_brch_lst)
                check_union_brch_lst.extend(move_brch_lst)
                other_move_idx = [i for i in move_idx_lst if i != idx]
                if other_move_idx:
                    relat_mov_lst = [ini.phase2phase4relat(fly_base["phase"][mov_idx], i_base["phase"][idx]) for mov_idx in other_move_idx]
                    act_mov_lst = [ini.brch2brch4act(fly_base["brch"][mov_idx], i_base["brch"][idx]) for mov_idx in other_move_idx]
                    stage_mov_lst = [ini.brch2phase4stage(fly_base["brch"][mov_idx], i_base["phase"][idx]) for mov_idx in other_move_idx]
            if i_base["mot"][idx] == "动" and typ == 'fly':
                relat_muta = ini.phase2phase4relat(xfrm_base["phase"][idx], i_base["phase"][idx])
                act_muta = ini.brch2brch4act(xfrm_base["brch"][idx], i_base["brch"][idx])
                stage_muta = ini.brch2phase4stage(xfrm_base["brch"][idx], i_base["phase"][idx])
                check_punish_brch_lst.append(xfrm_base["brch"][idx])
                check_union_brch_lst.append(xfrm_base["brch"][idx])
            if i_base["mot"][idx] == "藏":
                relat_fly = ini.phase2phase4relat(fly_base["phase"][idx], i_base["phase"][idx])
                act_fly = ini.brch2brch4act(fly_base["brch"][idx], i_base["brch"][idx])
                stage_fly = ini.brch2phase4stage(fly_base["brch"][idx], i_base["phase"][idx])
                check_punish_brch_lst.append(fly_base["brch"][idx])

            line_punish = ini.check_punishset(i_base["brch"][idx], check_punish_brch_lst)
            line_union = ini.check_uniteset(i_base["brch"][idx], check_union_brch_lst)
            line_info_list.append({
                "idx": idx,
                "typ": typ,
                "hex_pos": flood,
                "line_pos": pos,
                "polar": i_base["polar"][idx],
                "mot": i_base["mot"][idx],
                "host": pos == host_pos,
                "spond": pos == spond_pos,
                "assign_stem": i_base["stem"][idx],
                "assign_brch": i_base["brch"][idx],
                "relative": i_base["relative"][idx],

                "relat_mov": relat_mov_lst,
                "act_mov": act_mov_lst,
                "stage_mov": stage_mov_lst,

                "relat_muta": relat_muta,
                "act_muta": act_muta,
                "stage_muta": stage_muta,

                "relat_fly": relat_fly,
                "act_fly": act_fly,
                "stage_fly": stage_fly,

                "relat_month": i_base["relat_month"][idx],
                "act_month": i_base["act_month"][idx],
                "stage_month": i_base["stage_month"][idx],

                "relat_day": i_base["relat_day"][idx],
                "act_day": i_base["act_day"][idx],
                "stage_day": i_base["stage_day"][idx],

                "relat_year": i_base["relat_year"][idx],
                "act_year": i_base["act_year"][idx],
                "stage_year": i_base["stage_year"][idx],

                "relat_hour": i_base["relat_hour"][idx],
                "act_hour": i_base["act_hour"][idx],
                "stage_hour": i_base["stage_hour"][idx],

                "vacat": i_base["vacat"][idx],
                "animal": i_base["animal"][idx],

                "punish": line_punish,
                "union": line_union
            })
        return line_info_list
    
    
    def _get_trigram_base(self, typ, hexabin, month_brch):
        """三级方法: 获取'八卦'通用信息dict"""
        in_bin, up_bin= hexabin[:3], hexabin[3:]
        in_idx, up_idx = ini.palace_bin.index(in_bin), ini.palace_bin.index(up_bin)
        inner, upper = ini.palace[in_idx], ini.palace[up_idx]         
        tri_name_lst = [f"{trigram}{'卦'}" for trigram in [inner, upper]]
        tri_yy_lst = [ini.key2polar(trigram)  for trigram in [inner, upper]]                                                
        tri_phase_lst = [ini.key2phase(trigram) for trigram in [inner, upper]]
        tri_pheno_lst = [ini.brch2trigram4pheno(month_brch, trigram) for trigram in [inner, upper]]       
        tri_stem_tpl_lst = [ini.get_assign_lst(hexabin)[0][0:3], ini.get_assign_lst(hexabin)[0][3:]] 
        tri_brch_tpl_lst = [ini.get_assign_lst(hexabin)[1][0:3], ini.get_assign_lst(hexabin)[1][3:]] 
        tri_base = {
        "typ": typ,
        "name": tri_name_lst,
        "polar": tri_yy_lst,
        "phase": tri_phase_lst,
        "pheno": tri_pheno_lst,
        "stem_tpl":tri_stem_tpl_lst,
        "brch_tpl":tri_brch_tpl_lst
}
        return tri_base
    def _build_trigram_info(self, typ, i_base, xfrm_base):
        """二级方法: 获取'八卦'特有信息，封装'八卦'通用信息dict_lst"""
        tri_info_lst = []
        act_inner = ini.brch2brch4act(xfrm_base["brch_tpl"][0][0], i_base["brch_tpl"][0][0]) if typ == 'fly' else None
        act_upper = ini.brch2brch4act(xfrm_base["brch_tpl"][1][0], i_base["brch_tpl"][1][0]) if typ == 'fly' else None
        for idx, flood in enumerate(ini.flood):
            tri_info_lst.append({
                "idx": idx,
                "typ": typ,
                "flood": flood,
                "name": i_base["name"][idx],
                "polar": i_base["polar"][idx],
                "phase": i_base["phase"][idx],
                "pheno": i_base["pheno"][idx],
                "stem_tpl": i_base["stem_tpl"][idx],
                "brch_tpl": i_base["brch_tpl"][idx],
                "act": act_inner if idx == 0 else act_upper
        })  
        return tri_info_lst
    
    def _get_hexa_base(self, ininum):
        """三级方法: 获取64卦通用信息dict"""
        trans_fly = str.maketrans({"6": "0", "9": "1", "7": "1", "8": "0"})
        trans_xfrm = str.maketrans({"6": "1", "9": "0", "7": "1", "8": "0"})
        fly_bin = ininum.translate(trans_fly)
        xfrm_bin = ininum.translate(trans_xfrm)
        palace_step_bins = []
        for origin_bin in ini.hexabin:
            curr_bin = origin_bin
            step_bins = []
            for ops in ini.change:
                curr_bin = ini._step_reverse(curr_bin, ops)
                step_bins.append(curr_bin)
            palace_step_bins.append(step_bins)

        fly_palace_idx = fly_step_idx = hid_bin = xfrm_palace_idx = xfrm_step_idx = None

        for p_idx, step_bins in enumerate(palace_step_bins):
            if fly_bin in step_bins and fly_palace_idx is None:
                fly_palace_idx = p_idx
                fly_step_idx = step_bins.index(fly_bin)
                hid_bin = ini.hexabin[p_idx]

            if xfrm_bin in step_bins and xfrm_palace_idx is None:
                xfrm_palace_idx = p_idx
                xfrm_step_idx = step_bins.index(xfrm_bin)

            if fly_palace_idx is not None and xfrm_palace_idx is not None:
                break
        def _get_hexa_local(palace_idx, step_idx):
            """内部函数: 获取卦宫, 世数, 世位, 应位, 卦名"""
            palace = ini.palace[palace_idx]
            step = ini.step[step_idx]
            host = ini.host_pos[step_idx]
            spond = ini.spond_pos[step_idx]

            curr_bin = palace_step_bins[palace_idx][step_idx]
            bin2, bin1 = curr_bin[:3], curr_bin[3:]
            hex_image = f"{ini.nature[ini.palace_bin.index(bin1)]}{ini.nature[ini.palace_bin.index(bin2)]}"
            hex_core = ini.JF_hexagram[palace_idx * 8 + step_idx]

            hex_name = (
                f"{palace}為{ini.nature[palace_idx]}"
                if step_idx == 0
                else f"{hex_image}{hex_core}"
            )

            return palace, step, host, spond, hex_name

        fly_palace, fly_step, fly_host, fly_spond, fly_name = _get_hexa_local(fly_palace_idx, fly_step_idx)
        xfrm_palace, xfrm_step, xfrm_host, xfrm_spond, xfrm_name = _get_hexa_local(xfrm_palace_idx, xfrm_step_idx)
        hid_palace, hid_step, hid_host, hid_spond, hid_name = _get_hexa_local(fly_palace_idx, 0)

        return (
            fly_bin, xfrm_bin, hid_bin,
            fly_name, xfrm_name, hid_name,
            fly_palace, fly_step, fly_host, fly_spond,
            xfrm_palace, xfrm_step, xfrm_host, xfrm_spond,
            hid_palace, hid_step, hid_host, hid_spond
        )


    def _build_hexa_info(self, hexa_name, palace, step, host_pos, spond_pos, own_act):
        """二级方法: 封装'64卦'全部信息"""
        return {
            "hexa_name": hexa_name,
            "palace": palace,
            "step": step, 
            "host_pos": host_pos, 
            "spond_pos": spond_pos,
            "own_act": own_act,
        }
    
    def build_mot_info(self, ininum):
        """二级方法: 封装动变数"""
        mot_dist = ini.hexa_mot[ininum.count('6') + ininum.count('9')]
        return mot_dist
    
    def get_plant_base(self, year_stem, year_brch,month_stem, month_brch,
                       day_stem, day_brch,hour_stem, hour_brch):
        """三级方法: 获取'四植'通用信息dict"""
        pillar_lst = [year_stem + year_brch, month_stem + month_brch, day_stem + day_brch, hour_stem + hour_brch]

        stem_polar_lst = [ini.key2polar(stem) for stem in [year_stem, month_stem, day_stem, hour_stem]]
        stem_phase_lst = [ini.key2phase(stem) for stem in [year_stem, month_stem, day_stem, hour_stem]]
        
        brch_polar_lst = [ini.key2polar(brch) for brch in [year_brch, month_brch, day_brch, hour_brch]]
        brch_phase_lst = [ini.key2phase(brch) for brch in [year_brch, month_brch, day_brch, hour_brch]]

        pillar_polar_lst = [ini.key2polar(pillar) for pillar in pillar_lst]
        pillar_phase_lst = [ini.key2phase(pillar) for pillar in pillar_lst]
        decade_start_lst = [ini.get_decade_vacat(pillar[0], pillar[1])[0] for pillar in pillar_lst]
        pillar_vacat_lst = [ini.get_decade_vacat(pillar[0], pillar[1])[1] for pillar in pillar_lst]

        return {
            "pillar_lst": pillar_lst,
            "stem_polar_lst": stem_polar_lst,
            "stem_phase_lst": stem_phase_lst,
            "brch_polar_lst": brch_polar_lst,
            "brch_phase_lst": brch_phase_lst,
            "pillar_polar_lst": pillar_polar_lst,
            "pillar_phase_lst": pillar_phase_lst,
            "decade_start_lst": decade_start_lst,
            "decade_vacat_lst": pillar_vacat_lst
        }
    
    def build_plant_info(self, plant_base):
        """二级方法: 封装四植全部信息"""
        unit_lst = ['year', 'month', 'day', 'hour']
        plant_info_lst = []
        # 先构建每个柱的基础信息
        for i, unit in enumerate(unit_lst):
            plant_info = {
                'unit': unit,
                'pillar': plant_base['pillar_lst'][i],
                'stem': plant_base['pillar_lst'][i][0],
                'branch': plant_base['pillar_lst'][i][1],
                'stem_polar': plant_base['stem_polar_lst'][i],
                'stem_phase': plant_base['stem_phase_lst'][i],
                'branch_polar': plant_base['brch_polar_lst'][i],
                'branch_phase': plant_base['brch_phase_lst'][i],
                'pillar_polar': plant_base['pillar_polar_lst'][i],
                'pillar_phase': plant_base['pillar_phase_lst'][i],
                'decade_start': plant_base['decade_start_lst'][i],
                'decade_vacat': plant_base['decade_vacat_lst'][i],
            }
            plant_info_lst.append(plant_info)
        return plant_info_lst
    
#============================================6位6789转卦例信息====================================================================
#Y00M12D00H00F00L63
    def get_raw(self, ininum,
                year_stem, year_brch,
                month_stem, month_brch,
                day_stem, day_brch,
                hour_stem, hour_brch):
        """一级方法: 将6位'6789', 四柱干支 转换为卦例信息"""
        ininum = str(ininum).strip()

        errors = []
        if len(ininum) != 6:
            errors.append(f"ininum 必须为6位字符串(当前: {ininum!r})")
        elif not all(ch in '6789' for ch in ininum):
            errors.append(f"ininum 只能包含 6、7、8、9 (当前: {ininum!r})")
        for name, val in [('年干', year_stem), ('月干', month_stem), ('日干', day_stem), ('时干', hour_stem)]:
            if val is not None and val != "" and val != "〇" and val not in ini.stem:
                errors.append(f"{name} {val!r} 非法，合法天干为：{ini.stem}")
        for name, val in [('年支', year_brch), ('月支', month_brch), ('日支', day_brch), ('时支', hour_brch)]:
            if val is not None and val != "" and val != "〇" and val not in ini.brch:
                errors.append(f"{name} {val!r} 非法，合法地支为：{ini.brch}")
        if errors:
            raise ValueError("\n".join(errors))

        (
            fly_bin, xfrm_bin, hid_bin,
            fly_name, xfrm_name, hid_name,
            fly_palace, fly_step, fly_host_pos, fly_spond_pos,
            xfrm_palace, xfrm_step, xfrm_host_pos, xfrm_spond_pos,
            hid_palace, hid_step, hid_host_pos, hid_spond_pos
        ) = self._get_hexa_base(ininum)

        line_info, tri_info, hexa_info = [], [], []

        plant_base = self.get_plant_base(
            year_stem, year_brch,
            month_stem, month_brch,
            day_stem, day_brch,
            hour_stem, hour_brch
        )

        plant_info = self.build_plant_info(plant_base)

        decade_vacat = plant_base['decade_vacat_lst'][2]
        fly_palace_phase = ini.key2phase(fly_palace)
        year_phase = plant_base['brch_phase_lst'][0]
        month_phase = plant_base['brch_phase_lst'][1]
        day_phase = plant_base['brch_phase_lst'][2]
        hour_phase = plant_base['brch_phase_lst'][3]  

        fly_tri_base = self._get_trigram_base("fly", fly_bin, month_brch)
        xfrm_tri_base = self._get_trigram_base("xfrm", xfrm_bin, month_brch)
        hid_tri_base = self._get_trigram_base("hid", hid_bin, month_brch)

        fly_base = self.get_l_base_lst(
            ininum, 'fly', fly_bin,
            fly_palace_phase,
            month_phase, day_phase, year_phase, hour_phase,
            month_brch, day_brch, year_brch, hour_brch,
            day_stem, decade_vacat
        )
        fly_own_act = ini.brch2brch4act(fly_base['brch'][0], fly_base['brch'][3])

        xfrm_base = self.get_l_base_lst(
            ininum, 'xfrm', xfrm_bin,
            fly_palace_phase,
            month_phase, day_phase, year_phase, hour_phase,
            month_brch, day_brch, year_brch, hour_brch,
            day_stem, decade_vacat
        )
        xfrm_own_act = ini.brch2brch4act(xfrm_base['brch'][0], xfrm_base['brch'][3])

        hid_base = self.get_l_base_lst(
            hid_bin, 'hid', hid_bin,
            fly_palace_phase,
            month_phase, day_phase, year_phase, hour_phase,
            month_brch, day_brch, year_brch, hour_brch,
            day_stem, decade_vacat
        )
        hid_own_act = ini.brch2brch4act(hid_base['brch'][0], hid_base['brch'][3])

        # 构建卦信息
        hexa_info.append(self._build_hexa_info(fly_name, fly_palace, fly_step, fly_host_pos, fly_spond_pos, fly_own_act))
        tri_info.extend(self._build_trigram_info("fly", fly_tri_base, xfrm_tri_base))
        line_info.extend(self._build_line_info(
            "fly", fly_base, fly_host_pos, fly_spond_pos,
            month_brch, day_brch, xfrm_base, fly_base
        ))

        hexa_info.append(self._build_hexa_info(xfrm_name, xfrm_palace, xfrm_step, xfrm_host_pos, xfrm_spond_pos, xfrm_own_act))
        tri_info.extend(self._build_trigram_info("xfrm", xfrm_tri_base, xfrm_tri_base))
        line_info.extend(self._build_line_info(
            "xfrm", xfrm_base, xfrm_host_pos, xfrm_spond_pos,
            month_brch, day_brch, xfrm_base, fly_base
        ))

        hexa_info.append(self._build_hexa_info(hid_name, hid_palace, hid_step, hid_host_pos, hid_spond_pos, hid_own_act))
        tri_info.extend(self._build_trigram_info("hid", hid_tri_base, xfrm_tri_base))
        line_info.extend(self._build_line_info(
            "hid", hid_base, hid_host_pos, hid_spond_pos,
            month_brch, day_brch, xfrm_base, fly_base
        ))

        mot_dist= self.build_mot_info(ininum)

        return (plant_info, hexa_info, line_info, tri_info, mot_dist)
    


    def build_ininum(self):
        """单次点击→唯一熵源→6位6789"""  
        def normalize_num(num):
            """归一噪声"""
            bits = 32
            return num % (2 ** bits)

        def mix_num(num_lst):
            """融合噪声"""
            fused = 0
            for e in num_lst:
                fused ^= e  # 异或：保留所有熵源的物理噪声
                fused = (fused << 13) | (fused >> (32 - 13))  # 循环移位：充分混淆熵源
            return fused

        def collect_click():
            """鼠标点击细粒度熵源采集"""
            # 采集1：鼠标按下时间戳
            while not pyautogui.mouseDown():
                time.sleep(0.0001)
            down_timestamp = time.perf_counter_ns() 
            # 采集2：鼠标点击坐标
            x_subpixel = pyautogui.position()[0] * 1000 % 1024
            y_subpixel = pyautogui.position()[1] * 1000 % 1024
            # 采集3：鼠标按压时长
            while pyautogui.mouseDown():
                time.sleep(0.0001)
            up_timestamp = time.perf_counter_ns()
            press_time = (up_timestamp - down_timestamp) // 1000  # 纳秒转微秒
            num_lst = [ # 归一点击熵源
                normalize_num(down_timestamp),
                normalize_num(x_subpixel),
                normalize_num(y_subpixel),
                normalize_num(press_time)
            ]
            return num_lst
        NUM2CHAR = {  # 16进制: 6789
        0:'9',1:'9',          # 1/8 → 9
        2:'6',3:'6',          # 1/8 → 6
        4:'7',5:'7',6:'7',7:'7',8:'7',9:'7',  # 3/8 → 7
        10:'8',11:'8',12:'8',13:'8',14:'8',15:'8'  # 3/8 → 8
    }
        click_num = collect_click() # 1. 采集点击专属熵源（唯一输入，无任何外部熵源）
        mixed_num = mix_num(click_num) # 2. 融合熵源（结果由点击熵源唯一决定，无额外随机）
        rand_6group = [(mixed_num >> (4 * i)) & 0x0F for i in range(6)] # 3. 提取6组4位真随机数（适配6行，每4位对应0-15）   
        ini_lst_num = [NUM2CHAR[g] for g in rand_6group] # 4. 映射为6位整数
        ininum = ''.join(ini_lst_num)
        return ininum
    
    def build_raw_records(self, cases, start_serial=1):
        """
        批量构建卦例记录
        cases: 列表，每个元素为 (ininum, year_stem, year_brch, month_stem, month_brch,
                                day_stem, day_brch, hour_stem, hour_brch, result)
        """
        records = []
        for idx, (
            ininum,
            year_stem, year_brch,
            month_stem, month_brch,
            day_stem, day_brch,
            hour_stem, hour_brch,
            result
        ) in enumerate(cases):
            current_serial = start_serial + idx
            serial_num = f"{current_serial:04d}"
            plant_info, hexa_info, line_info, tri_info, mot_dist = self.get_raw(
                ininum,
                year_stem, year_brch,
                month_stem, month_brch,
                day_stem, day_brch,
                hour_stem, hour_brch
            )
            record = {
                "meta": {
                    "id": f"case_{serial_num}",
                    "ininum": ininum,
                    "year_stem": year_stem,
                    "year_brch": year_brch,
                    "month_stem": month_stem,
                    "month_brch": month_brch,
                    "day_stem": day_stem,
                    "day_brch": day_brch,
                    "hour_stem": hour_stem,
                    "hour_brch": hour_brch,                   
                },
                "data": {
                    "plant":plant_info, 
                    "mot": mot_dist,
                    "hexa": hexa_info, 
                    "line": line_info, 
                    "tri": tri_info,
                    "result": result
            }}
            records.append(record)
        return records
    