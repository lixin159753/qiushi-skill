from dataclasses import dataclass
from typing import Optional, Dict

@dataclass
class OrderInfo:
    order_id: str              # 订单ID
    product_name: str          # 产品名称
    product_size: float        # 产品尺寸(mm)
    size_tolerance: float      # 尺寸容差(mm)
    material_type: str         # 材质类型
    cleanliness: str           # 清洁度要求
    is_fine_machining: bool    # 是否需要精加工
    pressure_tonnage: Optional[int] = None  # 压机吨位
    quality_requirement: str = ""  # 质量要求
    production_volume: int = 0  # 生产数量
    delivery_date: Optional[str] = None  # 交货日期
    notes: str = ""            # 其他要求
    created_at: str = ""       # 创建时间

@dataclass
class MoldInfo:
    mold_id: str               # 模具ID
    mold_name: str             # 模具名称
    size_inner: float          # 内径(mm)
    size_outer: float          # 外径(mm)
    size_height: float         # 高度(mm)
    tolerance: float           # 尺寸容差(mm)
    applicable_material: str   # 适用材质
    press_tonnage: int         # 所需压机吨位
    status: str                # 使用状态
    usage_count: int           # 使用次数
    last_maintenance: str      # 最后维护日期
    next_maintenance: str      # 下次维护日期
    maintenance_cycle: int     # 维护周期
    success_rate: float        # 历史成功率
    production_efficiency: float  # 生产效率
    location: str              # 存放位置

@dataclass
class FormulaInfo:
    formula_id: str            # 配方ID
    formula_name: str          # 配方名称
    product_type: str          # 适用产品类型
    material_composition: Dict[str, float]  # 材料成分
    heat_resistance: str       # 耐热等级
    tensile_strength: int      # 抗拉强度(MPa)
    certification: str         # 认证信息
    success_rate: float        # 历史成功率
    process_params: Dict[str, float]  # 工艺参数
    cost_estimate: float       # 成本估算
    production_cycle: float    # 生产周期
    quality_grade: str         # 质量等级
    environmental_impact: str  # 环境影响

@dataclass
class MatchResult:
    match_id: str              # 匹配ID
    mold_id: str               # 模具ID
    mold_name: str             # 模具名称
    formula_id: str            # 配方ID
    formula_name: str          # 配方名称
    score: float               # 综合评分(0-1)
    confidence: float          # 匹配置信度(0-1)
    size_match: float          # 尺寸匹配度(0-1)
    quality_score: float       # 质量评分(0-1)
    cost_score: float          # 成本评分(0-1)
    efficiency_score: float    # 效率评分(0-1)
    recommendation_reason: str # 推荐理由
    risk_assessment: str       # 风险评估
    estimated_delivery: str    # 预计交货时间
    estimated_cost: float      # 预计成本
    mold_details: Dict         # 模具详细信息
    formula_details: Dict      # 配方详细信息
    created_at: str            # 创建时间