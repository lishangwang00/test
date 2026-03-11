本文档定义 View Model Layer 的数据结构。
所有前端 HTML / JS 只能访问 View Model，不得直接访问 Raw JSONL 字段。
View Model 由 build_site.py 从旧 jsonl（唯一输入）归一化生成。

一、整体分层约定（强制）
[ Raw Record Layer ]      # 旧 jsonl，字段不稳定
        ↓
[ Query / Index Layer ]   # 用于检索 / 排序（Python 内部）
        ↓
[ View Model Layer ]      # 本文档定义（冻结）
        ↓
[ HTML / JS ]


旧 jsonl 是唯一输入

View schema 是冻结协议

新字段（如旬首）仅在存在时填充，否则为 None

二、单条卦例 View Model 总结构
view = {
    "id": str,              # 案例序号，如 "case_0001"

    # 时间 / 判断结果
    "month": str,           # 月支，如 "丑"
    "day_ganzhi": str,      # 日干支，如 "己亥"
    "result": str,          # "胜" / "败" / 其它原样显示

    # 新格式才有（旧案例统一 None）
    "xun_head": str | None, # 旬首，如 "甲子"
    "xun_void": str | None, # 旬空，如 "戌亥空"

    # 卦信息
    "hexagrams": {
        "fly": HexagramView,
        "mut": HexagramView | None,
        "hid": HiddenHexagramView
    },

    # 爻信息（已按显示规则裁剪）
    "lines": {
        "fly": list[LineView],   # 主卦爻
        "mut": list[LineView],   # 变卦爻
        "hid": list[LineView]    # 藏卦爻（全）
    }
}

三、卦 View（主卦 / 变卦）
HexagramView（fly / mut）
HexagramView = {
    "name": str,            # 卦名，如 "水地比"
    "palace": str,          # 卦宫，如 "坤"
    "relation": str | None, # 冲合，如 "六合" / "六冲"
    "generation": str,      # 世数，如 "归魂" / "游魂" / "二世"
    "motion": str | None    # 动静描述，仅主卦有，如 "二动"
}


说明：

变卦的 motion 固定为 None
世位，应位不显示

HiddenHexagramView（藏卦专用）
HiddenHexagramView = {
    "name": str,            # 卦名
    # 以下字段在藏卦中不展示，统一为 None
    "palace": None,
    "relation": None,
    "generation": None,
    "motion": None
}

四、爻 View（LineView）

爻 View 是 最终展示单元
不包含任何飞伏/生克/长生等复杂计算字段

LineView = {
    "pos": str,         # 爻位，如 "初" / "二" / "上"
    "branch": str,      # 地支，如 "酉"
    "relative": str,    # 六亲，如 "兄弟" / "官鬼"
    "yy": str,          # 阴阳："阴" / "阳"

    "is_shi": bool,     # 是否世
    "is_ying": bool,    # 是否应

    "motion": str,      # 动静：主卦=动；变卦=变；藏卦=藏
    "void": bool        # 是否旬空
}

重要裁剪规则（必须遵守）

变卦、藏卦不展示动静描述文本

五、Index / Query Layer（不暴露给前端）

用于排序、过滤的字段（Python 内部使用）：

query = {
    "id": str,
    "month": str,
    "day_stem": str,
    "day_branch": str,
    "result": str,

    "hex_names": list[str],     # 主 / 变 / 藏 卦名集合
    "has_mut": bool             # 是否有变卦
}


⚠️ Query Layer 不输出到 HTML

六、旧 / 新 jsonl 兼容规则
字段	新 jsonl	旧 jsonl
xun_head	有	None
xun_void	有	None
卦字段顺序	不假设	不假设
爻字段	多	仅提取所需

任意缺失字段 → View 中置为 None

单条记录结构不完整 → 跳过并警告

七、前端约束（必须）

HTML / JS 不得访问 raw 字段

所有字段名以本 schema 为准

若字段为 None：

卦列显示为 “—”

爻字段可省略或淡化显示

八、最小展示保证（验收点）

index.html 能显示：

案例序号、月支、日干支、主卦名、变卦名、藏卦名、胜败

detail.html：

三列（主 / 变 / 藏）

主见6爻

变见6爻

藏见六爻

九、结语（给agent）

This schema is frozen.
Do not infer or invent new display fields.
All transformations must map raw → query → view strictly.