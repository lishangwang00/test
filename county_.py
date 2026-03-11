# -*- coding: utf-8 -*-
import csv
import sqlite3
from typing import Optional, Tuple, Dict
import math
from datetime import date, timedelta
import subprocess
import sys
import importlib
from lunar_python import Solar, Lunar
sys.stdout.reconfigure(encoding='utf-8')

class CountyGeoDB:
    """县级经纬度数据库"""
    
    def __init__(self, db_path: str = "county_geo.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """初始化数据库"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS counties (
                    city_code TEXT PRIMARY KEY,
                    city_name TEXT NOT NULL,
                    province TEXT NOT NULL,
                    longitude REAL NOT NULL,
                    latitude REAL NOT NULL
                )
            ''')
            conn.execute('CREATE INDEX IF NOT EXISTS idx_city_name ON counties(city_name)')
    
    def import_from_csv(self, csv_path: str): #不能正确导入，deepseek留的烂摊子
        """
        从CSV导入数据（适配 ok_geo.csv 格式）
        CSV列: id,pid,deep,name,ext_path,geo,polygon
        """
        csv.field_size_limit(2147483647)
        with open(csv_path, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            with sqlite3.connect(self.db_path) as conn:
                for idx, row in enumerate(reader, 1):
                    try:
                        # 只导入县级数据（deep=2），可根据需要调整
                        if int(row['deep']) != 2:
                            continue
                        
                        # 从 ext_path 解析省份（取第一个逗号前的部分）
                        ext_path = row['ext_path']
                        province = ext_path.split(',')[0].strip()
                        city_name = row['name']
                        
                        # 解析 geo 字段（格式："经度 纬度"）
                        geo_str = row.get('geo', '').strip()
                        
                        # 适配修改：检查geo_str是否为空值或仅包含空白字符
                        if not geo_str:
                            print(f"警告：第{idx}条记录geo字段为空，跳过处理。")
                            continue
                        
                        # 适配修改：验证geo_str是否包含至少一个空格分隔符
                        geo_parts = geo_str.split()
                        
                        # 适配修改：确保split()操作后得到的列表长度恰好为2
                        if len(geo_parts) != 2:
                            print(f"警告：第{idx}条记录geo字段格式不正确（应为\"经度 纬度\"），跳过处理。geo值：{geo_str}")
                            continue
                        
                        lon_str, lat_str = geo_parts
                        longitude = float(lon_str)
                        latitude = float(lat_str)
                        
                        # 使用 id 作为 city_code（行政区划代码）
                        city_code = row['id']
                        
                        conn.execute('''
                            INSERT OR REPLACE INTO counties 
                            (city_code, city_name, province, longitude, latitude)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (
                            city_code,
                            city_name,
                            province,
                            longitude,
                            latitude
                        ))
                    except Exception as e:
                        print(f"警告：处理第{idx}条记录时出错，跳过处理。错误信息：{str(e)}")
                        continue
        # 适配修改：导入过程完成后打印确认信息
        print("数据导入成功！")
    
    def query_by_city(self, city_name: str, province: Optional[str] = None) -> Optional[Dict]:
        """
        根据城市名查询经纬度
        
        Args:
            city_name: 城市名（如"朝阳区"）
            province: 省份名（可选，用于消除同名歧义）
        
        Returns:
            {"city_code": "110105", "city_name": "朝阳区", "province": "北京市 北京市 朝阳区", 
             "longitude": 116.44335, "latitude": 39.92148}
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            if province:
                # 适配修改：使用LIKE查询，因为province字段包含完整路径
                cursor.execute('''
                    SELECT * FROM counties 
                    WHERE city_name = ? AND province LIKE ?
                ''', (city_name, f'%{province}%'))
            else:
                cursor.execute('''
                    SELECT * FROM counties 
                    WHERE city_name = ?
                ''', (city_name,))
            
            row = cursor.fetchone()
            return dict(row) if row else None
        

def beijing_to_true_solar(
    longitude:float, 
    year:int, 
    month:int, 
    day:int, 
    hour:int, 
    minute:int=0
) -> tuple[int, int, int, int, int]:
    """
    将北京时间转换为当地真太阳时
    返回:
        (year, month, day, hour, minute) 真太阳时的年月日时（均为整数，分钟四舍五入）
    """
    # 1. 经度修正：北京时间以东经120度为基准，每度4分钟
    lon_corr_min = (longitude - 120.0) * 4.0

    # 2. 北京时间总分钟数
    total_min_beijing = hour * 60 + minute

    # 3. 当地平太阳时总分钟数
    local_mean_total_min = total_min_beijing + lon_corr_min

    # 4. 处理跨日，得到当地平太阳时的日期和当日分钟数
    days_offset = int(local_mean_total_min // 1440)
    local_mean_day_min = local_mean_total_min % 1440
    if local_mean_day_min < 0:
        days_offset -= 1
        local_mean_day_min += 1440

    base_date = date(year, month, day)
    new_date = base_date + timedelta(days=days_offset)
    new_year, new_month, new_day = new_date.year, new_date.month, new_date.day
    local_mean_hour = local_mean_day_min / 60.0

    # 5. 计算均时差 EoT
    def day_of_year(y, m, d):
        return date(y, m, d).timetuple().tm_yday

    day_num = day_of_year(new_year, new_month, new_day)
    day_fraction = (day_num - 1) + (local_mean_hour - 12.0) / 24.0
    gamma = 2.0 * math.pi * day_fraction / 365.2422
    eot_min = 229.2 * (0.000075
                       + 0.001868 * math.cos(gamma)
                       - 0.032077 * math.sin(gamma)
                       - 0.014615 * math.cos(2.0 * gamma)
                       - 0.04089 * math.sin(2.0 * gamma))

    # 6. 真太阳时总分钟数
    true_solar_total_min = local_mean_total_min + eot_min

    # 7. 处理跨日，得到最终日期和时间（分钟数）
    days_offset_final = int(true_solar_total_min // 1440)
    true_solar_day_min = true_solar_total_min % 1440
    if true_solar_day_min < 0:
        days_offset_final -= 1
        true_solar_day_min += 1440

    final_date = base_date + timedelta(days=days_offset_final)
    final_year, final_month, final_day = final_date.year, final_date.month, final_date.day

    # 8. 将分钟数拆分为整数小时和整数分钟（四舍五入）
    total_min = round(true_solar_day_min)  # 先四舍五入到整分钟
    if total_min >= 1440:                  # 若恰好跨日
        total_min -= 1440
        final_date += timedelta(days=1)
        final_year, final_month, final_day = final_date.year, final_date.month, final_date.day
    final_hour = total_min // 60
    final_minute = total_min % 60

    return (final_year, final_month, final_day, final_hour, final_minute)





def datetime_to_bazi(year: int, month: int, day: int, hour: int, minute: int = 0) -> dict:
    """
    将公历年月日时分转换为四柱八字（自动安装缺失的lunar-python库）
    
    重要说明：
    - 年柱：按立春节气换年（使用getYearInGanZhiByLiChun）
    - 月柱：按节气换月（使用getMonthInGanZhi）
    - 日柱：不变
    - 时柱：不变
    - 子时跨日：23:00-23:59算第二天的子时，但日柱按第二天计算
    
    Args:
        year: 年
        month: 月
        day: 日
        hour: 时（24小时制）
        minute: 分（默认0）
    
    Returns:
        dict: 包含四柱八字和详细信息的字典
    """
    # ---------- 自动安装依赖 ----------
    package_name = "lunar-python"
    module_name = "lunar_python"
    
    try:
        # 尝试导入
        lunar_module = importlib.import_module(module_name)
    except ImportError:
        print(f"未检测到 {package_name} 库，正在自动安装...")
        try:
            # 使用 subprocess 调用 pip 安装
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", package_name, "--user"],
                stdout=subprocess.DEVNULL,  # 隐藏安装输出
                stderr=subprocess.DEVNULL
            )
            print(f"{package_name} 安装成功！")
            # 重新导入
            lunar_module = importlib.import_module(module_name)
        except Exception as e:
            raise ImportError(
                f"自动安装 {package_name} 失败，请手动运行: pip install {package_name}"
            ) from e
    
    # ---------- 适配修改：子时跨日处理 ----------
    # 在传统八字排盘中，子时（23:00-01:00）被认为是第二天的子时
    # 因此23:00-23:59需要调整为第二天的00:00-00:59
    adjusted_year, adjusted_month, adjusted_day, adjusted_hour = year, month, day, hour
    
    if hour == 23:
        # 适配修改：处理23:00-23:59的子时跨日情况
        from datetime import date, timedelta
        base_date = date(year, month, day)
        new_date = base_date + timedelta(days=1)
        adjusted_year, adjusted_month, adjusted_day = new_date.year, new_date.month, new_date.day
        # 将23点调整为0点，因为子时从23点开始，但日柱算第二天
        adjusted_hour = 0
    
    # ---------- 原函数逻辑 ----------
    Solar = lunar_module.Solar  # 从动态导入的模块中获取类
    
    # 创建公历日期对象
    solar = Solar.fromYmdHms(adjusted_year, adjusted_month, adjusted_day, adjusted_hour, minute, 0)
    
    # 转换为农历
    lunar = solar.getLunar()
    
    # 1. 年柱：按立春节气换年
    year_column = lunar.getYearInGanZhiByLiChun()
    # 2. 月柱：按节气换月
    month_column = lunar.getMonthInGanZhi()
    # 3. 日柱
    day_column = lunar.getDayInGanZhi()
    # 4. 时柱
    time_column = lunar.getTimeInGanZhi()
    
    # 获取日主
    day_stem = lunar.getDayGan()
    
    # 获取生肖（按立春）
    zodiac = lunar.getYearShengXiaoByLiChun()
    
    # 获取当前节气（适配修改：如果当天交节则显示交节，否则显示上一个节气）
    jieqi_str = lunar.getJieQi()
    if jieqi_str:
        jieqi = jieqi_str
    else:
        # 如果当天不是交节，则显示上一个节气（当前所在的节气）
        prev_jieqi = lunar.getPrevJieQi()
        jieqi = str(prev_jieqi) if prev_jieqi else "无"
    
    return {
        "八字": f"{year_column} {month_column} {day_column} {time_column}",
        "年柱": year_column,
        "月柱": month_column,
        "日柱": day_column,
        "时柱": time_column,
        "日主": day_stem,
        "生肖": zodiac,
        "节气": jieqi if jieqi else "无",
        "农历日期": lunar.toFullString(),
        "原始输入": f"{year}-{month:02d}-{day:02d} {hour:02d}:{minute:02d}"
    }

def get_bazi_by_county(
    county_name: str,
    year: int,
    month: int,
    day: int,
    hour: int,
    minute: int = 0,
    province: Optional[str] = None,
    db_path: str = "county_geo.db"
) -> dict:
    """
    根据县名和北京时间获取四柱八字
    
    Args:
        county_name: 县/区名（如"朝阳区"）
        year: 年
        month: 月
        day: 日
        hour: 时（24小时制）
        minute: 分（默认0）
        province: 省份名（可选，用于消除同名歧义）
        db_path: 经纬度数据库路径（默认"county_geo.db"）
    
    Returns:
        dict: 同 datetime_to_bazi 的返回格式，包含八字、日主、生肖等信息
    
    Raises:
        ValueError: 如果未找到指定县城的经纬度
    """
    # 1. 从数据库查询经纬度
    db = CountyGeoDB(db_path)
    city_info = db.query_by_city(county_name, province)
    if not city_info:
        raise ValueError(f"未找到县城信息：{county_name}" + (f"（{province}）" if province else ""))
    
    longitude = city_info["longitude"]
    
    # 2. 将北京时间转换为当地真太阳时
    true_year, true_month, true_day, true_hour, true_minute = beijing_to_true_solar(
        longitude, year, month, day, hour, minute
    )
    
    # 3. 根据真太阳时排八字
    bazi_dict = datetime_to_bazi(true_year, true_month, true_day, true_hour, true_minute)
    
    # 可附加经度信息（可选）
    bazi_dict["经度"] = longitude
    bazi_dict["纬度"] = city_info["latitude"]
    bazi_dict["真太阳时"] = f"{true_year:04d}-{true_month:02d}-{true_day:02d} {true_hour:02d}:{true_minute:02d}"
    
    return bazi_dict

if __name__ == "__main__":
    import os
    import sys
    print("=" * 60)
    print("八字排盘系统测试套件（扩展版）")
    print("=" * 60)
    
    db_path = "county_geo.db"
    csv_path = "ok_geo.csv"
    all_tests_passed = True
    
    # ========== 测试1：子时跨日专项测试 ==========
    print("\n【测试1】子时跨日专项测试")
    print("-" * 60)
    
    print("\n--- 1.1 不同年份的子时跨日 ---")
    zi_shi_cases = [
        ("2020年除夕夜子时", 2020, 1, 24, 23, 30),
        ("2023年子时", 2023, 6, 15, 23, 0),
        ("2024年子时", 2024, 1, 1, 23, 30),
        ("2025年子时", 2025, 12, 31, 23, 59),
        ("闰年子时", 2024, 2, 29, 23, 15),
    ]
    
    for desc, y, m, d, h, minute in zi_shi_cases:
        print(f"\n测试: {desc}")
        print(f"  原始输入: {y}-{m:02d}-{d:02d} {h:02d}:{minute:02d}")
        try:
            result = datetime_to_bazi(y, m, d, h, minute)
            print(f"  ✓ 八字: {result['八字']}")
            print(f"  ✓ 日柱: {result['日柱']}")
        except Exception as e:
            print(f"  ✗ 错误: {e}")
            all_tests_passed = False
    
    print("\n--- 1.2 子时前后对比 ---")
    print("\n测试: 2024-01-01 22:59 (亥时)")
    try:
        result1 = datetime_to_bazi(2024, 1, 1, 22, 59)
        print(f"  ✓ 八字: {result1['八字']}")
        print(f"  ✓ 日柱: {result1['日柱']}")
    except Exception as e:
        print(f"  ✗ 错误: {e}")
        all_tests_passed = False
    
    print("\n测试: 2024-01-01 23:00 (子时开始)")
    try:
        result2 = datetime_to_bazi(2024, 1, 1, 23, 0)
        print(f"  ✓ 八字: {result2['八字']}")
        print(f"  ✓ 日柱: {result2['日柱']}")
    except Exception as e:
        print(f"  ✗ 错误: {e}")
        all_tests_passed = False
    
    print("\n测试: 2024-01-02 00:59 (子时结束)")
    try:
        result3 = datetime_to_bazi(2024, 1, 2, 0, 59)
        print(f"  ✓ 八字: {result3['八字']}")
        print(f"  ✓ 日柱: {result3['日柱']}")
    except Exception as e:
        print(f"  ✗ 错误: {e}")
        all_tests_passed = False
    
    print("\n测试: 2024-01-02 01:00 (丑时开始)")
    try:
        result4 = datetime_to_bazi(2024, 1, 2, 1, 0)
        print(f"  ✓ 八字: {result4['八字']}")
        print(f"  ✓ 日柱: {result4['日柱']}")
    except Exception as e:
        print(f"  ✗ 错误: {e}")
        all_tests_passed = False
    
    # ========== 测试2：节气交替前后测试 ==========
    print("\n【测试2】节气交替前后测试")
    print("-" * 60)
    
    jieqi_cases = [
        ("立春前一天", 2024, 2, 3, 12, 0),
        ("立春当天", 2024, 2, 4, 12, 0),
        ("立春后一天", 2024, 2, 5, 12, 0),
        ("立夏附近", 2024, 5, 5, 12, 0),
        ("立秋附近", 2024, 8, 7, 12, 0),
        ("立冬附近", 2024, 11, 7, 12, 0),
        ("冬至附近", 2024, 12, 21, 12, 0),
    ]
    
    for desc, y, m, d, h, minute in jieqi_cases:
        print(f"\n测试: {desc}")
        print(f"  时间: {y}-{m:02d}-{d:02d} {h:02d}:{minute:02d}")
        try:
            result = datetime_to_bazi(y, m, d, h, minute)
            print(f"  ✓ 八字: {result['八字']}")
            print(f"  ✓ 节气: {result['节气']}")
        except Exception as e:
            print(f"  ✗ 错误: {e}")
            all_tests_passed = False
    
    # ========== 测试3：农历闰月期间测试 ==========
    print("\n【测试3】农历闰月期间测试")
    print("-" * 60)
    
    # 2023年有闰二月，2025年有闰六月
    runyue_cases = [
        ("2023年闰二月期间（公历4月）", 2023, 4, 1, 12, 0),
        ("2023年闰二月末（公历4月底）", 2023, 4, 20, 12, 0),
        ("2025年闰六月期间（公历8月）", 2025, 8, 1, 12, 0),
    ]
    
    for desc, y, m, d, h, minute in runyue_cases:
        print(f"\n测试: {desc}")
        print(f"  时间: {y}-{m:02d}-{d:02d} {h:02d}:{minute:02d}")
        try:
            result = datetime_to_bazi(y, m, d, h, minute)
            print(f"  ✓ 八字: {result['八字']}")
            print(f"  ✓ 农历: {result['农历日期']}")
        except Exception as e:
            print(f"  ✗ 错误: {e}")
            all_tests_passed = False
    
    # ========== 测试4：历史特殊日期测试 ==========
    print("\n【测试4】历史特殊日期测试")
    print("-" * 60)
    
    history_cases = [
        ("1949年建国日", 1949, 10, 1, 15, 0),
        ("2000年千禧年", 2000, 1, 1, 0, 0),
        ("2008年奥运会开幕", 2008, 8, 8, 20, 0),
        ("1912年民国元年", 1912, 1, 1, 0, 0),
    ]
    
    for desc, y, m, d, h, minute in history_cases:
        print(f"\n测试: {desc}")
        print(f"  时间: {y}-{m:02d}-{d:02d} {h:02d}:{minute:02d}")
        try:
            result = datetime_to_bazi(y, m, d, h, minute)
            print(f"  ✓ 八字: {result['八字']}")
            print(f"  ✓ 农历: {result['农历日期']}")
        except Exception as e:
            print(f"  ✗ 错误: {e}")
            all_tests_passed = False
    
    # ========== 测试5：数据库导入测试 ==========
    print("\n【测试5】数据库导入功能")
    print("-" * 60)
    
    # 如果CSV文件存在且数据库不存在，则导入数据
    if os.path.exists(csv_path) and not os.path.exists(db_path):
        print("CSV文件存在，正在导入数据...")
        try:
            db = CountyGeoDB(db_path)
            db.import_from_csv(csv_path)
            print("✓ 数据导入成功")
            
            # 验证导入的记录数
            with sqlite3.connect(db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM counties")
                count = cursor.fetchone()[0]
                print(f"✓ 成功导入 {count} 条记录")
        except Exception as e:
            print(f"✗ 数据导入失败: {e}")
            all_tests_passed = False
    elif os.path.exists(db_path):
        print(f"✓ 数据库文件 {db_path} 已存在")
        
        # 显示记录数
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM counties")
            count = cursor.fetchone()[0]
            print(f"✓ 数据库中有 {count} 条记录")
    else:
        print(f"✗ CSV文件 {csv_path} 不存在，无法导入数据")
        all_tests_passed = False
    
    # ========== 测试6：数据库查询功能 ==========
    print("\n【测试6】数据库查询功能")
    print("-" * 60)
    
    if os.path.exists(db_path):
        db = CountyGeoDB(db_path)
        
        # 测试查询一些常见地区
        test_cities = [
            ("朝阳区", "北京市"),
            ("浦东新区", "上海市"),
            ("天河区", "广东省"),
            ("西湖区", "浙江省"),
            ("武侯区", "四川省"),
        ]
        
        for city_name, province in test_cities:
            try:
                result = db.query_by_city(city_name, province)
                if result:
                    print(f"✓ {city_name}({province}): 经度={result['longitude']:.4f}, 纬度={result['latitude']:.4f}")
                else:
                    print(f"✗ {city_name}({province}): 未找到")
                    all_tests_passed = False
            except Exception as e:
                print(f"✗ {city_name}({province}): 查询失败 - {e}")
                all_tests_passed = False
        
        # 测试不指定省份的查询
        print("\n不指定省份的查询测试:")
        try:
            result = db.query_by_city("朝阳区")
            if result:
                print(f"✓ 朝阳区: 经度={result['longitude']:.4f}, 纬度={result['latitude']:.4f}")
            else:
                print("✗ 朝阳区: 未找到")
                all_tests_passed = False
        except Exception as e:
            print(f"✗ 朝阳区: 查询失败 - {e}")
            all_tests_passed = False
    
    # ========== 测试7：真太阳时转换功能 ==========
    print("\n【测试7】真太阳时转换功能")
    print("-" * 60)
    
    try:
        # 测试北京（东经120度附近）
        beijing_lon = 116.4431
        result = beijing_to_true_solar(beijing_lon, 2024, 2, 29, 12, 30)
        print(f"✓ 北京(116.4431°E) 2024-02-29 12:30 -> {result[0]}-{result[1]:02d}-{result[2]:02d} {result[3]:02d}:{result[4]:02d}")
        
        # 测试新疆（东经90度附近）
        xinjiang_lon = 87.6177
        result = beijing_to_true_solar(xinjiang_lon, 2024, 2, 29, 12, 30)
        print(f"✓ 新疆(87.6177°E) 2024-02-29 12:30 -> {result[0]}-{result[1]:02d}-{result[2]:02d} {result[3]:02d}:{result[4]:02d}")
        
        # 测试跨日边界
        result = beijing_to_true_solar(100.0, 2024, 1, 1, 0, 0)
        print(f"✓ 跨日边界测试: 2024-01-01 00:00 -> {result[0]}-{result[1]:02d}-{result[2]:02d} {result[3]:02d}:{result[4]:02d}")
        
    except Exception as e:
        print(f"✗ 真太阳时转换测试失败: {e}")
        all_tests_passed = False
    
    # ========== 测试8：完整八字排盘功能 ==========
    print("\n【测试8】完整八字排盘功能")
    print("-" * 60)
    
    if os.path.exists(db_path):
        # 完整的八字排盘测试用例
        bazi_test_cases = [
            # (地区, 省份, 年, 月, 日, 时, 分)
            ("朝阳区", "北京市", 2024, 2, 29, 12, 30),
            ("浦东新区", "上海市", 2024, 2, 29, 12, 30),
            ("天山区", "新疆维吾尔自治区", 2024, 2, 29, 12, 30),
            ("朝阳区", "北京市", 2023, 1, 1, 0, 0),
            ("朝阳区", "北京市", 2025, 5, 31, 12, 0),
        ]
        
        for idx, (county, province, y, m, d, h, minute) in enumerate(bazi_test_cases, 1):
            print(f"\n测试用例 {idx}: {county}({province}) {y}-{m:02d}-{d:02d} {h:02d}:{minute:02d}")
            try:
                result = get_bazi_by_county(
                    county_name=county,
                    year=y,
                    month=m,
                    day=d,
                    hour=h,
                    minute=minute,
                    province=province,
                    db_path=db_path
                )
                print(f"  ✓ 经度: {result['经度']:.4f}, 纬度: {result['纬度']:.4f}")
                print(f"  ✓ 真太阳时: {result['真太阳时']}")
                print(f"  ✓ 八字: {result['八字']}")
                print(f"  ✓ 日主: {result['日主']}, 生肖: {result['生肖']}")
                print(f"  ✓ 农历: {result['农历日期']}")
                print(f"  ✓ 节气: {result['节气']}")
            except Exception as e:
                print(f"  ✗ 错误: {e}")
                all_tests_passed = False
    
    # ========== 测试总结 ==========
    print("\n" + "=" * 60)
    if all_tests_passed:
        print("✓ 所有测试通过！")
    else:
        print("✗ 部分测试失败，请检查错误信息")
    print("=" * 60)
