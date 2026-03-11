# main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, validator
from typing import Optional
import uvicorn
from fastapi_standalone_docs import StandaloneDocs
from assignBuilder import assignBuilder  # 确保 assignBuilder.py 在同一目录


app = FastAPI(title="六爻排盘 API", description="输入八字和6位数字（6789）进行六爻排盘")
StandaloneDocs(app=app)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源，生产环境可限定为前端域名
    allow_methods=["*"],
    allow_headers=["*"],
)
# 创建引擎实例（全局变量，避免重复初始化）
builder = assignBuilder()


class LiuyaoInput(BaseModel):
    """接收前端输入的六爻排盘参数"""
    ininum: str
    year_stem: Optional[str] = None
    year_brch: Optional[str] = None
    month_stem: Optional[str] = None
    month_brch: Optional[str] = None
    day_stem: Optional[str] = None
    day_brch: Optional[str] = None
    hour_stem: Optional[str] = None
    hour_brch: Optional[str] = None

    @validator('ininum')
    def validate_ininum(cls, v):
        if len(v) != 6:
            raise ValueError('ininum 必须为6位字符串')
        if not all(ch in '6789' for ch in v):
            raise ValueError('ininum 只能包含 6、7、8、9')
        return v

    # 其他字段不在此校验，因为允许 "〇" 或空，引擎内部会校验


@app.post("/api/liuyao")
def liuyao_paipan(input_data: LiuyaoInput):
    """
    六爻排盘接口
    - 接收 JSON 格式的八字和 6 位数字
    - 返回完整的排盘结果（卦、爻、四柱信息）
    """
    try:
        # 调用引擎的 get_raw 方法
        plant_info, hexa_info, line_info, tri_info, mot_dist = builder.get_raw(
            ininum=input_data.ininum,
            year_stem=input_data.year_stem,
            year_brch=input_data.year_brch,
            month_stem=input_data.month_stem,
            month_brch=input_data.month_brch,
            day_stem=input_data.day_stem,
            day_brch=input_data.day_brch,
            hour_stem=input_data.hour_stem,
            hour_brch=input_data.hour_brch
        )
    except ValueError as e:
        # 捕获引擎抛出的校验错误，返回 400
        raise HTTPException(status_code=400, detail=str(e))

    # 组织返回数据
    return {
        "plant": plant_info,      # 四柱信息列表
        "hexa": hexa_info,        # 主变藏三卦的概要信息
        "line": line_info,         # 所有爻的详细信息
        "tri": tri_info,           # 内外卦信息
        "mot_dist": mot_dist       # 动爻分布描述
    }


@app.get("/")
def root():
    return {"message": "六爻排盘 API 已启动，请访问 /docs 查看文档"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)