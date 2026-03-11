# -*- coding: utf-8 -*-
import os
import json
import re  # 新增：用于提取序号
from initial import ic

DATA_DIR = "data"
DATA_FILE = "records.jsonl"

target_file_path = r"C:\Users\lisnangwang\Desktop\crawl_xml\yizhangjing_crawl_xml\case_list.txt"

def ensure_data_dir():
    """确保 data 目录存在"""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)


def get_max_serial_num(filepath):
    """
    读取JSONL文件，返回已有记录的最大序号（数字）
    若文件不存在/为空/无有效序号，返回0（后续+1即为起始序号1）
    """
    max_num = 0
    if not os.path.exists(filepath):
        return max_num
    
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                record = json.loads(line)
                record_id = record.get("meta", {}).get("id", "")
                # 匹配case_xxxx格式（xxxx为4位数字）
                match = re.match(r"case_(\d{4})", record_id)
                if match:
                    serial_num = int(match.group(1))
                    if serial_num > max_num:
                        max_num = serial_num
    except Exception as e:
        print(f"⚠️ 读取已有序号时出错（将从0001开始）：{e}")
        max_num = 0
    return max_num


def build_cases():
    """从指定绝对路径读取卦例（5个字段），并将result转为布尔值"""
    cases = []
    case_file_path = target_file_path
    
    if not os.path.exists(case_file_path):
        print(f"❌ 错误：未找到文件 {case_file_path}")
        return cases
    
    with open(case_file_path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            
            parts = line.split(",")
            if len(parts) != 5:
                print(f"⚠️ 第{line_num}行字段数错误（期望5个，实际{len(parts)}个），跳过：{line}")
                continue
            
            six_num, month, day_stem, day_branch, result_str = parts
            try:
                result = result_str.strip().lower() == "true"
            except:
                print(f"⚠️ 第{line_num}行result值错误（{result_str}），跳过")
                continue
            
            case = (six_num, month, day_stem, day_branch, result)
            cases.append(case)
    
    print(f"✅ 成功读取 {len(cases)} 条有效卦例（5字段，result已转布尔值）")
    return cases


def save_records_to_jsonl(records, filename):
    """追加写入 JSONL（永久保存）"""
    with open(filename, "a", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def main():
    ensure_data_dir()
    filepath = os.path.join(DATA_DIR, DATA_FILE)

    # 初始化ic对象
    try:
        ic_obj = ic()
    except Exception as e:
        print(f"❌ 初始化ic类失败：{e}")
        import traceback
        traceback.print_exc()
        return

    # 读取已有最大序号，确定起始序号
    max_serial = get_max_serial_num(filepath)
    start_serial = max_serial + 1
    print(f"✅ 已有最大序号：{max_serial:04d} → 新记录起始序号：{start_serial:04d}")

    # 读取卦例
    cases = build_cases()
    if not cases:
        print("⚠️ 没有有效卦例需要保存")
        return

    # 生成卦例记录（传入起始序号）
    try:
        records = ic_obj.build_raw_records(cases, start_serial=start_serial)
    except Exception as e:
        print(f"❌ 生成卦例记录失败：{e}")
        import traceback
        traceback.print_exc()
        return

    # 写入文件
    save_records_to_jsonl(records, filepath)
    print(f"✅ 成功写入 {len(records)} 条卦例 → {filepath}")
    print(f"✅ 新记录序号范围：{start_serial:04d} ~ {start_serial + len(records) - 1:04d}")


if __name__ == "__main__":
    main()