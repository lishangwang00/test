# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8') 
from initial import IniConfig
ini = IniConfig() 

def innate_build(score_1, score_2):
    u_idx = score_1 % 8 - 1
    i_idx = (score_1 + score_2) % 8 - 1
    m_idx = (score_1 + score_2) % 6 - 1
    u_bin, i_bin = ini.FX_tribin[u_idx], ini.FX_tribin[i_idx]
    fly_bin = i_bin + u_bin
    original = fly_bin[m_idx]
    new_val = '1' if original == '0' else '0'
    xfrm_bin = ini.replace_at_idx(fly_bin, m_idx, new_val)
    mutal_bin = ini.get_mutal_bin(fly_bin, xfrm_bin)
    trary_bin = ini.get_trary_bin(fly_bin)
    inver_bin = ini.get_inver_bin(fly_bin)
    thru_bin_1, thru_bin_2 = ini.get_thru_bin(fly_bin, xfrm_bin)
    thru_bin = thru_bin_1 if thru_bin_1 else thru_bin_2
    return fly_bin, mutal_bin, xfrm_bin, trary_bin, inver_bin, thru_bin

def acquired_build(object_trigram, direct_trigram, hour_brch):
    i_num = ini.FX_trigram.index(direct_trigram) + 1
    u_num = ini.FX_trigram.index(object_trigram) + 1
    h_num = ini.brch.index(hour_brch) + 1
    m_num = (i_num + u_num + h_num) % 6 - 1
    i_bin = ini.FX_tribin[i_num - 1]
    u_bin = ini.FX_tribin[u_num - 1]
    fly_bin = i_bin + u_bin
    original = fly_bin[m_num]
    new_val = '1' if original == '0' else '0'
    xfrm_bin = ini.replace_at_idx(fly_bin, m_num, new_val)
    mutal_bin = ini.get_mutal_bin(fly_bin, xfrm_bin)
    trary_bin = ini.get_trary_bin(fly_bin)
    inver_bin = ini.get_inver_bin(fly_bin)
    thru_bin_1, thru_bin_2 = ini.get_thru_bin(fly_bin, xfrm_bin)
    thru_bin = thru_bin_1 if thru_bin_1 else thru_bin_2 
    return fly_bin, mutal_bin, xfrm_bin, trary_bin, inver_bin, thru_bin


# ========== 测试代码 ==========
def test_innate_build():
    print("\n【测试先天起卦法 innate_build】")
    print("=" * 60)

    # 用例1: 1,1 → 泽天夬，二爻动
    fly, mutal, xfrm, trary, inver, thru = innate_build(1, 1)
    expected_fly = "110111"
    expected_xfrm = "100111"
    expected_trary = "001000"
    expected_inver = "111011"
    print("用例1 (1,1):")
    print(f"  本卦: 实际={fly}, 预期={expected_fly} {'✓' if fly == expected_fly else '✗'}")
    print(f"  变卦: 实际={xfrm}, 预期={expected_xfrm} {'✓' if xfrm == expected_xfrm else '✗'}")
    print(f"  错卦: 实际={trary}, 预期={expected_trary} {'✓' if trary == expected_trary else '✗'}")
    print(f"  综卦: 实际={inver}, 预期={expected_inver} {'✓' if inver == expected_inver else '✗'}")
    print(f"  互卦: {mutal} (仅检查长度) {'✓' if isinstance(mutal, str) and len(mutal) == 6 else '✗'}")
    print(f"  参卦: {thru} (仅检查长度) {'✓' if isinstance(thru, str) and len(thru) == 6 else '✗'}")
    print()

    # 用例2: 3,6 → 天火同人，三爻动
    fly, mutal, xfrm, trary, inver, thru = innate_build(3, 6)
    expected_fly = "111101"
    expected_xfrm = "110101"
    expected_trary = "000010"
    expected_inver = "101111"
    print("用例2 (3,6):")
    print(f"  本卦: 实际={fly}, 预期={expected_fly} {'✓' if fly == expected_fly else '✗'}")
    print(f"  变卦: 实际={xfrm}, 预期={expected_xfrm} {'✓' if xfrm == expected_xfrm else '✗'}")
    print(f"  错卦: 实际={trary}, 预期={expected_trary} {'✓' if trary == expected_trary else '✗'}")
    print(f"  综卦: 实际={inver}, 预期={expected_inver} {'✓' if inver == expected_inver else '✗'}")
    print(f"  互卦: {mutal} {'✓' if isinstance(mutal, str) and len(mutal) == 6 else '✗'}")
    print(f"  参卦: {thru} {'✓' if isinstance(thru, str) and len(thru) == 6 else '✗'}")
    print()

    # 用例3: 8,8 → 坤为地，四爻动
    fly, mutal, xfrm, trary, inver, thru = innate_build(8, 8)
    expected_fly = "000000"
    expected_xfrm = "000100"
    expected_trary = "111111"
    expected_inver = "000000"
    print("用例3 (8,8):")
    print(f"  本卦: 实际={fly}, 预期={expected_fly} {'✓' if fly == expected_fly else '✗'}")
    print(f"  变卦: 实际={xfrm}, 预期={expected_xfrm} {'✓' if xfrm == expected_xfrm else '✗'}")
    print(f"  错卦: 实际={trary}, 预期={expected_trary} {'✓' if trary == expected_trary else '✗'}")
    print(f"  综卦: 实际={inver}, 预期={expected_inver} {'✓' if inver == expected_inver else '✗'}")
    print(f"  互卦: {mutal} {'✓' if isinstance(mutal, str) and len(mutal) == 6 else '✗'}")
    print(f"  参卦: {thru} {'✓' if isinstance(thru, str) and len(thru) == 6 else '✗'}")
    print()

    # 用例4: 2,5 → 山泽损，初爻动
    fly, mutal, xfrm, trary, inver, thru = innate_build(2, 5)
    expected_fly = "001110"
    expected_xfrm = "101110"
    expected_trary = "110001"
    expected_inver = "011100"
    print("用例4 (2,5):")
    print(f"  本卦: 实际={fly}, 预期={expected_fly} {'✓' if fly == expected_fly else '✗'}")
    print(f"  变卦: 实际={xfrm}, 预期={expected_xfrm} {'✓' if xfrm == expected_xfrm else '✗'}")
    print(f"  错卦: 实际={trary}, 预期={expected_trary} {'✓' if trary == expected_trary else '✗'}")
    print(f"  综卦: 实际={inver}, 预期={expected_inver} {'✓' if inver == expected_inver else '✗'}")
    print(f"  互卦: {mutal} {'✓' if isinstance(mutal, str) and len(mutal) == 6 else '✗'}")
    print(f"  参卦: {thru} {'✓' if isinstance(thru, str) and len(thru) == 6 else '✗'}")
    print()

def test_acquired_build():
    print("\n【测试后天起卦法 acquired_build】")
    print("=" * 60)

    # 用例1: 物=离(ini.CLINGING), 方位=震(ini.AROUSING), 时辰=午
    fly, mutal, xfrm, trary, inver, thru = acquired_build(ini.CLINGING, ini.AROUSING, '午')
    expected_fly = "100101"
    expected_xfrm = "101101"
    print("用例1 (离/震/午):")
    print(f"  本卦: 实际={fly}, 预期={expected_fly} {'✓' if fly == expected_fly else '✗'}")
    print(f"  变卦: 实际={xfrm}, 预期={expected_xfrm} {'✓' if xfrm == expected_xfrm else '✗'}")
    print(f"  互卦: {mutal} {'✓' if isinstance(mutal, str) and len(mutal) == 6 else '✗'}")
    print(f"  错卦: {trary} {'✓' if isinstance(trary, str) and len(trary) == 6 else '✗'}")
    print(f"  综卦: {inver} {'✓' if isinstance(inver, str) and len(inver) == 6 else '✗'}")
    print(f"  参卦: {thru} {'✓' if isinstance(thru, str) and len(thru) == 6 else '✗'}")
    print()

    # 用例2: 物=坤(ini.RECEPTIVE), 方位=乾(ini.CREATIVE), 时辰=子
    fly, mutal, xfrm, trary, inver, thru = acquired_build(ini.RECEPTIVE, ini.CREATIVE, '子')
    expected_fly = "111000"
    expected_xfrm = "110000"
    print("用例2 (坤/乾/子):")
    print(f"  本卦: 实际={fly}, 预期={expected_fly} {'✓' if fly == expected_fly else '✗'}")
    print(f"  变卦: 实际={xfrm}, 预期={expected_xfrm} {'✓' if xfrm == expected_xfrm else '✗'}")
    print(f"  互卦: {mutal} {'✓' if isinstance(mutal, str) and len(mutal) == 6 else '✗'}")
    print(f"  错卦: {trary} {'✓' if isinstance(trary, str) and len(trary) == 6 else '✗'}")
    print(f"  综卦: {inver} {'✓' if isinstance(inver, str) and len(inver) == 6 else '✗'}")
    print(f"  参卦: {thru} {'✓' if isinstance(thru, str) and len(thru) == 6 else '✗'}")
    print()

    # 用例3: 物=艮(ini.STILLNESS), 方位=兑(ini.JOYOUS), 时辰=亥
    fly, mutal, xfrm, trary, inver, thru = acquired_build(ini.STILLNESS, ini.JOYOUS, '亥')
    expected_fly = "110001"
    print("用例3 (艮/兑/亥):")
    print(f"  本卦: 实际={fly}, 预期={expected_fly} {'✓' if fly == expected_fly else '✗'}")
    print(f"  变卦: {xfrm} {'✓' if isinstance(xfrm, str) and len(xfrm) == 6 else '✗'}")
    print(f"  互卦: {mutal} {'✓' if isinstance(mutal, str) and len(mutal) == 6 else '✗'}")
    print(f"  错卦: {trary} {'✓' if isinstance(trary, str) and len(trary) == 6 else '✗'}")
    print(f"  综卦: {inver} {'✓' if isinstance(inver, str) and len(inver) == 6 else '✗'}")
    print(f"  参卦: {thru} {'✓' if isinstance(thru, str) and len(thru) == 6 else '✗'}")
    print()

if __name__ == "__main__":
    test_innate_build()
    test_acquired_build()
    print("\n所有测试完成！")