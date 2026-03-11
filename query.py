#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
jsonl_query_tool.py - 全维度卦例查询工具（无第三方依赖）
频繁修改区 → 代码最顶部，直接改以下配置即可！
"""

# ========== 【频繁修改区】→ 只改这里！ ==========
# 1. 文件路径配置（输出文件会自动覆盖！）
INPUT_JSONL = r"c:\Users\lisnangwang\Desktop\记录卦例工程文件原件\data\records.jsonl"  # 输入文件
OUTPUT_JSONL = "matched.jsonl"  # 匹配结果保存路径（每次运行自动覆盖）
CONDITION_LOGIC = "and"  # 单组内多字段组合逻辑：and(且)/or(或)（新增：多组间固定为or）

# 2. 查询规则配置（核心！支持多组条件+数组值匹配+数组包含匹配）
# 匹配类型说明：
# - 单值："字段": "值" → 完全相等
# - 任一匹配："字段": ["值1", "值2"] → 字段值在数组中
# - 包含匹配："字段": {"match_type": "contains", "value": ["值1", "值2"]} → 字段值（数组）完全包含目标数组
QUERY_CONFIG = [
    # 第一组条件（示例：包含匹配 + 任一匹配）
    {
        "meta": {
            "hexanum": "668878", 
            "month": None, 
            "mut_num": ["二动", "三动"]  # 任一匹配：mut_num是二动/三动即可
        },
        "hexa": {"卦名": "水地比", "卦宫": "坤"},
        "tri": {
            "五行": {"match_type": "contains", "value": ["水", "土"]},  # 包含匹配：五行数组包含水+土
            "卦候": "旺"
        },
        "line": {
            "爻位": None, 
            "三刑": None, 
            "动静": ["动", "变"]  # 任一匹配：动静是动/变即可
        }
    },
    # 第二组条件（示例：单值匹配 + 包含匹配）
    {
        "meta": {
            "hexanum": "778899", 
            "month": {"match_type": "contains", "value": ["寅", "卯"]}  # 包含匹配：month数组包含寅+卯
        },
        "hexa": {"卦名": "乾为天"},
        "tri": {"五行": "金"},
        "line": {"动静": "静"}
    }
]

# 3. 基础可视化配置（原生Python实现，无依赖）
ENABLE_SIMPLE_VISUAL = True  # 是否开启基础可视化（纯文本+HTML表格）
SIMPLE_HTML = "matched_report.html"  # HTML报告保存路径（自动覆盖）

# 4. 统计配置（新增！自定义要统计的维度）
# 格式：[{"field": 字段路径, "name": 统计维度名称}]
# 字段路径规则：支持嵌套（如data.hexa[0].卦名）、数组下标（如meta.mut_num）
ENABLE_STAT = True  # 是否开启统计功能
STAT_CONFIG = [
    {"field": "meta.mut_num", "name": "动爻数分布"},       # 统计动爻数（二动/三动等）
    {"field": "data.hexa[0].卦名", "name": "卦名分布"},      # 统计主卦名（水地比/乾为天等）
    {"field": "data.tri[0].五行", "name": "五行分布"},       # 统计五行（水/土/金等）
    {"field": "data.line[0].动静", "name": "爻动静分布"},    # 统计爻的动静（动/变/静等）
    {"field": "meta.month", "name": "月份分布"}             # 统计月份（寅/卯/None等）
]
# ========== 【频繁修改区结束】→ 以下无需改动 ==========

import json
import re
import warnings
warnings.filterwarnings("ignore")
from typing import Any, Callable, List, Tuple, Union, Dict

# ========== 基础工具函数 ==========
def get_by_path(obj: Any, path: str):
    """安全访问嵌套字段，支持数组下标"""
    if not path:
        return obj
    cur = obj
    parts = re.split(r'\.(?![^\[\]]*\])', path)
    for part in parts:
        if cur is None:
            return None
        m = re.match(r'([^\[\]]+)(?:\[(\d+)\])?$', part)
        if not m:
            return None
        key, idx = m.group(1), m.group(2)
        if not isinstance(cur, dict):
            return None
        cur = cur.get(key)
        if idx is not None:
            try:
                cur = cur[int(idx)]
            except Exception:
                return None
    return cur

# 扩展：通用值匹配函数（支持单值/数组任一匹配/数组包含匹配）
def is_value_match(field_value: Any, target_config: Any) -> bool:
    """
    判断字段值是否匹配目标配置（支持单值/数组任一匹配/数组包含匹配）
    :param field_value: 数据中的实际字段值（可单值/数组）
    :param target_config: 配置的目标值：
                          - None → 不限制
                          - 单值 → 完全相等
                          - 数组 → 字段值在数组中（任一匹配）
                          - 字典 {"match_type": "contains", "value": 数组} → 字段值（数组）包含目标数组所有元素
    :return: 匹配返回True，否则False
    """
    # 1. None → 不限制
    if target_config is None:
        return True
    
    # 2. 解析目标配置（区分普通值/包含匹配配置）
    match_type = "any"
    target_value = target_config
    if isinstance(target_config, dict) and "match_type" in target_config and "value" in target_config:
        match_type = target_config["match_type"].lower()
        target_value = target_config["value"]
    
    # 3. 处理不同匹配类型
    if match_type == "any":
        # 任一匹配：字段值是单值 → 在目标数组中；字段值是数组 → 与目标数组有交集
        if isinstance(field_value, (list, tuple)):
            return bool(set(field_value) & set(target_value))
        else:
            return field_value in target_value if isinstance(target_value, (list, tuple)) else field_value == target_value
    
    elif match_type == "contains":
        # 包含匹配：字段值必须是数组，且完全包含目标数组的所有元素
        if not isinstance(field_value, (list, tuple)):
            return False  # 字段值不是数组 → 不匹配
        if not isinstance(target_value, (list, tuple)):
            return False  # 目标值不是数组 → 不匹配
        return set(target_value).issubset(set(field_value))
    
    # 未知匹配类型 → 不匹配
    return False

# ========== 新增：统计核心函数 ==========
def stat_results(results: List[dict], stat_config: List[dict]) -> Dict[str, Dict[Any, int]]:
    """
    统计匹配结果的指定维度
    :param results: 匹配后的卦例列表
    :param stat_config: 统计配置（字段路径+维度名称）
    :return: 统计结果字典 {统计维度名称: {维度值: 数量}}
    """
    stat_data = {}
    total = len(results)
    if total == 0:
        return stat_data
    
    for config in stat_config:
        field_path = config["field"]
        stat_name = config["name"]
        count_dict = {}
        
        for res in results:
            # 安全获取字段值
            field_val = get_by_path(res, field_path)
            # 处理空值
            if field_val is None:
                field_val = "未知"
            # 处理数组类型（如五行是数组 → 拆分统计每个元素）
            if isinstance(field_val, (list, tuple)):
                for val in field_val:
                    count_dict[val] = count_dict.get(val, 0) + 1
            else:
                count_dict[field_val] = count_dict.get(field_val, 0) + 1
        
        # 按数量降序排序
        count_dict = dict(sorted(count_dict.items(), key=lambda x: x[1], reverse=True))
        stat_data[stat_name] = count_dict
    
    return stat_data

def print_stat_results(stat_data: Dict[str, Dict[Any, int]], total: int):
    """
    打印统计结果（文本格式）
    :param stat_data: 统计结果字典
    :param total: 总匹配数
    """
    if not stat_data or total == 0:
        print("⚠️  无统计数据可展示")
        return
    
    print("\n" + "="*50)
    print("📈 匹配结果统计分析（总计：{}条）".format(total))
    print("="*50)
    
    for stat_name, count_dict in stat_data.items():
        print(f"\n【{stat_name}】")
        for val, num in count_dict.items():
            ratio = (num / total) * 100
            print(f"  {val}: {num}条（占比{ratio:.1f}%）")

def generate_stat_html(stat_data: Dict[str, Dict[Any, int]], total: int) -> str:
    """
    生成统计结果的HTML表格片段
    :param stat_data: 统计结果字典
    :param total: 总匹配数
    :return: HTML字符串
    """
    if not stat_data or total == 0:
        return "<div class='count'>⚠️  无统计数据可展示</div>"
    
    html_fragments = []
    html_fragments.append(f"<div class='count'>📈 匹配结果统计分析（总计：{total}条）</div>")
    
    for stat_name, count_dict in stat_data.items():
        # 生成单个维度的统计表格
        html_fragments.append(f"<h3 style='color: #2196F3; margin-top: 20px;'>{stat_name}</h3>")
        html_fragments.append("<table>")
        html_fragments.append("<tr><th style='width: 40%;'>维度值</th><th style='width: 30%;'>数量（条）</th><th style='width: 30%;'>占比</th></tr>")
        
        for val, num in count_dict.items():
            ratio = (num / total) * 100
            html_fragments.append(f"<tr><td>{val}</td><td>{num}</td><td>{ratio:.1f}%</td></tr>")
        
        html_fragments.append("</table>")
    
    return "\n".join(html_fragments)

Condition = Union[Tuple[str, str, Any], Callable[[dict], bool]]

def match_condition(obj: dict, cond: Condition) -> bool:
    """判断单个条件是否匹配"""
    if callable(cond):
        try:
            return bool(cond(obj))
        except Exception:
            return False

    path, op, value = cond
    field = get_by_path(obj, path)
    if op == "==":
        return field == value
    if op == "!=":
        return field != value
    if op in (">", "<", ">=", "<="):
        try:
            if field is None:
                return False
            return eval(f"field {op} value")
        except Exception:
            return False
    if op == "in":
        try:
            return value in field
        except Exception:
            return False
    if op == "contains":
        try:
            return value in field
        except Exception:
            return False
    if op == "regex":
        try:
            return re.search(value, str(field)) is not None
        except Exception:
            return False
    return False

def filter_jsonl(path: str, conditions: List[Condition], logic: str = "and"):
    """逐行过滤jsonl（内存友好）"""
    logic = logic.lower()
    assert logic in ("and", "or")
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip() == "":
                continue
            try:
                obj = json.loads(line)
            except Exception:
                continue
            results = [match_condition(obj, c) for c in conditions]
            ok = all(results) if logic == "and" else any(results)
            if ok:
                yield obj

# ========== 原生基础可视化函数（无依赖） ==========
def print_text_table(results: list):
    """原生Python实现纯文本表格输出"""
    if len(results) == 0:
        return
    
    print("\n===== 匹配结果核心信息 =====")
    # 表头
    headers = ["序号", "卦例ID", "卦数", "主卦名", "动爻位", "动静", "结果"]
    # 计算每列最大宽度（对齐用）
    col_widths = [len(h) for h in headers]
    core_data = []
    
    # 提取数据并计算列宽
    for i, res in enumerate(results):
        meta = res.get("meta", {})
        hexa = res.get("data", {}).get("hexa", [{}])[0]
        line = [l for l in res.get("data", {}).get("line", []) if is_value_match(l.get("动静"), ["动", "变"])]  # 适配新匹配逻辑
        line = line[0] if line else {}
        
        row = [
            str(i+1),
            meta.get("id", "-"),
            meta.get("hexanum", "-"),
            hexa.get("卦名", "-"),
            line.get("爻位", "-"),
            line.get("动静", "-"),
            str(res.get("result", "-"))
        ]
        core_data.append(row)
        # 更新列宽
        for j, val in enumerate(row):
            col_widths[j] = max(col_widths[j], len(val))
    
    # 打印分隔线
    separator = "+" + "+".join(["-"*(w+2) for w in col_widths]) + "+"
    print(separator)
    # 打印表头
    header_row = "| " + " | ".join([h.ljust(col_widths[j]) for j, h in enumerate(headers)]) + " |"
    print(header_row)
    print(separator)
    # 打印数据行
    for row in core_data:
        data_row = "| " + " | ".join([val.ljust(col_widths[j]) for j, val in enumerate(row)]) + " |"
        print(data_row)
    print(separator)

def generate_simple_html(results: list, html_path: str, stat_data: Dict[str, Dict[Any, int]] = None):
    """原生Python生成无图表的HTML报告（集成统计结果）"""
    if len(results) == 0:
        return
    
    total = len(results)
    # 提取核心数据
    core_data = []
    for i, res in enumerate(results):
        meta = res.get("meta", {})
        hexa = res.get("data", {}).get("hexa", [{}])[0]
        line = [l for l in res.get("data", {}).get("line", []) if is_value_match(l.get("动静"), ["动", "变"])]  # 适配新匹配逻辑
        line = line[0] if line else {}
        
        core_data.append([
            i+1,
            meta.get("id", "-"),
            meta.get("hexanum", "-"),
            hexa.get("卦名", "-"),
            line.get("爻位", "-"),
            line.get("动静", "-"),
            str(res.get("result", "-"))
        ])
    
    # 生成统计HTML片段
    stat_html = generate_stat_html(stat_data, total) if stat_data else ""
    
    # HTML模板（集成统计结果）
    html_template = f"""
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <title>卦例查询结果报告</title>
        <style>
            body {{ font-family: Microsoft YaHei, SimHei, sans-serif; margin: 20px; }}
            h1 {{ color: #2196F3; text-align: center; }}
            h2 {{ color: #1976D2; margin-top: 30px; border-bottom: 1px solid #ddd; padding-bottom: 5px; }}
            table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
            th, td {{ border: 1px solid #ddd; padding: 10px; text-align: center; }}
            th {{ background-color: #f8f9fa; color: #333; font-weight: bold; }}
            tr:hover {{ background-color: #f5f5f5; }}
            .count {{ color: #e91e63; font-size: 16px; text-align: center; margin: 10px 0; }}
        </style>
    </head>
    <body>
        <h1>卦例查询结果可视化报告</h1>
        <div class="count">共匹配到 {total} 条记录</div>
        
        <!-- 核心数据表格 -->
        <h2>一、匹配结果核心信息</h2>
        <table>
            <tr>
                <th>序号</th><th>卦例ID</th><th>卦数</th><th>主卦名</th><th>动爻位</th><th>动静</th><th>结果</th>
            </tr>
            {"".join([f"<tr><td>{d[0]}</td><td>{d[1]}</td><td>{d[2]}</td><td>{d[3]}</td><td>{d[4]}</td><td>{d[5]}</td><td>{d[6]}</td></tr>" for d in core_data])}
        </table>
        
        <!-- 统计结果 -->
        <h2>二、统计分析结果</h2>
        {stat_html}
    </body>
    </html>
    """
    
    # 保存HTML（自动覆盖）
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_template)
    print(f"✅ 含统计的HTML报告已保存：{html_path}（可直接用浏览器打开）")

# ========== 通用查询核心函数 ==========
def check_single_group(obj: dict, group_config: dict, inner_logic: str = "and") -> bool:
    """检查单个条件组是否匹配（组内字段逻辑由inner_logic控制）"""
    inner_logic = inner_logic.lower()
    assert inner_logic in ("and", "or")
    
    # 存储组内各字段的匹配结果
    group_matches = []
    
    # 1. 检查meta（元信息）
    meta_cfg = group_config.get("meta", {})
    for field, value in meta_cfg.items():
        if value is None:
            continue
        # 调用扩展后的匹配函数
        field_val = obj.get("meta", {}).get(field)
        group_matches.append(is_value_match(field_val, value))
    
    # 2. 检查hexa（64卦列表）
    hexa_cfg = group_config.get("hexa", {})
    if hexa_cfg:
        hexa_list = obj.get("data", {}).get("hexa", [])
        hexa_match = any(
            all(is_value_match(hexa.get(f), v) for f, v in hexa_cfg.items() if v is not None) 
            for hexa in hexa_list
        )
        group_matches.append(hexa_match)
    
    # 3. 检查tri（八卦列表）
    tri_cfg = group_config.get("tri", {})
    if tri_cfg:
        tri_list = obj.get("data", {}).get("tri", [])
        tri_match = any(
            all(is_value_match(tri.get(f), v) for f, v in tri_cfg.items() if v is not None) 
            for tri in tri_list
        )
        group_matches.append(tri_match)
    
    # 4. 检查line（爻列表）
    line_cfg = group_config.get("line", {})
    if line_cfg:
        line_list = obj.get("data", {}).get("line", [])
        line_match = any(
            all(is_value_match(line.get(f), v) for f, v in line_cfg.items() if v is not None) 
            for line in line_list
        )
        group_matches.append(line_match)
    
    # 组内逻辑判断：and（全部满足）/ or（任一满足）
    if not group_matches:  # 空配置 → 匹配
        return True
    return all(group_matches) if inner_logic == "and" else any(group_matches)

def build_universal_condition(query_config: Union[dict, List[dict]], inner_logic: str = "and") -> Callable[[dict], bool]:
    """
    根据多组查询配置生成判断函数
    :param query_config: 单组字典 或 多组字典列表
    :param inner_logic: 单组内字段的组合逻辑（and/or）
    :return: 匹配判断函数
    """
    # 兼容处理：单组字典 → 转为单元素列表
    if isinstance(query_config, dict):
        query_groups = [query_config]
    else:
        query_groups = query_config
    
    def check_obj(obj: dict) -> bool:
        # 多组间逻辑：任一满足（or）
        return any(
            check_single_group(obj, group, inner_logic) 
            for group in query_groups
        )
    
    return check_obj

# ========== 主函数 ==========
def main():
    # 生成查询条件（多组间or，组内由CONDITION_LOGIC控制）
    universal_cond = build_universal_condition(QUERY_CONFIG, CONDITION_LOGIC)
    conditions = [universal_cond]
    
    # 执行查询
    print(f"🔍 正在查询文件：{INPUT_JSONL}")
    print(f"📋 加载了 {len(QUERY_CONFIG) if isinstance(QUERY_CONFIG, list) else 1} 组查询条件（多组间为「任一满足」逻辑）")
    results = list(filter_jsonl(INPUT_JSONL, conditions, CONDITION_LOGIC))

    # 保存结果（自动覆盖）
    total = len(results)
    print(f"\n📊 查询完成，匹配到 {total} 条记录")
    if results:
        # "w"模式强制覆盖，无需额外处理
        with open(OUTPUT_JSONL, "w", encoding="utf-8") as fw:
            for r in results:
                fw.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"✅ 结果已覆盖保存到：{OUTPUT_JSONL}")
        
        # 执行统计（新增）
        stat_data = None
        if ENABLE_STAT and total > 0:
            stat_data = stat_results(results, STAT_CONFIG)
            print_stat_results(stat_data, total)
        
        # 基础可视化（集成统计结果）
        if ENABLE_SIMPLE_VISUAL:
            print_text_table(results)  # 纯文本表格
            generate_simple_html(results, SIMPLE_HTML, stat_data)  # HTML表格+统计
    else:
        print("⚠️  未匹配到任何记录，跳过保存/可视化/统计")

if __name__ == "__main__":
    main()