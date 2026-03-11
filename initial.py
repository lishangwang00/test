# -*- coding: utf-8 -*-
from lunar_python import Solar
from lunar_python import Lunar
from skyfield.api import load, Time
from skyfield.positionlib import Geocentric
import re
import sys
import datetime
import subprocess
sys.stdout.reconfigure(encoding='utf-8') 
'''
核心规则翻译: 
先天innate 后天acquired
主动方s 被动方o 关系v
阴阳polar: 阴yin 阳yang
阴阳得位approp:得位prop 失位improp 
五行phase: 金metal 木wood 水water 火fire 土soil    
生克同rlt(relat): 克rest 生gen 比same  
月气: 旺king 相chief 休retire 囚capt 死die
天干stem 地支brch
冲合刑害act: 冲clash 合combo 刑punish 害harm 并align 三合union 半合unite 扶lift 拱press
十二长生pstage(五行),/sstage(天干): 长生sprout 沐浴bath 冠带bloom 临官establish 帝旺flourish 衰fade 病blight 死perish 墓grave 绝extinct 胎embryo 养gestate
爻l(line) 爻位pos: 初pos_1 二pos_2 三pos_3 四pos_4 五pos_5 上pos_6
动态mot: 静fix 动move 藏mask 伏merge 变muta 冲mult
卦宫palace 世host 应spond 
世数step: 本宫origin 一世gen_1 二世gen_2 三世gen_3 四世gen_4 游魂wander 归魂return
纳甲assign: 纳干assign_stem 纳支assign_brch 纳干支assign_pillar
卦列(主，变，藏)state: 主fly 变trans 藏hide
反吟 伏吟
closure局
mansion二十八星宿
'''
class IniConfig():
    """六爻卦象计算核心类，封装五行、干支、卦象的核心计算逻辑"""

    @staticmethod
    def check_precede(ring, base, target):
        """判断元素在某元素的前面(顺时针移动, 面向前, 背向后)"""
        try:
            idx_base = ring.index(base)
            idx_target = ring.index(target)
        except ValueError:
            return None
        n = len(ring)
        dist = (idx_target - idx_base) % n
        return dist * 2 < n   

    @staticmethod
    def check_continuous(standard_seq, seq):
        """判断顺连茹or逆连茹"""
        # 1. 拿到每个元素在标准序列里的索引
        try:
            indices = [standard_seq.index(item) for item in seq]
        except ValueError:
            return False  # 元素不在标准序列里，直接False

        n = len(standard_seq)   # 标准序列长度
        k = len(indices)   # 实际序列长度
        # 2. 检查是否是【顺环连续】：i, i+1, i+2 ... 模n
        def is_forward(seq):
            return all((seq[i] - seq[0]) % n == i for i in range(k))
        # 3. 检查是否是【逆环连续】：i, i-1, i-2 ... 模n
        def is_backward(seq):
            return all((seq[0] - seq[i]) % n == i for i in range(k))

        return is_forward(indices) or is_backward(indices)

    @staticmethod
    def replace_at_idx(sequence, idx, trans_item):
        """
        将序列中指定索引（一个或多个）的元素替换为新值，返回新序列。
        当 trans_item 为元组时，其长度必须与 idx 长度一致，逐个对应替换，
        且仅当新值与原值不同时才执行替换。
        """
        # 转换为列表以便修改
        if isinstance(sequence, (list, tuple, str)):
            seq_list = list(sequence)
        else:
            try:
                seq_list = list(sequence)
            except TypeError:
                raise TypeError(f"不支持的序列类型: {type(sequence)}")

        # 将 idx 统一为元组形式
        if isinstance(idx, int):
            indices = (idx,)
        elif isinstance(idx, (tuple, list)):
            indices = tuple(idx)
        else:
            raise TypeError("idx 必须是整数或整数元组/列表")

        # 将索引规范化为非负数
        norm_indices = []
        for i in indices:
            if i < -len(seq_list) or i >= len(seq_list):
                raise IndexError(f"索引 {i} 超出范围 [{-len(seq_list)}, {len(seq_list)-1}]")
            norm_i = i if i >= 0 else len(seq_list) + i
            norm_indices.append(norm_i)

        # 处理 trans_item
        if not isinstance(trans_item, tuple):
            # 单个值，扩展为与 indices 等长的元组
            trans_items = (trans_item,) * len(indices)
        else:
            trans_items = trans_item

        # 逐个替换，跳过相同元素
        for j, i_norm in enumerate(norm_indices):
            original = sequence[i_norm]  # 使用原序列比较，避免已修改的值干扰
            new_val = trans_items[j]
            if original != new_val:
                seq_list[i_norm] = new_val

        # 根据原类型返回
        if isinstance(sequence, tuple):
            return tuple(seq_list)
        elif isinstance(sequence, str):
            return ''.join(seq_list)
        else:
            return seq_list
    
    @staticmethod
    def merge_tuple_maps(*dicts):
        """
        合并多个字典，每个字典的值应为元组。
        返回一个新字典，键为所有输入字典的键的并集，值为对应元组的拼接。
        """
        result = {}
        for d in dicts:
            for key, val in d.items():
                if key in result:
                    result[key] = result[key] + val
                else:
                    result[key] = val
        return result

    @staticmethod
    def merge_maps(**dicts):
        """
        从多个关系字典生成扁平字典。
        参数: rel_dicts 为关键字参数，键为关系名，值为 {源: (目标, ...)} 字典。
        返回: {(源, 目标): (关系名1, 关系名2, ...)}
        """
        flat = {}
        for rel_name, mp in dicts.items():
            for src, tgts in mp.items():
                for tgt in tgts:
                    key = (src, tgt)
                    flat.setdefault(key, []).append(rel_name)
        # 将列表转为元组
        for key in flat:
            flat[key] = tuple(flat[key])
        return flat
    
    @staticmethod
    def order(s_tuple, v_tuple, o_tuple, *args):
        """
        重新排序参数，按照参数位置优先分配角色
        参数：
            s_tuple: 主动方合法值集合（如 self.stem）
            v_tuple: 关系合法值集合（如 self.bind）
            o_tuple: 被动方合法值集合（如 self.stem）
            *args: 待分配的原始参数（可能包含 None）
        返回：
            (s, v, o) 元组，每个位置对应角色值或 None
        异常：
            若存在无法分配给任何角色的参数，抛出 ValueError
        """
        # 过滤 None，保留原始索引
        valid_items = [(i, arg) for i, arg in enumerate(args) if arg is not None]
        # 角色列表，按索引对应
        role_tuples = [s_tuple, v_tuple, o_tuple]
        # 已分配的角色值
        assigned = [None, None, None]
        # 标记哪些角色已被占用
        occupied = [False, False, False]

        # 按照索引顺序处理每个有效参数
        for idx, arg in valid_items:
            # 索引取模确保在 0-2 范围内（通常 args 长度 ≤3）
            idx %= 3
            # 候选角色顺序：从 idx 开始循环 [idx, idx+1, idx+2] mod 3
            candidate_roles = [(idx + offset) % 3 for offset in range(3)]
            assigned_flag = False
            for role_idx in candidate_roles:
                if not occupied[role_idx] and arg in role_tuples[role_idx]:
                    assigned[role_idx] = arg
                    occupied[role_idx] = True
                    assigned_flag = True
                    break
            if not assigned_flag:
                raise ValueError(f"参数 {arg} 无法分配给任何可用角色")
        return tuple(assigned)

    @staticmethod
    def _forward(k=None, v=None, _1group=None, _1get=None, _2check=None):
        """tool: 检索对应组合, 单元单向推导, 单值合法校验, 二元对应交验"""
        _sum = sum(x is not None for x in [k, v])
        valids = [x for x in [k, v] if x is not None]
        if _sum == 0 and _1group: # 传空求组
            return _1group
        elif _sum == 1 and _1group and _1get: # 传值校译     
            result = valids[0] if valids[0] in _1group else _1get(*valids)
            return result
        elif _sum == 2 and _1get:
            return _1get(k) == v
        else:
            return None

    @staticmethod
    def _trilemma(s=None, v=None, o=None, _1group=None, _2get=None):
        """tool: 检索对应组合, 单元合法过滤, 三元可逆推导, 三元组合校验"""
        _sum = sum(x is not None for x in [s, o, v])
        valids = [x for x in [s, v, o] if x is not None]  
        if _sum == 0 and _1group: # 空求范围
            return _1group
        elif _sum == 1 and _1group: # 传一校译     
            passed = valids[0] if valids[0] in _1group else None      
            return passed
        elif _sum == 2 and _2get: # 传二求值
            a, b = valids  
            return _2get(a, b)
        elif _sum == 3 and _2get: # 传三布尔
            check_res = _2get(s, o)
            if check_res is None:
                return None
            elif isinstance(check_res, (list, tuple)):
                return v in check_res
            else:
                return check_res == v
        else:
            return None
    
    @staticmethod
    def rotate(lst_str_tuple, start):
        """tool: 指定某元素为开头, 循环偏移序列元素"""
        idx = lst_str_tuple.index(start)
        return lst_str_tuple[idx:] + lst_str_tuple[:idx]   

    @staticmethod
    def _get_offset(curr_elem, start_elem, the_lst):
        """tool: 获取两元素在序列的相对偏移值"""
        offset = the_lst.index(curr_elem) - the_lst.index(start_elem)
        return offset 
    
    @staticmethod
    def get_offset_elem(begin_elem, offset, elem_lst):
        """tool: 获取偏移值对应元素"""
        if not elem_lst:
            raise ValueError("元素列表elem_lst不能为空！")
        if not isinstance(offset, int):
            raise TypeError(f"偏移量offset必须为整数，当前类型：{type(offset)}")
        if begin_elem not in elem_lst:
            raise ValueError(f"基准元素{begin_elem}不在列表{elem_lst}中！")
        elem_idx = elem_lst.index(begin_elem)
        target_idx = (elem_idx + offset) % len(elem_lst)
        end_elem = elem_lst[target_idx]
        return end_elem

    @staticmethod
    def multi_key_dict_get(d, k):
        """tool: 多键字典匹配取值"""
        return next((v for keys, v in d.items() if k in keys), None)

    @staticmethod
    def _step_reverse(prev_bin, ops): 
        """tool: 执行单步二进制字符串反转，仅修改指定索引位置。"""
        reverse = lambda c: '1' if c == '0' else '0'  # 定义字符反转lambda，实现0↔1的转换
        chars = list(prev_bin)  # 将二进制字符串转换为列表，方便修改指定索引字符
        for idx in ops:  # 遍历当前需要反转的索引列表
            if 0 <= idx <= 4:  # 仅限制修改索引0-4，索引5锁定不变
                chars[idx] = reverse(chars[idx])  # 对指定索引字符执行反转操作
        return ''.join(chars)  # 将修改后的列表转换回字符串，返回单步反转结果

    YIN, YANG = 'yin', 'yang'
    polar = (YIN, YANG)  # 阴, 阳
    
    PROP, IMPROP = 'prop', 'improp'
    approp = (PROP, IMPROP) # 得位, 不得位

    WOOD, FIRE, EARTH, METAL, WATER = 'wood', 'fire', 'earth', 'metal', 'water'
    phase = (WOOD, FIRE, EARTH, METAL, WATER)  # 木, 火, 土, 金, 水  

    SAME, GEN, REST, BEREST, BEGEN = 'same', 'gen', 'rest', 'berest', 'begen'
    relat = (SAME, GEN, REST, BEREST, BEGEN) # 同我, 我生, 我克, 克我, 生我

    PEER, DESC, MAID, PATR, ANCS = 'peer', 'desc', 'maid', 'patr', 'ancs'
    relative = (PEER, DESC, MAID, PATR, ANCS) # 兄弟, 子孙, 妻财, 官鬼, 父母

    S_JIA, S_YI, S_BIN, S_DING, S_WU, S_JI, S_GEN, S_XIN, S_REN, S_GUI = \
    '甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸'
    stem = (S_JIA, S_YI, S_BIN, S_DING, S_WU, S_JI, S_GEN, S_XIN, S_REN, S_GUI) # 10天干

    PAIR, VIRTUE, JAR = 'pair', 'virtue', 'jar'
    bind = (PAIR, VIRTUE, JAR) # 五合, 干德, 干冲

    B_ZI, B_CHOU, B_YIN, B_MAO, B_CHEN, B_SI, B_WU, B_WEI, B_SHEN, B_YOU, B_XU, B_HAI = \
    '子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥'
    brch = (B_ZI, B_CHOU, B_YIN, B_MAO, B_CHEN, B_SI, B_WU, B_WEI, B_SHEN, B_YOU, B_XU, B_HAI)  # 12地支

    SENIOR, MIDDLE, JUNIOR = 'senior', 'middle', 'junior'
    rank = (SENIOR, MIDDLE, JUNIOR)  # '孟', '仲', '季'

    CLASH, COMBO, PUNISH, HARM, UNITE, UNION, ALIGN, LIFT, PRESS = \
    'clash', 'combo', 'punish', 'harm', 'unite', 'union', 'align', 'lift', 'press'
    act = (CLASH, COMBO, PUNISH, HARM, UNITE, UNION, ALIGN, LIFT, PRESS) 
    # 六冲 六合 刑 六害 半合 并 扶 拱

    headbrch_idx = (0, 10, 8, 6, 4, 2)  #旬首地支

    NIAN, YUE, RI, SHI, KE, FEN, MIAO = '年', '月', '日' ,'时', '刻', '分', '秒'
    XUN, HOU = '旬', '候'

    unit = '元会运世年月节气旬候日时分秒'
    UTC_PLUS_8 = datetime.timezone(datetime.timedelta(hours=8))

    LI_CHUN, JING_ZHE, QING_MING, LI_XIA, MANG_ZHONG, XIAO_SHU, LI_QIU, BAI_LU, HAN_LU, LI_DONG, DA_XUE, XIAO_HAN = \
'立春', '惊蛰', '清明', '立夏', '芒种', '小暑', '立秋', '白露', '寒露', '立冬', '大雪', '小寒'
    node = (LI_CHUN, JING_ZHE, QING_MING, LI_XIA, MANG_ZHONG, XIAO_SHU, LI_QIU, BAI_LU, HAN_LU, LI_DONG, DA_XUE, XIAO_HAN) # 12节气

    YU_SHUI, CHUN_FEN, GU_YU, XIAO_MAN, XIA_ZHI, DA_SHU, CHU_SHU, QIU_FEN, SHUANG_JIANG, XIAO_XUE, DONG_ZHI, DA_HAN = \
'雨水', '春分', '谷雨', '小满', '夏至', '大暑', '处暑', '秋分', '霜降', '小雪', '冬至', '大寒'
    core = (YU_SHUI, CHUN_FEN, GU_YU, XIAO_MAN, XIA_ZHI, DA_SHU, CHU_SHU, QIU_FEN, SHUANG_JIANG, XIAO_XUE, DONG_ZHI, DA_HAN) # 12中气

    term = ( # 24节气
LI_CHUN, YU_SHUI, JING_ZHE, CHUN_FEN, QING_MING, GU_YU,LI_XIA, XIAO_MAN, MANG_ZHONG, XIA_ZHI, XIAO_SHU, DA_SHU,
LI_QIU, CHU_SHU, BAI_LU, QIU_FEN, HAN_LU, SHUANG_JIANG,LI_DONG, XIAO_XUE, DA_XUE, DONG_ZHI, XIAO_HAN, DA_HAN
)

    DRAGON, BIRD, KYLIN, SNAKE, TIGER, TORTOISE = \
    'dragon', 'bird', 'kylin', 'snake', 'tiger', 'tortoise'
    animal = (DRAGON, BIRD, KYLIN, SNAKE, TIGER, TORTOISE) # 六神

    SPROUT, BATH, BLOOM, ESTABLISH, FLOURISH, FADE, BLIGHT, PERISH, GRAVE, EXTINCT, EMBRYO, GESTATE = \
'sprout', 'bath', 'bloom', 'establish', 'flourish', 'fade', 'blight', 'perish', 'grave', 'extinct', 'embryo', 'gestate'
    stage = (SPROUT, BATH, BLOOM, ESTABLISH, FLOURISH, FADE, BLIGHT, PERISH, GRAVE, EXTINCT, EMBRYO, GESTATE)  # 五行12长生

    LIVE = 'live'
    attach = (SPROUT, BATH, BLOOM, ESTABLISH, FLOURISH, FADE, BLIGHT, PERISH, GRAVE, EXTINCT, EMBRYO, GESTATE, LIVE) # 天干寄宫


    CREATIVE, JOYOUS, CLINGING, AROUSING, GENTLE, ABYSMAL, STILLNESS, RECEPTIVE = '乾', '兑', '离', '震', '巽', '坎', '艮', '坤'
    FX_trigram = (CREATIVE, JOYOUS, CLINGING, AROUSING, GENTLE, ABYSMAL, STILLNESS, RECEPTIVE) # 先天八卦
    KW_trigram = (AROUSING, GENTLE, CLINGING, RECEPTIVE, JOYOUS, CREATIVE, ABYSMAL, STILLNESS) # 后天八卦
    palace = (CREATIVE, ABYSMAL, STILLNESS, AROUSING, GENTLE, CLINGING, RECEPTIVE, JOYOUS)  # 8卦宫

    b111, b110, b101, b100, b011, b010, b001, b000 = '111','110','101','100','011','010','001','000'   
    FX_tribin = (b111, b110, b101, b100, b011, b010, b001, b000)
    KW_tribin = (b100, b011, b101, b000, b110, b111, b010, b001)
    palace_bin = (b111, b010, b001, b100, b011, b101, b000, b110)  # 八卦binary
    pheno = '旺相胎没死囚休废'             # 8卦候
    nature = '天水山雷風火地澤'            # 8京房宫象
    flood = ('inner', 'upper')              # 2卦位
    pos = ('初','二','三','四','五','上')  # 6爻位
    step = ('本宫','一世','二世','三世','四世','五世','游魂','归魂')       
    change = [[], [0], [1], [2], [3], [4], [3], [0,1,2]]  # 卦宫内8次爻变
    hexabin = [b * 2 for b in palace_bin]                # 8个本宫卦binary   

    FX_hexagram = (# 伏羲方圆图卦序      
"乾", "夬", "大有", "大壯", "小畜", "需", "大畜", "泰",
"履", "兌", "睽", "歸妹", "中孚", "節", "損", "臨",
"同人", "革", "離", "豐", "家人", "既濟", "賁", "明夷",
"無妄", "隨", "噬嗑", "震", "益", "屯", "頤", "復",
"姤", "大過", "鼎", "恆", "巽", "井", "蠱", "升",
"訟", "困", "未濟", "解", "渙", "坎", "蒙", "師",
"遁", "咸", "旅", "小過", "漸", "蹇", "艮", "謙",
"否", "萃", "晉", "豫", "觀", "比", "剝", "坤"
)
    
    KW_hexagram = (
"乾", "坤", "屯", "蒙", "需", "訟", "師", "比",      # 上经三十卦
"小畜", "履", "泰", "否", "同人", "大有", "謙", "豫",
"隨", "蠱", "臨", "觀", "噬嗑", "賁", "剝", "復",
"無妄", "大畜", "頤", "大過", "坎", "離",
"咸", "恆", "遁", "大壯", "晉", "明夷", "家人", "睽", # 下经三十四卦
"蹇", "解", "損", "益", "夬", "姤", "萃", "升",
"困", "井", "革", "鼎", "震", "艮", "漸", "歸妹",
"豐", "旅", "巽", "兌", "渙", "節", "中孚", "小過",
"既濟", "未濟"
)       
    HORN, NECK, ROOT, ROOM, HEART, TAIL, BASKET, \
    DIPPER, OX, GIRL, VOID, ROOFTOP, CAMP, WALL, \
    LEGS, BOND, STOMACH, HAIR, NET, BEAK, TRIAD, \
    WELL, GHOST, WILLOW, STAR, SPREAD, WINGS, CHARIOT \
    = '角','亢','氐','房','心','尾','箕',\
    '斗','牛','女','虚','危','室','壁',\
    '奎','娄','胃','昴','毕','觜','参',\
    '井','鬼','柳','星','张','翼','轸'
    monsion = (
    HORN, NECK, ROOT, ROOM, HEART, TAIL, BASKET, \
    DIPPER, OX, GIRL, VOID, ROOFTOP, CAMP, WALL, \
    LEGS, BOND, STOMACH, HAIR, NET, BEAK, TRIAD, \
    WELL, GHOST, WILLOW, STAR, SPREAD, WINGS, CHARIOT
) # 二十八星宿
    state = ('hid', 'fly', 'xfrm') # 藏卦 主卦 变卦
    mot = ('mask','merge','fix','move','muta','mult') # 藏, 伏(伏神), 静, 动, 变, 重(变卦其他爻)
    hexa_mot = ('尽静','独动','二动','三动','二静','独静','尽动')  # 8种动静爻数
    offical = ('贵人','腾蛇','朱雀','六合','勾陈','青龙','天空','白虎','太常','玄武','太阴','天后') # 12贵神
    general = ('登明','河魁','从魁','传送','小吉','胜光','太乙','天罡','太冲','功曹','大吉','神后') # 12月将
    trigger = (
"元首", "重审", "比用", "见机", "察微", "缀瑕", "蒿矢", 
"弹射", "虎视", "冬蛇", "别责", "八专", "伏吟", "返吟"
) # 12发用课体
    
    NOBLEMAN, TRAVELHORSE, HEAVENJOY, DAYSALARY, DAYVIRTUE, HEAVENDOCTOR, VITAL, DEAD, POOL, YNAGBLADE  \
    = '贵人','驿马' ,'天喜' ,'日禄' ,'日德' ,'天医' ,'生气' ,'死气' ,'咸池', '阳刃'
    star = (NOBLEMAN, TRAVELHORSE, HEAVENJOY, DAYSALARY, DAYVIRTUE, HEAVENDOCTOR, VITAL, DEAD, POOL, YNAGBLADE)

    uniteset_star = ('驿马','六害','华盖','劫煞','灾煞', '天煞', '地煞', '年煞', '月煞', '亡神', '将星', '攀鞍')
    
    def __init__(self):
        """初始化星历和 timescale，提高多次调用性能"""
        self.planets = load('de421.bsp')
        self.earth = self.planets['earth']
        self.moon = self.planets['moon']
        self.ts = load.timescale()

    @staticmethod
    def generate_approp_map(polar, approp):
        """生成得位映射"""
        polar_approp_map = {}
        for s in polar:
            for o in polar:
                if s == o:
                    polar_approp_map[(s, o)] = (approp[0],)
                else:
                    polar_approp_map[(s, o)] = (approp[1],)
        return polar_approp_map

    @staticmethod
    def generate_relat_map(phase, relat):
        """生成生克映射"""
        phase_relat_map = {}
        for i, s in enumerate(phase):
            for j, o in enumerate(phase):
                offset = (j - i) % 5
                phase_relat_map[(s, o)] = (relat[offset],)
        return phase_relat_map
    
    @staticmethod
    def generate_clash_map(brch):
        """生成'六冲'映射"""
        
        return {b: (brch[(i+6)%12],) for i, b in enumerate(brch)}
    @staticmethod
    def generate_combo_map(brch):
        """生成'六合'映射"""
        
        return {b: (brch[(1-i)%12],) for i, b in enumerate(brch)}
    @staticmethod
    def generate_harm_map(brch):
        """生成'六害'映射"""
        
        return {b: (brch[(7-i)%12],) for i, b in enumerate(brch)}
    @staticmethod
    def generate_align_map(brch):
        """生成'并'映射"""
        
        return {b: (b,) for b in brch}
    
    @staticmethod
    def generate_punish_map(brch):
        """生成'刑'映射"""
        
        # 三合局起点：巳(5)、寅(2)、亥(11)、申(8)
        unioner_starts = [5, 2, 11, 8]
        # 对应的三会局起点：申(8)、巳(5)、亥(11)、寅(2)
        seasoner_starts = [8, 5, 11, 2]
        punish_map = {}
        for i, f in zip(unioner_starts, seasoner_starts):
            # offset: 0 -> 三合局第一个成员刑三会局第一个
            #        4 -> 三合局第二个成员刑三会局第二个（可能自刑）
            #        8 -> 三合局第三个成员刑三会局第三个
            for offset in (0, 4, 8):
                a_idx = (i + offset) % 12
                b_idx = (f + offset // 4) % 12  # offset//4 得到 0,1,2
                punish_map[brch[a_idx]] = (brch[b_idx],)
        return punish_map
    @staticmethod
    def generate_lift_map(brch):
        """生成'扶'映射"""
        
        lift_map = {}
        for i, b in enumerate(brch):
            mod = i % 3
            if mod == 2:
                y_idx = (i - 11) % 12
                lift_map[b] = (brch[y_idx],)
            elif mod == 1:
                y_idx = (i - 9) % 12
                lift_map[b] = (brch[y_idx],)
        return lift_map
    @staticmethod
    def generate_press_map(brch):
        """生成'拱'映射"""
        
        press_map = {}
        for i, b in enumerate(brch):
            mod = i % 3
            if mod == 0:
                y_idx = (i - 1) % 12
                press_map[b] = (brch[y_idx],)
            elif mod == 1:
                y_idx = (i - 3) % 12
                press_map[b] = (brch[y_idx],)
        return press_map
    @staticmethod
    def generate_unite_map(brch):
        """生成'半合'映射"""
        
        n = len(brch)
        unite_map = {}
        for i, b in enumerate(brch):
            mates = []
            for j, other in enumerate(brch):
                if i == j:
                    continue
                diff = (i - j) % n
                if abs(diff) % 4 == 0 and (i % 3 == 0 or j % 3 == 0):
                    mates.append(other)
            unite_map[b] = tuple(mates)
        return unite_map
    @staticmethod
    def generate_unite_set(brch):
        """生成三合局集合lst"""
        
        start_indices = [11, 2, 5, 8]  # 亥、寅、巳、申
        result_sets = []
        for i in start_indices:             # 获取当前三合局的三个地支
            senior = brch[i]
            middle = brch[(i + 4) % 12]
            junior = brch[(i + 8) % 12]
            result_sets.append({senior, middle, junior})
        return tuple(result_sets)    
    @staticmethod    
    def generate_punish_set(brch):
        """生成三刑集合lst"""
        
        unioner_starts = [5, 2, 11, 8]
        seasoner_starts = [8, 5, 11, 2]
       # 构建刑关系图（双向）
        graph = {i: set() for i in range(12)}
        self_punish = set()  # 自刑的索引
        for i, f in zip(unioner_starts, seasoner_starts):
            # 三合局成员
            unioner = [i, (i + 4) % 12, (i + 8) % 12]
            # 三会局成员
            seasoner = [f, (f + 1) % 12, (f + 2) % 12]
            for a, b in zip(unioner, seasoner):
                if a == b:
                    self_punish.add(a)
                else:
                    graph[a].add(b)
                    graph[b].add(a)
        visited = [False] * 12
        components = []
        for node in range(12):
            if not visited[node] and node not in self_punish:
                stack = [node]
                visited[node] = True
                comp = set()
                while stack:
                    v = stack.pop()
                    comp.add(v)
                    for nb in graph[v]:
                        if not visited[nb] and nb not in self_punish:
                            visited[nb] = True
                            stack.append(nb)
                if comp:
                    components.append(comp)

        expected_groups = [{2, 5, 8}, {1, 10, 7}, {0, 3}]  # 寅巳申、丑戌未、子卯
        expected_self = [4, 9, 11, 6]                       # 辰、酉、亥、午
        result = []
        # 按顺序添加互相刑组
        for exp in expected_groups:
            for comp in components:
                if comp == exp:
                    result.append({brch[i] for i in comp})
                    break
        for idx in expected_self:
            result.append({brch[idx]})
        return result

    @staticmethod
    def generate_pair_map(stem):
        """生成五合映射：甲己、乙庚、丙辛、丁壬、戊癸"""
        
        return {stem[i]: (stem[(i+5)%10],) for i in range(10)}

    @staticmethod
    def generate_virtue_map(stem):
        """生成干德映射：阳干自身，阴干为其五合之干"""
        
        virtue = {}
        for i, s in enumerate(stem):
            if i % 2 == 0:          # 阳干
                virtue[s] = (s,)
            else:                    # 阴干
                virtue[s] = (stem[(i+5)%10],)
        return virtue

    @staticmethod
    def generate_jar_map(stem):
        """生成天干相冲映射：甲庚、乙辛、丙壬、丁癸"""
        
        # 定义四对冲的索引：甲(0)-庚(6), 乙(1)-辛(7), 丙(2)-壬(8), 丁(3)-癸(9)
        pairs = [(0,6), (1,7), (2,8), (3,9)]
        jar = {}
        for i, j in pairs:
            jar[stem[i]] = (stem[j],)
            jar[stem[j]] = (stem[i],)
        # 其余天干无冲，不添加（即它们在jar中无键）
        return jar
    

    @staticmethod
    def generate_pstage_map(brch, phase, stage, rotate):
        """生成五行12长生字典"""
        pstage_map = {}
        phase_start_lst = [brch[b] for b in [11, 2, 8, 5, 8]]  # 亥、寅、巳、申、巳
        for b in brch:
            for p in phase:
                phase_idx = phase.index(p)
                start_brch = phase_start_lst[phase_idx]
                rotated_brch = rotate(brch, start_brch)
                if b not in rotated_brch:
                    continue
                pos = rotated_brch.index(b)
                pstage_map[(b, p)] = (stage[pos],)
        return pstage_map
    
    @staticmethod
    def generate_stem_stage_map(brch, stem, stage, rotate):
        """生成 (brch, stem) -> 十二长生状态 的映射"""
        stem_stage_map = {}
        start_lst = [brch[b] for b in [11, 2, 2, 5, 8]]  # 亥、寅、寅、巳、申
        yin_stage_lst = rotate(stage, stage[8])[::-1]

        for b in brch:
            for st in stem:
                stem_idx = stem.index(st)
                start_idx = stem_idx // 2
                is_yin = stem_idx % 2 == 1
                start_brch = start_lst[start_idx]
                stage_list = yin_stage_lst if is_yin else stage
                rotated_brch = rotate(brch, start_brch)
                if b not in rotated_brch:
                    continue
                pos = rotated_brch.index(b)
                stem_stage_map[(b, st)] = (stage_list[pos],)
        return stem_stage_map

    @staticmethod
    def generate_live_map(brch, stem, live_val):
        """生成 (brch, stem) -> 'live' 的映射，表示天干寄宫关系"""
        live_map = {}
        stem_to_palace_idx = [2, 4, 5, 7, 5, 7, 8, 10, 11, 1]
        for i, st in enumerate(stem):
            idx = stem_to_palace_idx[i]
            if 0 <= idx < len(brch):
                b = brch[idx]
                live_map[(b, st)] = (live_val,)
        return live_map
        
    @staticmethod
    def generate_pheno_map(_brch, _trigram, _pheno, _rotate):
        """生成卦候映射"""
        pheno_map = {}
        for b in _brch:
            for t in _trigram:
                # 复制原 _get_pheno 中的计算逻辑
                brch_ori_idx = _brch.index(b)
                target_ori_idx = (brch_ori_idx - 1) % 12 if brch_ori_idx % 3 == 1 else brch_ori_idx
                target_brch = _brch[target_ori_idx]
                ini_brch = _rotate([b for idx, b in enumerate(_brch) if idx % 3 != 1], _brch[11])
                brch_idx = ini_brch.index(target_brch)
                start_trigram = _trigram[brch_idx]
                target_trigram_seq = _rotate(_trigram, start_trigram)
                trigram_index = target_trigram_seq.index(t)
                pheno_map[(b, t)] = (_pheno[trigram_index],)
        return pheno_map

    @staticmethod
    def generate_pillar(stem, brch):
        """生成60甲子"""
        return tuple(stem[x % 10] + brch[x % 12] for x in range(60))
    
    @staticmethod
    def generate_decade(stem, brch, XUN):
        """
        生成六旬名称：甲子旬、甲戌旬、甲申旬、甲午旬、甲辰旬、甲寅旬
        利用规律：旬首地支从子(0)开始，每次逆推2位（或前推10位）循环6次
        """
        decade_list = []
        idx = 0  # 子对应的索引
        for _ in range(6):
            decade_list.append(stem[0] + brch[idx] + XUN)
            idx = (idx - 2) % 12  # 逆推2位
        return tuple(decade_list)

    @staticmethod
    def generate_vacat(brch, rotate):
        """生成6旬空"""
        
        brch_str = ''.join(brch)
        rotated = rotate(brch_str, brch[0])
        pairs = re.findall('..', rotated)
        return tuple(pairs[::-1])
    
    @staticmethod
    def generate_hexaJF(_tribin, _FX_hexagram, _change, _step_reverse):
        """生成京房64卦tuple"""
        _hexaJF = []
        for tri_bin in _tribin:
            curr_bin = tri_bin * 2
            for ops in _change:
                curr_bin = _step_reverse(curr_bin, ops)
                bin_integer = int(curr_bin, 2)
                hex_idx = 63 - bin_integer
                _hexaJF.append(_FX_hexagram[hex_idx])
        return tuple(_hexaJF)
    
    @staticmethod
    def generate_host_pos(_pos):
        """生成卦宫内8种世位, 应位"""
        host_pos = [_pos[i] for i in [5,0,1,2,3,4,3,2]]
        spond_pos = [_pos[i] for i in [2,3,4,5,0,1,0,5]] 
        return tuple(host_pos), tuple(spond_pos)
    
    host_pos, spond_pos = generate_host_pos(pos)   # 卦宫内8种世位, 应位
    
    clash_map = generate_clash_map(brch) # 冲 
    combo_map = generate_combo_map(brch) # 合
    punish_map = generate_punish_map(brch) # 刑
    harm_map = generate_harm_map(brch) # 害
    align_map = generate_align_map(brch) # 并
    lift_map = generate_lift_map(brch) # 扶
    press_map = generate_press_map(brch) # 拱
    unite_map = generate_unite_map(brch) # 半合
    act_flat_map = merge_maps( # 地支关系
    clash=clash_map, combo=combo_map, punish=punish_map, harm=harm_map, 
    unite=unite_map, align=align_map, lift=lift_map, press=press_map
)
    
    polar_approp_map = generate_approp_map(polar, approp) # 得位 不得位
    phase_relat_map = generate_relat_map(phase, relat) # 五行生克
    uniteset = generate_unite_set(brch) # 三合: 寅午戌 亥卯未 巳酉丑 申子辰
    punishset = generate_punish_set(brch)  # 三刑: 子卯 寅巳申 丑戌未 午 辰 亥 酉

    pair_map = generate_pair_map(stem) # 五合
    virtue_map = generate_virtue_map(stem) # 干德
    jar_map = generate_jar_map(stem) # 干冲
    bind_flat_map = merge_maps(pair=pair_map, virtue=virtue_map, jar=jar_map) # 天干德合

    pheno_map = generate_pheno_map(brch, palace, pheno, rotate) # 八卦月候

    stem_stage_map = generate_stem_stage_map(brch, stem, stage, rotate)  # 天干十二长生
    live_map = generate_live_map(brch, stem, LIVE)                        # 天干寄宫
    attach_map = merge_tuple_maps(stem_stage_map, live_map)         # 天干十二长生+寄宫


    pstage_map = generate_pstage_map(brch, phase, stage, rotate) # 五行12长生
    pillar = generate_pillar(stem, brch) # 60甲子
    decade = generate_decade(stem, brch, XUN) # 6旬
    vacat = generate_vacat(brch, rotate) # 6旬空
    JF_hexagram = generate_hexaJF(palace_bin, FX_hexagram, change, _step_reverse) # 京房64卦序
        
    def key2polar(self, k=None, v=None, state=None):
        """forward: 键to阴阳(可附卦列state)"""
        _1group = self.polar 
        def _1get(k):
            if state in self.state:  
                if state == self.state[1]:  # 主卦
                    return self.polar[1] if k in ['7', '9'] else self.polar[0]
                return self.polar[1] if k in ['6', '7'] else self.polar[0]  # 变卦
            if k.isdigit():
                return self.polar[1] if int(k) % 2 == 1 else self.polar[0]
            elif k in self.palace:
                gua_index = self.palace.index(k)
                return self.polar[1] if gua_index < 4 else self.polar[0]
            elif k in self.stem:
                return self.polar[1] if self.stem.index(k) % 2 == 0 else self.polar[0]
            elif k in self.brch:
                return self.polar[1] if self.brch.index(k) % 2 == 0 else self.polar[0]
            else:
                return None
        result = self._forward(k=k, v=v, _1group=_1group, _1get=_1get)
        return result
    
    def key2phase(self, k=None, v=None):
        """forward: 键to五行"""
        _1group = self.phase
        def _1get(k):
            if k in self.palace:
                idx = self.palace.index(k) 
                phase = self.phase[(3, 4, 2, 0, 0, 1, 2, 3)[idx]]  # 八卦五行，8卦宫五行
            elif k in self.palace_bin:
                idx = self.palace_bin.index(k) 
                phase = self.phase[(3, 4, 2, 0, 0, 1, 2, 3)[idx]]  # 八卦binary 五行
            elif k in self.stem:
                idx = self.stem.index(k)
                phase = self.phase[self.stem.index(k) // 2]  # 10天干五行
            elif k in self.brch:
                idx = self.brch.index(k)
                phase = self.phase[(4, 2, 0, 0, 2, 1, 1, 2, 3, 3, 2, 4)[idx]] # 12地支五行
            elif k in self.pillar:
                stem_add, brch_add = self.stem.index(k[0])//2+1, self.brch.index(k[1])//2%3+1
                su_m = stem_add + brch_add - 5 if stem_add + brch_add > 5 else stem_add + brch_add
                rule = {1:0, 2:3, 3:4, 4:1, 5:2}
                phase = self.phase[rule[su_m]]
            else:
                phase = None
            return phase  
        result = self._forward(k=k, v=v, _1group=_1group, _1get=_1get)
        return result
    
    def brch2rank(self, k=None, v=None):
        """forward: 地支to孟仲季"""
        _1group = self.rank
        def _1get(k):
            k_str = str(k)
            if k_str in self.brch:
                idx = (self.brch.index(k_str) + 1) % 3
                return self.rank[idx]  
            else:
                return None
        result = self._forward(k=k, v=v, _1group=_1group, _1get=_1get)
        return result
    
    def key2brch(self, k=None, v=None):
        """forward: 键to地支"""
        _1group = self.brch
        def _1get(k):
            if k in self.stem:
                stem_to_brch_idx = [2, 4, 5, 7, 5, 7, 8, 10, 11, 1]  # 甲寅(2),乙辰(4),丙巳(5),丁未(7),戊巳(5),己未(7),庚申(8),辛戌(10),壬亥(11),癸丑(1)
                idx = self.stem.index(k)
                return (self.brch[stem_to_brch_idx[idx]],)
            elif k in self.KW_trigram:
                trigram_to_brch_indices = [
                    [3],          # 震卯(3)
                    [4, 5],       # 巽辰(4)巳(5)
                    [6],          # 离午(6)
                    [7, 8],       # 坤未(7)申(8)
                    [9],          # 兑酉(9)
                    [10, 11],     # 乾戌(10)亥(11)
                    [0],          # 坎子(0)
                    [1, 2]        # 艮丑(1)寅(2)
                ]
                idx = self.KW_trigram.index(k)
                return tuple(self.brch[i] for i in trigram_to_brch_indices[idx])
            else:
                return ()
        result = self._forward(k=k, v=v, _1group=_1group, _1get=_1get)
        return result


    def polar2polar4approp(self, a=None, b=None, c=None):
        s, v, o = self.order(self.polar, self.approp, self.polar, a, b, c)
        _1group = self.approp

        def _get_approp_from_s_o(s_val, o_val):
            result = self.polar_approp_map.get((s_val, o_val), ())
            return result

        def _get_polar_from_s_v(s_val, v_val):
            matches = []
            for (sp, op), rel in self.polar_approp_map.items():
                if sp == s_val and v_val in rel:
                    matches.append(op)
            return tuple(matches)

        def _get_polar_from_v_o(v_val, o_val):
            matches = []
            for (sp, op), rel in self.polar_approp_map.items():
                if op == o_val and v_val in rel:
                    matches.append(sp)
            return tuple(matches)

        def _2get(a, b):
            if a in self.polar and b in self.approp:   # (s, v) -> 求 o
                return _get_polar_from_s_v(a, b)
            if a in self.polar and b in self.polar:     # (s, o) -> 求 v
                return _get_approp_from_s_o(a, b)
            if a in self.approp and b in self.polar:   # (v, o) -> 求 s
                return _get_polar_from_v_o(a, b)
            return ()

        return self._trilemma(s=s, v=v, o=o, _1group=_1group, _2get=_2get)

    def phase2phase4relat(self, a=None, b=None, c=None):
        s, v, o = self.order(self.phase, self.relat, self.phase, a, b, c)
        _1group = self.relat

        def _get_relat(s_phase, o_phase):
            result = self.phase_relat_map.get((s_phase, o_phase), ())
            return result

        def _get_phase(s_phase, v_relat):
            matches = []
            for (sp, op), rel in self.phase_relat_map.items():
                if sp == s_phase and v_relat in rel:
                    matches.append(op)
            return tuple(matches)

        def _reserve_phase(v_relat, o_phase):
            # (v, o) -> 求 s
            matches = []
            for (sp, op), rel in self.phase_relat_map.items():
                if op == o_phase and v_relat in rel:
                    matches.append(sp)
            return tuple(matches)

        def _2get(a, b):
            if a in self.phase and b in self.relat:   # (s, v) -> 求 o
                return _get_phase(a, b)
            if a in self.phase and b in self.phase:   # (s, o) -> 求 v
                return _get_relat(a, b)
            if a in self.relat and b in self.phase:   # (v, o) -> 求 s
                return _reserve_phase(a, b)
            return ()

        return self._trilemma(s=s, v=v, o=o, _1group=_1group, _2get=_2get)

    def stem2stem4bind(self, a=None, b=None, c=None):
        """天干关系 三元逆向"""
        s, v, o = self.order(self.stem, self.bind, self.stem, a, b, c)
        _1group = self.bind

        def _get_bind(s_stem, o_stem):
            # (s, o) -> 求 v
            return self.bind_flat_map.get((s_stem, o_stem), ())

        def _get_stem(s_stem, v_val):
            # (s, v) -> 求 o: 找出所有目标天干，使得 (s_stem, o) 的关系中包含 v_val
            matches = []
            for (src, tgt), rels in self.bind_flat_map.items():
                if src == s_stem and v_val in rels:
                    matches.append(tgt)
            return tuple(matches)

        def _reserve_stem(v_val, o_stem):
            # (v, o) -> 求 s: 找出所有源天干，使得 (s, o_stem) 的关系中包含 v_val
            matches = []
            for (src, tgt), rels in self.bind_flat_map.items():
                if tgt == o_stem and v_val in rels:
                    matches.append(src)
            return tuple(matches)

        def _2get(a, b):
            if a in self.stem and b in self.bind:   # (s, v)
                return _get_stem(a, b)
            if a in self.stem and b in self.stem:   # (s, o)
                return _get_bind(a, b)
            if a in self.bind and b in self.stem:   # (v, o)
                return _reserve_stem(a, b)
            return ()

        return self._trilemma(s=s, v=v, o=o, _1group=_1group, _2get=_2get)               

    def brch2brch4act(self, a=None, b=None, c=None):
        s, v, o = self.order(self.brch, self.act, self.brch, a, b, c)
        _1group = self.act

        def _get_act(s_brch, o_brch):
            # (s, o) -> 求 v
            return self.act_flat_map.get((s_brch, o_brch), ())

        def _get_brch(s_brch, act):
            # (s, v) -> 求 o: 找出所有目标地支，使得 (s_brch, o) 的关系中包含 act
            matches = []
            for (src, tgt), rels in self.act_flat_map.items():
                if src == s_brch and act in rels:
                    matches.append(tgt)
            return tuple(matches)

        def _reserve_brch(act, o_brch):
            # (v, o) -> 求 s: 找出所有源地支，使得 (s, o_brch) 的关系中包含 act
            matches = []
            for (src, tgt), rels in self.act_flat_map.items():
                if tgt == o_brch and act in rels:
                    matches.append(src)
            return tuple(matches)

        def _2get(a, b):
            if a in self.brch and b in self.act:   # (s, v)
                return _get_brch(a, b)
            if a in self.brch and b in self.brch:   # (s, o)
                return _get_act(a, b)
            if a in self.act and b in self.brch:   # (v, o)
                return _reserve_brch(a, b)
            return ()

        return self._trilemma(s=s, v=v, o=o, _1group=_1group, _2get=_2get)
    
    def decade2brch4key(self, a=None, b=None, c=None):
        """旬、天干、地支 三元逆向计算"""
        conceal_stem = self.stem + ('空',)
        s, v, o = self.order(self.decade, conceal_stem, self.brch, a, b, c)
        _1group = conceal_stem

        def _get_stem(decade, brch):
            brch_idx = self.brch.index(brch)
            decade_idx = self.decade.index(decade)
            start_brch_idx = (0 - 2 * decade_idx) % 12
            offset = (brch_idx - start_brch_idx) % 12
            result = (self.stem[offset],) if offset < 10 else ('空',)   
            return result 

        # 辅助函数：已知旬和天干，求地支
        def _get_brch(decade, stem):
            decade_idx = self.decade.index(decade)
            start_brch_idx = (0 - 2 * decade_idx) % 12  # 旬首地支索引
            brch_tpl = ()
            if stem == '空':
                kong1 = (start_brch_idx + 10) % 12
                kong2 = (start_brch_idx + 11) % 12
                brch_tpl =  (self.brch[kong1], self.brch[kong2])
            else:
                stem_idx = self.stem.index(stem)
                brch_idx = (start_brch_idx + stem_idx) % 12
                brch_tpl = (self.brch[brch_idx],)
            return brch_tpl

        def _get_decade(stem, brch):
            brch_idx = self.brch.index(brch)
            decade_tpl = ()
            for decade_idx, decade in enumerate(self.decade):
                start_brch_idx = (0 - 2 * decade_idx) % 12
                offset = (brch_idx - start_brch_idx) % 12
                if stem == '空':
                    if offset >= 10:
                        decade_tpl = (decade,)
                else:
                    stem_idx = self.stem.index(stem)
                    if offset == stem_idx and offset < 10:
                        decade_tpl = (decade,)
            return decade_tpl
        
        def _2get(x, y):
            if x in self.decade and y in self.brch:
                return _get_stem(x, y)
            if x in self.decade and y in conceal_stem:
                return _get_brch(x, y)
            if x in conceal_stem and y in self.brch:
                return _get_decade(x, y)
            return ()
        
        return self._trilemma(s=s, v=v, o=o, _1group=_1group, _2get=_2get)
    
    def brch2phase4stage(self, a=None, b=None, c=None):
        """五行十二长生 三元逆向计算"""
        s, v, o = self.order(self.brch, self.stage, self.phase, a, b, c)
        _1group = self.stage

        def _get_relat(brch_val, phase_val):
            # (s, o) -> 求 v
            result = self.pstage_map.get((brch_val, phase_val), ())
            return result

        def _get_brch(stage_val, phase_val):
            # (v, o) -> 求 s
            matches = []
            for (b, p), st in self.pstage_map.items():
                if p == phase_val and stage_val in st:
                    matches.append(b)
            return tuple(matches)

        def _get_phase(brch_val, stage_val):
            # (s, v) -> 求 o
            matches = []
            for (b, p), st in self.pstage_map.items():
                if b == brch_val and stage_val in st:
                    matches.append(p)
            return tuple(matches)

        def _2get(a, b):
            if a in self.brch and b in self.phase:   # (s, o) 地支+五行 -> 求长生
                return _get_relat(a, b)
            if a in self.stage and b in self.phase: # (v, o) 长生+五行 -> 求地支
                return _get_brch(a, b)
            if a in self.brch and b in self.stage:  # (s, v) 地支+长生 -> 求五行
                return _get_phase(a, b)
            return ()

        return self._trilemma(s=s, v=v, o=o, _1group=_1group, _2get=_2get)
    
    def brch2stem4attach(self, a=None, b=None, c=None):
        """天干12长生, 天干寄宫 三元逆向计算"""
        s, v, o = self.order(self.brch, self.attach, self.stem, a, b, c)
        _1group = self.attach

        def _get_stage(s_brch, o_stem):
            # (s, o) -> 求 v: 返回 attach_map 中的元组
            return self.attach_map.get((s_brch, o_stem), ())

        def _get_brch(o_stem, stage):
            # (v, o) -> 求 s: 找出所有地支，使得 (b, o_stem) 的关系中包含 stage
            matches = []
            for (b, st), vals in self.attach_map.items():
                if st == o_stem and stage in vals:
                    matches.append(b)
            return tuple(matches)

        def _get_stem(s_brch, stage):
            # (s, v) -> 求 o: 找出所有天干，使得 (s_brch, st) 的关系中包含 stage
            matches = []
            for (b, st), vals in self.attach_map.items():
                if b == s_brch and stage in vals:
                    matches.append(st)
            return tuple(matches)

        def _2get(a, b):
            if a in self.brch and b in self.stem:      # (s, o)
                return _get_stage(a, b)
            if a in self.brch and b in self.attach:    # (s, v)
                return _get_stem(a, b)
            if a in self.attach and b in self.stem:    # (v, o)
                return _get_brch(b, a)   # 注意参数顺序：_get_brch 期望 (o_stem, stage)
            return ()

        return self._trilemma(s=s, v=v, o=o, _1group=_1group, _2get=_2get)
    
    def brch2trigram4pheno(self, a=None, b=None, c=None):
        """卦候 三元逆向计算"""
        s, v, o = self.order(self.brch, self.palace, self.pheno, a, b, c)
        _1group = self.pheno

        def _get_pheno(s_brch, v_trigram):
            result = self.pheno_map.get((s_brch, v_trigram), ())
            return result

        def _get_trigram(s_brch, o_pheno):
            matches = []
            for (b, t), p in self.pheno_map.items():
                if b == s_brch and o_pheno in p:
                    matches.append(t)
            return tuple(matches)

        def _get_brch(v_trigram, o_pheno):
            matches = []
            for (b, t), p in self.pheno_map.items():
                if t == v_trigram and o_pheno in p:
                    matches.append(b)
            return tuple(matches)

        def _2get(a, b):
            if a in self.brch and b in self.palace:
                return _get_pheno(a, b)
            if a in self.brch and b in self.pheno:
                return _get_trigram(a, b)
            if a in self.palace and b in self.pheno:
                return _get_brch(a, b)
            return ()

        return self._trilemma(s=s, v=v, o=o, _1group=_1group, _2get=_2get)
    
    def check_punishset(self, i_brch, all_brch_lst):
        """判断'地支'三刑局"""
        brch_set = set()
        for brch in all_brch_lst: # ：遍历所有三刑组合，检查是否完全覆盖           
            brch_set.add(brch) 
        brch_set.add(i_brch)  
        for punisher in self.punishset:   # issuperset：判断当前地支集合是否包含该三刑组合的所有元素
            if i_brch in punisher and brch_set.issuperset(punisher): 
                return True
        return False    
    
    def check_uniteset(self, i_brch, all_brch_lst):
        """判断'地支'三合局"""
        brch_set = set()
        for brch in all_brch_lst: # ：遍历所有三合组合，检查是否完全覆盖           
            brch_set.add(brch) 
        brch_set.add(i_brch)  
        for unioner in self.uniteset:   # issuperset：判断当前地支集合是否包含该三合组合的所有元素
            if i_brch in unioner and brch_set.issuperset(unioner): 
                return True
        return False          

    def get_decade_vacat(self, stem, brch):
        """四值value: 获取'旬首','旬空'."""
        start_idx = (12 - (self.stem.index(stem) - self.brch.index(brch)) % 12) % 12
        decade = f"{self.stem[0]}{self.brch[start_idx]}{self.XUN}"
        vacat = (self.brch[(start_idx + 10) % 12], self.brch[(start_idx + 11) % 12])
        return decade, vacat
    
    def _get_animal_lst(self, day_stem):
        """四值value: 获取六神lst"""
        animalidx = (0, 0, 1, 1, 2, 3, 4, 4, 5, 5) #日干对应六神索引
        stem_idx = self.stem.index(day_stem)
        start_idx = animalidx[stem_idx]
        return self.rotate(self.animal, self.animal[start_idx])

    def _get_mot_lst(self, ininum, state):  
        """六爻value: 获取动静lst"""        
        if state == self.state[1]:  # 主卦
            return [self.mot[3] if char in ['6','9'] else self.mot[2] for char in ininum] # 动, 静
        elif state == self.state[2]:  # 变卦
            return [self.mot[4] if char in ['6','9'] else self.mot[5] for char in ininum] # 变, 重(变卦其他爻)
        else:  # 藏卦
            return [self.mot[0]] * 6 # 藏, 伏待增加(主变无用寻伏神)

    def get_assign_lst(self,hexabin):
        """六爻value: 获取纳干lst,纳支lst"""
        idx_i, idx_u = [self.palace_bin.index(hexabin[i:i+3]) for i in [0, 3]]
        in_stem, up_stem = self.stem[(0, 4, 2, 6, 7, 5, 1, 3)[idx_i]], self.stem[(8, 4, 2, 6, 7, 5, 9, 3)[idx_u]]
        l_stem_lst = [in_stem] * 3 + [up_stem] * 3  # 六爻纳干lst(初爻~上爻)
        start_tuple = tuple(self.brch[b] for b in [0, 2, 4, 0, 1, 3, 7, 5])
        start_i, start_u = start_tuple[idx_i], start_tuple[idx_u]
        brch_list_i, brch_list_u = [self.rotate(self.brch[::2] if s in self.brch[::2] else self.brch[::-2], s) for s in [start_i, start_u]]
        l_brch_lst = brch_list_i[:3] + brch_list_u[3:]  # 六爻纳支lst(初爻~上爻)
        return l_stem_lst, l_brch_lst    

    def check_vacat(self, brch, vacat):
        """通用bool: 判断'地支'旬空"""
        return brch in vacat
        
    def _get_flood_lst(self, pos):
        """六爻link: 判断卦位（内卦 / 外卦）"""
        return self.flood[0] if self.pos.index(pos) < 3 else self.flood[1]  # 内卦, 外卦    

    
    def get_mutal_bin(self, hexabin_1, hexabin_2=None):
        """六爻value: 获取互卦bin"""   
        mutal_bin = hexabin_1[1:4] + hexabin_1[2:5]
        if mutal_bin == hexabin_1 and hexabin_2:
            mutal_bin = hexabin_2[1:4] + hexabin_2[2:5]
        return mutal_bin
    
    def get_trary_bin(self, hexabin):
        """六爻value: 获取错卦bin"""
        trary_bin =  ''.join('1' if c == '0' else '0' for c in hexabin) # 二进制字符串1,0反转
        return trary_bin
    
    def get_inver_bin(self, hexabin):
        """六爻value: 获取综卦bin"""
        inver_bin = hexabin[::-1]  # 二进制字符串左右反转
        return inver_bin
    
    def get_thru_bin(self, hexabin_1, hexabin_2):
        """六爻value: 获取参卦bin"""
        inner_thru_bin, upper_thru_bin = None, None
        if hexabin_1[0:3] != hexabin_2[0:3]:
            inner_thru_bin = hexabin_1[0:3] + hexabin_2[0:3]
        if hexabin_1[3:6] != hexabin_2[3:6]:
            upper_thru_bin = hexabin_1[3:6] + hexabin_2[3:6]       
        return inner_thru_bin, upper_thru_bin
    
    def get_travelhorse(self, brch):
        """获得驿马所在地支"""
        if brch not in self.brch:
            return None
        horse_list = ['巳', '申', '亥', '寅']  # 对应的驿马
        for i, s_set in enumerate(self.uniteset):
            if brch in s_set:
                return horse_list[i]
        return None

    def get_uniteset_star(self, brch, name):
        """获取某马前神煞位置"""
        if brch not in self.brch:
            return None
        if name not in self.uniteset_star:
            return None
        offset = self.uniteset_star.index(name)
        start_list = ['巳', '申', '亥', '寅']
        start = None
        for i, s_set in enumerate(self.uniteset):
            if brch in s_set:
                start = start_list[i]
                break
        if start is None:
            return None
        start_idx = self.brch.index(start)
        target_idx = (start_idx + offset) % 12
        return self.brch[target_idx]  
    
    def get_nobleman(self, stem, hour_brch=None):
        """获取贵人: 甲戊庚牛羊 乙己鼠猴乡 丙丁猪鸡位 六辛逢虎马 壬癸蛇兔藏 """
        if stem not in self.stem:
            return None       
        nobleman_map = {
            '甲': ('丑', '未'),
            '乙': ('子', '申'),
            '丙': ('亥', '酉'),
            '丁': ('亥', '酉'),
            '戊': ('丑', '未'),
            '己': ('子', '申'),
            '庚': ('丑', '未'),
            '辛': ('午', '寅'),
            '壬': ('巳', '卯'),
            '癸': ('巳', '卯'),
        }        
        if hour_brch is None:
            return nobleman_map[stem]        
        if hour_brch not in self.brch:
            return None       
        # 昼贵人时辰范围：卯、辰、巳、午、未、申（含两端）
        day_branches = {'卯', '辰', '巳', '午', '未', '申'}
        if hour_brch in day_branches:
            return (nobleman_map[stem][0],)
        else:
            return (nobleman_map[stem][1],)
        
    def get_heavenjoy(self, brch): # 天喜
        """获取天喜位置"""
        if brch not in self.brch:
            return None
        idx = self.brch.index(brch)
        target_idx = (9 - idx) % 12
        return self.brch[target_idx]
    
    
    def get_daysalary(self, stem):
        """获取日禄所在地支（干之临官）"""
        if stem not in self.stem:
            return None
        for brch in self.brch:
            stage_tuple = self.stem_stage_map.get((brch, stem))
            if stage_tuple and stage_tuple[0] == self.ESTABLISH:
                return brch
        return None

    def get_dayvirtue(self, stem):
        """获取日德所在地支(阳干之临官，阴干合干之临官)"""
        if stem not in self.stem:
            return None
        stem_idx = self.stem.index(stem)
        target_stem = self.pair_map[stem][0] if stem_idx % 2 == 1 else stem
        for brch in self.brch:
            stage_tuple = self.stem_stage_map.get((brch, target_stem))
            if stage_tuple and stage_tuple[0] == self.ESTABLISH:
                return brch
            
    def get_monthvirtue(self, month_brch):
        """获取月德所在地支(寅午戌月丙, 亥卯未月甲, 申子辰月壬, 巳酉丑月庚)"""
        if month_brch not in self.brch:
            return None
        # 遍历三合局集合，找到包含 month_brch 的那一组
        for i, s in enumerate(self.uniteset):
            if month_brch in s:
                # 索引对应关系：0亥卯未→甲，1寅午戌→丙，2巳酉丑→庚，3申子辰→壬
                stem_map = ['甲', '丙', '庚', '壬']
                return stem_map[i]
            
    def get_brchvirtue(self, day_brch):
        """获取支德所在地支(日支顺五位)"""
        if day_brch not in self.brch:
            return None
        idx = self.brch.index(day_brch)
        target_idx = (idx + 5) % 12
        return self.brch[target_idx]
    
    def get_heavenvirtue(self, month_brch):
        """获取天德所在天干或八卦"""
        if month_brch not in self.brch:
            return None
        # 1. 找到所属三合局索引 (顺序固定: 0亥卯未,1寅午戌,2巳酉丑,3申子辰)
        idx = None
        for i, s in enumerate(self.uniteset):
            if month_brch in s:
                idx = i
                break
        if idx is None:
            return None  # 理论上不会发生

        # 2. 获取月份地支的孟仲季属性
        rank = self.brch2rank(month_brch)  # 返回 self.SENIOR / MIDDLE / JUNIOR
        # 3. 定义各局对应的阴干、阳干、墓卦（按局索引顺序）
        yin_stems = [self.S_YI, self.S_DING, self.S_XIN, self.S_GUI]   # 木、火、金、水 阴干
        yang_stems = [self.S_JIA, self.S_BIN, self.S_GEN, self.S_REN]  # 木、火、金、水 阳干
        tomb_trigrams = ['坤', '乾', '艮', '巽']  # 木、火、金、水 墓卦
        # 4. 根据孟仲季返回对应值
        if rank == self.SENIOR:      # 四生月 → 阴干
            return (yin_stems[idx],)
        elif rank == self.MIDDLE:    # 四旺月 → 墓卦
            return (tomb_trigrams[idx],)
        elif rank == self.JUNIOR:    # 四季月 → 阳干
            return (yang_stems[idx],)
        else:
            return None



    def get_pool(self, brch): # 咸池(和岁煞重合)
        """获取咸池所在地支"""
        if brch not in self.brch:
            return None
        pool_map = ['子', '卯', '午', '酉']
        for i, s_set in enumerate(self.uniteset):
            if brch in s_set:
                return pool_map[i]
        return None
    
    def get_shengqi(self, brch):
        """获取生气所在地支(月支逆行2位)"""
        if brch not in self.brch:
            return None
        idx = self.brch.index(brch)
        shengqi_idx = (idx - 2) % 12  # 逆向2位
        return self.brch[shengqi_idx]

    def get_siqi(self, brch):
        """获取死气所在地支(月支逆行2位, 再取相冲)"""
        if brch not in self.brch:
            return None
        idx = self.brch.index(brch)
        shengqi_idx = (idx - 8) % 12  # 逆向2位
        return self.brch[shengqi_idx]
    
    def get_xunji(self, decade):
        """获取旬奇所在地支(甲子旬甲戌旬在丑, 甲申旬甲午旬在子, 甲辰旬甲寅旬在亥)"""
        brch_idx = self.decade.index(decade) // 2
        xunji_brch_lst = [(self.brch.index('丑') - i) % 12 for i in range(3)]  # [丑, 子, 亥]
        return self.brch[xunji_brch_lst[brch_idx]]

    def get_xunyi(self, decade):
        """获取旬仪所在地支(旬首地支)"""
        decade_idx = self.decade.index(decade)
        base_idx = self.brch.index('子')
        target_idx = (base_idx - 2 * decade_idx) % 12
        return self.brch[target_idx]

    def get_dinghorse(self, decade):
        """获取丁马所在地支(旬内遁丁的地支)"""
        brch = self.decade2brch4key(decade, self.S_DING)
        return brch
    
    def get_heavenhorse(self, month_brch):
        """获取天马所在地支(寅月起午, 顺行6阳位)"""
        idx = self.brch.index(month_brch) % 6
        map = [self.B_YIN, self.B_CHEN, self.B_WU, self.B_SHEN, self.B_XU, self.B_ZI]
        brch = map[idx]
        return brch

    _HOUR_STEM_CACHE = {}
    _YEAR_PILLAR_CACHE = {}
    _DAY_PILLAR_CACHE = {}
    _TERM_CACHE = {}

    def get_month_stem_lst(self, year_stem):
        "五虎遁_据年干获取月干lst"
        year_stem_idx = self.stem.index(year_stem)
        # 甲己之年丙作首，乙庚之年戊为头，丙辛之年寻庚起，丁壬壬寅顺行流，戊癸何方发，甲寅好追求
        start_idx = (2 + 2 * (year_stem_idx % 5)) % 10
        start_stem = self.stem[start_idx]
        rotated_stem_lst = self.rotate(self.stem, start_stem)
        return [rotated_stem_lst[i % len(self.stem)] for i in range(12)]

    def get_first_day_pillar(self, year):
        """据年获取元旦日柱"""
        base_year = 1970
        base_pillar = self.stem[0] + self.brch[0]
        base_pillar_idx = self.pillar.index(base_pillar)
        base_date = datetime.datetime(base_year, 1, 1)
        target_date = datetime.datetime(year, 1, 1)
        total_days = (target_date - base_date).days
        first_day_idx = (base_pillar_idx + total_days) % 60
        return self.pillar[first_day_idx]

    def get_hour_stem_lst(self, day_stem):
        """五鼠遁_据日干获取时干lst"""
        if day_stem in self._HOUR_STEM_CACHE:
            return self._HOUR_STEM_CACHE[day_stem]
        day_stem_idx = self.stem.index(day_stem)
        # 甲己还加甲；乙庚丙作初；丁壬庚子居；戊癸何方发，壬子是真途。
        start_idx = (day_stem_idx % 5) * 2
        start_stem = self.stem[start_idx]
        rotated_stem_lst = self.rotate(self.stem, start_stem)
        res = [rotated_stem_lst[i % len(self.stem)] for i in range(12)]
        self._HOUR_STEM_CACHE[day_stem] = res
        return res

    def get_year_pillar(self, dt):
        """据年获取年柱"""
        year = dt.year
        if year in self._YEAR_PILLAR_CACHE:
            return self._YEAR_PILLAR_CACHE[year]
        try:
            base_year = -57
            pillar_idx = (year - base_year) % 60
            year_pillar = self.pillar[pillar_idx]
            res = (year_pillar[0], year_pillar[1])
            self._YEAR_PILLAR_CACHE[year] = res
            return res
        except:
            default = (self.stem[0], self.brch[0])
            self._YEAR_PILLAR_CACHE[year] = default
            return default

    def get_term_datetime(self, year: int, term_name: str, tz=None) -> datetime.datetime:
        """获取指定节气的公历时间，若 lunar-python 未安装，使用平气法（误差大）"""
        cache_key = (year, term_name)
        if tz is None:
            tz = self.UTC_PLUS_8
        if cache_key in self._TERM_CACHE:
            return self._TERM_CACHE[cache_key]

        try:
            from lunar_python import Solar
            solar = Solar.fromYmd(year, 1, 1)
            jieqi_dict = solar.getJieQiTable()  # 返回 {节气名: Solar对象}
            if term_name not in jieqi_dict:
                raise ValueError(f"节气 '{term_name}' 在 {year} 年不存在")
            jieqi_solar = jieqi_dict[term_name]
            y = jieqi_solar.getYear()
            m = jieqi_solar.getMonth()
            d = jieqi_solar.getDay()
            hour = jieqi_solar.getHour()
            minute = jieqi_solar.getMinute()
            second = jieqi_solar.getSecond()
            dt = datetime.datetime(y, m, d, hour, minute, second, tzinfo=self.UTC_PLUS_8)
        except ImportError:
            # 若未安装 lunar-python，回退到平气法并给出警告
            print(f"警告: lunar-python 未安装，{year}年{term_name}使用平气法，误差较大。")
            dt = self._get_term_datetime_pingqi(year, term_name, tz)
        except Exception as e:
            raise RuntimeError(f"获取节气时间失败: {e}")

        if tz != dt.tzinfo:
            dt = dt.astimezone(tz)
        self._TERM_CACHE[cache_key] = dt
        return dt

    def get_month_pillar(self, dt, year_stem=None):
        """据节气获取月柱"""
        year = dt.year
        node_lst = self.term[::2]
        month_brch_lst = self.rotate(self.brch, self.brch[2])
        node_time_lst = [self.get_term_datetime(year, b) for b in node_lst]
        new_start_node_time = self.get_term_datetime(year+1, node_lst[0])

        month_brch = self.brch[2] # 获取月支
        for idx in range(12):
            node_time = node_time_lst[idx]
            next_node_time = node_time_lst[idx+1] if idx < 11 else new_start_node_time
            if node_time <= dt < next_node_time:
                month_brch = month_brch_lst[idx]
                break

        start_node_time = node_time_lst[0] # 获取月干
        year_for_stem = year - 1 if dt < start_node_time else year
        if year_stem is None:
            year_for_stem_dt = datetime.datetime(year_for_stem, 1, 1)
            year_stem, _ = self.get_year_pillar(year_for_stem_dt)
        month_stem_lst = self.get_month_stem_lst(year_stem)
        month_idx = self.brch.index(month_brch)
        month_stem = month_stem_lst[month_idx]

        return month_stem, month_brch

    def get_day_pillar(self, dt):
        """据日获取日柱"""
        target_date = dt + datetime.timedelta(days=1) if dt.hour >= 23 else dt #子时跨日

        cache_key = (target_date.year, target_date.month, target_date.day)
        if cache_key in self._DAY_PILLAR_CACHE:
            return self._DAY_PILLAR_CACHE[cache_key]

        try:
            y, m, d = target_date.year, target_date.month, target_date.day
            first_day_pillar = self.get_first_day_pillar(y)
            first_day_idx = self.pillar.index(first_day_pillar)
            first_day = datetime.datetime(y, 1, 1)
            target_day = datetime.datetime(y, m, d)
            days_diff = (target_day - first_day).days
            idx = (first_day_idx + days_diff) % 60
            day_pillar = (self.pillar[idx][0], self.pillar[idx][1])
        except:
            days_diff = (dt - datetime.datetime(1970, 1, 1)).days
            day_pillar = self.pillar[days_diff % 60]

        self._DAY_PILLAR_CACHE[cache_key] = day_pillar
        return day_pillar[0], day_pillar[1]

    def get_hour_pillar(self, dt, day_stem=None):
        """据时获取时柱"""
        if day_stem is None:
            day_stem, _ = self.get_day_pillar(dt)
        total_minutes = dt.hour * 60 + dt.minute
        hour_idx = (total_minutes + 60) // 120 % 12
        hour_stem_lst = self.get_hour_stem_lst(day_stem)
        return hour_stem_lst[hour_idx], self.brch[hour_idx]

    def get_four_pillar(self, dt):
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=self.UTC_PLUS_8)
        else:
            dt = dt.astimezone(self.UTC_PLUS_8)
        year_stem, year_brch = self.get_year_pillar(dt)
        month_stem, month_brch = self.get_month_pillar(dt, year_stem=year_stem)
        day_stem, day_brch = self.get_day_pillar(dt)
        hour_stem, hour_brch = self.get_hour_pillar(dt, day_stem=day_stem)
        return (
year_stem, year_brch, month_stem, month_brch, day_stem, day_brch, hour_stem, hour_brch
)
    
    def get_pillars_batch(self, dt_list):
        """批量获取四值"""
        self._TERM_CACHE.clear()
        self._HOUR_STEM_CACHE.clear()
        self._DAY_PILLAR_CACHE.clear()
        self._YEAR_PILLAR_CACHE.clear()
        return [self.get_four_pillars(dt) for dt in dt_list]

    def get_pillars_system_time(self):
        return self.get_four_pillars(datetime.datetime.now())


    def get_moon_mansion(self, dt: datetime.datetime) -> tuple[float, str | None]:    
        """获取月宿"""
        """
在浏览器中打开以下镜像链接，下载 de421.bsp 文件（约 16MB）：
NASA JPL 官方镜像（建议优先使用）：
https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de421.bsp
备用镜像（如果官方慢）：
https://gitlab.com/chrispwarren/transit/-/raw/master/de421.bsp?inline=false
下载后，将 de421.bsp 文件放到与 initial.py 相同的目录
（即 C:\Users\lisnangwang\Desktop\记录卦例工程文件trae\），
然后重新运行脚本。Skyfield 会直接使用本地文件，不再下载。"""
        # 二十八宿现代黄道边界（黄经）
        XINGSU =[
    (self.HORN, 350.00, 1.00),    # 角 → self.HORN
    (self.NECK, 1.00, 12.00),    # 亢 → self.NECK
    (self.ROOT, 12.00, 24.00),    # 氐 → self.ROOT
    (self.ROOM, 24.00, 32.00),    # 房 → self.ROOM
    (self.HEART, 32.00, 41.00),   # 心 → self.HEART
    (self.TAIL, 41.00, 54.00),    # 尾 → self.TAIL
    (self.BASKET, 54.00, 63.00),  # 箕 → self.BASKET
    (self.DIPPER, 63.00, 75.00),  # 斗 → self.DIPPER
    (self.OX, 75.00, 85.00),      # 牛 → self.OX
    (self.GIRL, 85.00, 95.00),    # 女 → self.GIRL
    (self.VOID, 95.00, 106.00),    # 虚 → self.VOID
    (self.ROOFTOP, 106.00, 120.00), # 危 → self.ROOFTOP
    (self.CAMP, 120.00, 134.00),    # 室 → self.CAMP
    (self.WALL, 134.00, 146.00),    # 壁 → self.WALL
    (self.LEGS, 146.00, 156.00),    # 奎 → self.LEGS
    (self.BOND, 156.00, 166.00),    # 娄 → self.BOND
    (self.STOMACH, 166.00, 176.00), # 胃 → self.STOMACH
    (self.HAIR, 176.00, 186.00),    # 昴 → self.HAIR
    (self.NET, 186.00, 197.00),     # 毕 → self.NET
    (self.BEAK, 197.00, 200.00),    # 觜 → self.BEAK
    (self.TRIAD, 200.00, 212.00),   # 参 → self.TRIAD
    (self.WELL, 212.00, 226.00),    # 井 → self.WELL
    (self.GHOST, 226.00, 236.00),   # 鬼 → self.GHOST
    (self.WILLOW, 236.00, 246.00),  # 柳 → self.WILLOW
    (self.STAR, 246.00, 256.00),    # 星 → self.STAR
    (self.SPREAD, 256.00, 268.00),  # 张 → self.SPREAD
    (self.WINGS, 268.00, 283.00),   # 翼 → self.WINGS
    (self.CHARIOT, 283.00, 350.00), # 轸 → self.CHARIOT
]
        t = self.ts.utc(dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second)
        astrometric = self.earth.at(t).observe(self.moon)
        lat, lon, distance = astrometric.ecliptic_latlon()
        lon_deg = lon.degrees % 360.0

        for name, start, end in XINGSU:
            if start < end:
                if start <= lon_deg < end:
                    return lon_deg, name
            else:
                if lon_deg >= start or lon_deg < end:
                    return lon_deg, name
        return lon_deg, None


    def get_annual_brch(self,birth_brch, is_male, year_brch):
        """根据本命支, 男女, 年支获取行年支"""
        annual_brch = 'initial文件的get_annual_brch处理行年失败'
        if is_male:
            offset = (self.brch.index(year_brch) - self.brch.index(birth_brch)) % 12
            idx = (self.brch.index(self.B_YIN) + offset) % 12
            annual_brch = self.brch[idx]
        if not is_male:
            offset = (self.brch.index(year_brch) - self.brch.index(birth_brch)) % 12
            idx = (self.brch.index(self.B_SHEN) - offset) % 12
            annual_brch = self.brch[idx]      
        return annual_brch

if __name__ == "__main__":
    ic = IniConfig()
    print("="*60)
    print("【二十八星宿（月宿）功能测试】")
    print("="*60)

    # 测试多个日期（UTC时间）
    test_dates = [
        datetime.datetime(2024, 1, 1, 0, 0, 0),
        datetime.datetime(2024, 2, 1, 12, 0, 0),
        datetime.datetime(2024, 3, 20, 12, 0, 0),  # 春分附近
        datetime.datetime(2024, 4, 1, 0, 0, 0),
        datetime.datetime(2024, 5, 1, 6, 0, 0),
        datetime.datetime(2024, 6, 21, 0, 0, 0),   # 夏至
        datetime.datetime(2024, 7, 1, 18, 0, 0),
        datetime.datetime(2024, 8, 1, 12, 0, 0),
        datetime.datetime(2024, 9, 22, 12, 0, 0),  # 秋分附近
        datetime.datetime(2024, 10, 1, 0, 0, 0),
        datetime.datetime(2024, 11, 1, 8, 0, 0),
        datetime.datetime(2024, 12, 21, 0, 0, 0),  # 冬至
        datetime.datetime(2025, 1, 1, 0, 0, 0),
        datetime.datetime(2025, 3, 1, 0, 0, 0),
        datetime.datetime(2025, 6, 1, 12, 0, 0),
        datetime.datetime(2025, 9, 1, 0, 0, 0),
        datetime.datetime(2025, 12, 1, 0, 0, 0),
        datetime.datetime(2026, 1, 1, 0, 0, 0),
    ]

    print("月宿测试结果（UTC 时间）：")
    for dt in test_dates:
        lon, name = ic.get_moon_mansion(dt)
        print(f"{dt} -> 黄经: {lon:.4f}°, 星宿: {name}")
    print()

    # 边界测试：角宿（跨越0°）
    print("--- 边界测试（角宿范围 350°~1°） ---")
    boundary_dates = [
        datetime.datetime(2024, 1, 2, 12, 0, 0),   # 需实际验证，仅为示例
        datetime.datetime(2024, 1, 3, 0, 0, 0),
        datetime.datetime(2024, 1, 3, 12, 0, 0),
    ]
    for dt in boundary_dates:
        lon, name = ic.get_moon_mansion(dt)
        print(f"{dt} -> 黄经: {lon:.4f}°, 星宿: {name}")
    print()

    # 闰月测试（天文计算不受农历闰月影响，但验证代码稳定性）
    print("--- 闰月日期测试（2025年闰六月） ---")
    leap_dates = [
        datetime.datetime(2025, 7, 25, 0, 0, 0),   # 闰六月初一附近
        datetime.datetime(2025, 8, 25, 0, 0, 0),   # 闰六月廿五
    ]
    for dt in leap_dates:
        lon, name = ic.get_moon_mansion(dt)
        print(f"{dt} -> 黄经: {lon:.4f}°, 星宿: {name}")
    print()

    # 与 lunar-python 对比（需安装 lunar_python）
    try:
        from lunar_python import Lunar
        print("--- 与 lunar-python 结果对比 ---")
        compare_dates = [
            datetime.datetime(2024, 1, 1, 0, 0, 0),
            datetime.datetime(2024, 3, 20, 12, 0, 0),
            datetime.datetime(2024, 6, 21, 0, 0, 0),
            datetime.datetime(2024, 9, 22, 12, 0, 0),
            datetime.datetime(2024, 12, 21, 0, 0, 0),
        ]
        for dt in compare_dates:
            lon, name_sky = ic.get_moon_mansion(dt)
            lunar = Lunar.fromDate(dt)
            name_lunar = lunar.getXiu().getName()
            same = "✓" if name_sky == name_lunar else "✗"
            print(f"{dt} UTC -> Skyfield: {name_sky}, lunar-python: {name_lunar} {same}")
        print()
    except ImportError:
        print("（未安装 lunar-python，跳过对比测试）\n")
    # ========== 四柱八字功能测试 ==========
    print("\n【四柱八字功能测试】")
    print("="*60)
    test_datetimes = [
        ("2024-02-29 12:00", datetime.datetime(2024, 2, 29, 12, 0, tzinfo=ic.UTC_PLUS_8)),
        ("2023-01-01 00:00", datetime.datetime(2023, 1, 1, 0, 0, tzinfo=ic.UTC_PLUS_8)),
        ("2025-05-31 12:00", datetime.datetime(2025, 5, 31, 12, 0, tzinfo=ic.UTC_PLUS_8)),
        ("2024-02-04 16:27", datetime.datetime(2024, 2, 4, 16, 27, tzinfo=ic.UTC_PLUS_8)),  # 立春附近
        ("2024-12-21 17:20", datetime.datetime(2024, 12, 21, 17, 20, tzinfo=ic.UTC_PLUS_8)), # 冬至附近
    ]
    for desc, dt in test_datetimes:
        print(f"\n测试用例: {desc}")
        try:
            result = ic.get_four_pillars(dt)
            print(f"  年柱: {result['年干']}{result['年支']}")
            print(f"  月柱: {result['月干']}{result['月支']}")
            print(f"  日柱: {result['日干']}{result['日支']}")
            print(f"  时柱: {result['时干']}{result['时支']}")
        except Exception as e:
            print(f"  错误: {e}")

    print("\n【brch2phase4stage 专项测试】")
    print("="*60)

    # 0参数
    print("0参数:", ic.brch2phase4stage(), "预期:", ic.stage)

    # 1参数（校验）
    print("1参数('sprout'):", ic.brch2phase4stage(a='sprout'), "预期: 'sprout'")
    print("1参数('子'):", ic.brch2phase4stage(a='子'), "预期: None")

    # 2参数：地支 + 五行 → 求长生
    print("(子, 'water'):", ic.brch2phase4stage(a='子', b='water'), "预期: ('flourish',)")  # 水帝旺在子
    print("('water', 子):", ic.brch2phase4stage(a='water', b='子'), "预期: ('flourish',)")  # 逆序

    # 2参数：五行 + 长生 → 求地支
    print("('water', 'flourish'):", ic.brch2phase4stage(a='water', b='flourish'), "预期: ('子',)")  # 水帝旺在子
    print("('flourish', 'water'):", ic.brch2phase4stage(a='flourish', b='water'), "预期: ('子',)")  # 逆序

    # 2参数：地支 + 长生 → 求五行
    print("(子, 'flourish'):", ic.brch2phase4stage(a='子', b='flourish'), "预期: ('water', 'earth')")  # 子帝旺对应水和土（如果水土同宫）
    print("('flourish', 子):", ic.brch2phase4stage(a='flourish', b='子'), "预期: ('water', 'earth')")  # 逆序

    # 3参数校验
    print("(子, 'water', 'flourish'):", ic.brch2phase4stage(a='子', b='water', c='flourish'), "预期: True")
    print("(子, 'water', 'sprout'):", ic.brch2phase4stage(a='子', b='water', c='sprout'), "预期: False")
    print("(子, 'flourish', 'water'):", ic.brch2phase4stage(a='子', b='flourish', c='water'), "预期: True")  # 注意参数顺序，此时 order 会分配角色

    # 其他组合测试
    print("(寅, 'wood'):", ic.brch2phase4stage(a='寅', b='wood'), "预期: ('establish',)")  # 木临官在寅
    print("('wood', 'establish'):", ic.brch2phase4stage(a='wood', b='establish'), "预期: ('寅',)")
    print("(寅, 'establish'):", ic.brch2phase4stage(a='寅', b='establish'), "预期: ('wood',)")

    # 多个匹配测试（取决于 phase_start_lst 设置）
    print("(巳, 'fire'):", ic.brch2phase4stage(a='巳', b='fire'), "预期: ('establish',)")  # 火临官在巳
    print("(巳, 'water'):", ic.brch2phase4stage(a='巳', b='water'), "预期: ('extinct',)")   # 水绝在巳

    # 非法参数测试
    print("非法参数(子, 'foo'):", end=" ")
    try:
        print(ic.brch2phase4stage(a='子', b='foo'))
    except ValueError as e:
        print("捕获异常:", e)

    print("="*60)
        # ========== polar2polar4approp 测试 ==========
    print("\n【polar2polar4approp 测试】")
    print("="*60)
    # 0参数
    print("0参数:", ic.polar2polar4approp(), "预期:", ic.approp)
    # 1参数校验
    print("1参数(True):", ic.polar2polar4approp(a=ic.PROP), "预期: True")
    print("1参数('yin'):", ic.polar2polar4approp(a='yin'), "预期: None")
    # 2参数 (s, v) 求 o
    print("(yang, True):", ic.polar2polar4approp(a='yang', b=ic.PROP), "预期: ('yang',)")
    print("(yang, False):", ic.polar2polar4approp(a='yang', b=ic.IMPROP), "预期: ('yin',)")
    # 2参数 (s, o) 求 v
    print("(yang, yang):", ic.polar2polar4approp(a='yang', b='yang'), "预期: (True,)")
    print("(yang, yin):", ic.polar2polar4approp(a='yang', b='yin'), "预期: (False,)")
    # 2参数 (v, o) 求 s
    print("(True, yang):", ic.polar2polar4approp(a=ic.PROP, b='yang'), "预期: ('yang',)")
    print("(False, yang):", ic.polar2polar4approp(a=ic.IMPROP, b='yang'), "预期: ('yin',)")
    # 3参数校验
    print("(yang, True, yang):", ic.polar2polar4approp(a='yang', b=ic.PROP, c='yang'), "预期: True")
    print("(yang, False, yang):", ic.polar2polar4approp(a='yang', b=ic.IMPROP, c='yang'), "预期: False")
    # 异常
    try:
        ic.polar2polar4approp(a='foo')
    except ValueError as e:
        print("异常('foo'):", e)
    print("="*60)

    # ========== phase2phase4relat 测试 ==========
    print("\n【phase2phase4relat 测试】")
    print("="*60)
    # 0参数
    print("0参数:", ic.phase2phase4relat(), "预期:", ic.relat)
    # 1参数校验
    print("1参数('gen'):", ic.phase2phase4relat(a='gen'), "预期: 'gen'")
    print("1参数('wood'):", ic.phase2phase4relat(a='wood'), "预期: None")
    # 2参数 (s, v) 求 o
    print("(wood, 'gen'):", ic.phase2phase4relat(a='wood', b='gen'), "预期: ('fire',)")  # 木生火
    print("(metal, 'rest'):", ic.phase2phase4relat(a='metal', b='rest'), "预期: ('wood',)") # 金克木
    # 2参数 (s, o) 求 v
    print("(wood, fire):", ic.phase2phase4relat(a='wood', b='fire'), "预期: ('gen',)")
    print("(metal, wood):", ic.phase2phase4relat(a='metal', b='wood'), "预期: ('rest',)")
    # 2参数 (v, o) 求 s
    print("('gen', fire):", ic.phase2phase4relat(a='gen', b='fire'), "预期: ('wood',)")
    print("('rest', wood):", ic.phase2phase4relat(a='rest', b='wood'), "预期: ('metal',)")
    # 3参数校验
    print("(wood, 'gen', fire):", ic.phase2phase4relat(a='wood', b='gen', c='fire'), "预期: True")
    print("(wood, 'gen', metal):", ic.phase2phase4relat(a='wood', b='gen', c='metal'), "预期: False")
    # 异常
    try:
        ic.phase2phase4relat(a='foo')
    except ValueError as e:
        print("异常('foo'):", e)
    print("="*60)

    # ========== stem2stem4bind 测试 ==========
    print("\n【stem2stem4bind 测试】")
    print("="*60)
    # 0参数
    print("0参数:", ic.stem2stem4bind(), "预期:", ic.bind)
    # 1参数校验
    print("1参数('pair'):", ic.stem2stem4bind(a='pair'), "预期: 'pair'")
    print("1参数('甲'):", ic.stem2stem4bind(a='甲'), "预期: None")
    # 2参数 (s, v) 求 o
    print("(甲, 'pair'):", ic.stem2stem4bind(a='甲', b='pair'), "预期: ('己',)")
    print("(甲, 'virtue'):", ic.stem2stem4bind(a='甲', b='virtue'), "预期: ('甲',)")
    print("(乙, 'virtue'):", ic.stem2stem4bind(a='乙', b='virtue'), "预期: ('庚',)")
    print("(甲, 'jar'):", ic.stem2stem4bind(a='甲', b='jar'), "预期: ('庚',)")
    # 2参数 (s, o) 求 v
    print("(甲, 己):", ic.stem2stem4bind(a='甲', b='己'), "预期: ('pair',)")
    print("(甲, 甲):", ic.stem2stem4bind(a='甲', b='甲'), "预期: ('virtue',)")
    print("(乙, 庚):", ic.stem2stem4bind(a='乙', b='庚'), "预期: ('virtue',)")
    print("(甲, 庚):", ic.stem2stem4bind(a='甲', b='庚'), "预期: ('jar',)")
    # 2参数 (v, o) 求 s
    print("('pair', 己):", ic.stem2stem4bind(a='pair', b='己'), "预期: ('甲',)")
    print("('virtue', 甲):", ic.stem2stem4bind(a='virtue', b='甲'), "预期: ('甲','己')")
    print("('virtue', 庚):", ic.stem2stem4bind(a='virtue', b='庚'), "预期: ('乙','庚')")
    print("('jar', 庚):", ic.stem2stem4bind(a='jar', b='庚'), "预期: ('甲',)")
    # 3参数校验
    print("(甲, 'pair', 己):", ic.stem2stem4bind(a='甲', b='pair', c='己'), "预期: True")
    print("(甲, 'pair', 庚):", ic.stem2stem4bind(a='甲', b='pair', c='庚'), "预期: False")
    # 异常
    try:
        ic.stem2stem4bind(a='foo')
    except ValueError as e:
        print("异常('foo'):", e)
    print("="*60)

    # ========== brch2brch4act 测试 ==========
    print("\n【brch2brch4act 测试】")
    print("="*60)
    # 0参数
    print("0参数:", ic.brch2brch4act(), "预期:", ic.act)
    # 1参数校验
    print("1参数('clash'):", ic.brch2brch4act('clash'), "预期: 'clash'")
    print("1参数('子'):", ic.brch2brch4act('子'), "预期: None")
    # 2参数 (s, v) 求 o
    print("(子, 'clash'):", ic.brch2brch4act('子', 'clash'), "预期: ('午',)")
    print("(子, 'combo'):", ic.brch2brch4act('子', 'combo'), "预期: ('丑',)")
    # 2参数 (s, o) 求 v
    print("(子, 午):", ic.brch2brch4act('子', '午'), "预期: ('clash',)")
    print("(子, 丑):", ic.brch2brch4act('子', '丑'), "预期: ('combo',)")
    print("(寅, 巳):", ic.brch2brch4act('寅', '巳'), "预期: ('punish',) 或 ('harm','punish')")  # 取决于映射
    # 2参数 (v, o) 求 s
    print("('clash', 午):", ic.brch2brch4act('clash', '午'), "预期: ('子',)")
    print("('combo', 丑):", ic.brch2brch4act('combo', '丑'), "预期: ('子',)")
    # 3参数校验
    print("(子, 'clash', 午):", ic.brch2brch4act('子', 'clash', '午'), "预期: True")
    print("(子, 'clash', 丑):", ic.brch2brch4act('子', 'clash', '丑'), "预期: False")
    # 异常
    try:
        ic.brch2brch4act('foo')
    except ValueError as e:
        print("异常('foo'):", e)
    print("="*60)
    # ========== brch2trigram4pheno 测试 ==========
    print("\n【brch2trigram4pheno 测试】")
    print("="*60)
    # 0参数
    print("0参数:", ic.brch2trigram4pheno(), "预期:", ic.pheno)
    # 1参数校验
    print("1参数('旺'):", ic.brch2trigram4pheno(a='旺'), "预期: '旺'")
    print("1参数('子'):", ic.brch2trigram4pheno(a='子'), "预期: None")
    # 2参数 (s, v) -> 求 o (地支+八卦 -> 卦候)
    print("(子, 乾):", ic.brch2trigram4pheno(a='子', b='乾'), "预期: 某个卦候（如'废'）")
    # 2参数 (s, o) -> 求 v (地支+卦候 -> 八卦)
    print("(子, '旺'):", ic.brch2trigram4pheno(a='子', b='旺'), "预期: 某个八卦（如'坎'）")
    # 2参数 (v, o) -> 求 s (八卦+卦候 -> 地支)
    print("(乾, '旺'):", ic.brch2trigram4pheno(a='乾', b='旺'), "预期: 可能的地支集合")
    # 3参数校验
    res = ic.brch2trigram4pheno(a='子', b='乾', c='旺')
    print("(子,乾,'旺'):", res, "预期: True/False")
    # 异常
    try:
        ic.brch2trigram4pheno(a='foo')
    except ValueError as e:
        print("异常('foo'):", e)
    print("="*60)