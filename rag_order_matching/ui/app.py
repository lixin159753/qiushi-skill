import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from rag_order_matching.engine.order_parser import OrderParser
from rag_order_matching.engine.matching_algorithm import MatchingAlgorithm
from rag_order_matching.models.data_models import MoldInfo, FormulaInfo
import json

# 设置页面配置
st.set_page_config(
    page_title="RAG+LLM 订单匹配系统",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 初始化组件
parser = OrderParser()
matcher = MatchingAlgorithm()

# 模拟数据
def get_sample_molds():
    return [
        MoldInfo(
            mold_id="M001",
            mold_name="不锈钢模具A",
            size_inner=10.0,
            size_outer=12.0,
            size_height=5.0,
            tolerance=0.1,
            applicable_material="不锈钢",
            press_tonnage=100,
            status="可用",
            usage_count=100,
            last_maintenance="2024-01-01",
            next_maintenance="2024-06-01",
            maintenance_cycle=180,
            success_rate=0.95,
            production_efficiency=0.9,
            location="A区"
        ),
        MoldInfo(
            mold_id="M002",
            mold_name="铝合金模具B",
            size_inner=10.5,
            size_outer=12.5,
            size_height=5.0,
            tolerance=0.1,
            applicable_material="铝合金",
            press_tonnage=80,
            status="可用",
            usage_count=80,
            last_maintenance="2024-01-15",
            next_maintenance="2024-06-15",
            maintenance_cycle=180,
            success_rate=0.92,
            production_efficiency=0.85,
            location="B区"
        ),
        MoldInfo(
            mold_id="M003",
            mold_name="不锈钢模具C",
            size_inner=9.5,
            size_outer=11.5,
            size_height=5.0,
            tolerance=0.1,
            applicable_material="不锈钢",
            press_tonnage=120,
            status="可用",
            usage_count=120,
            last_maintenance="2024-01-10",
            next_maintenance="2024-06-10",
            maintenance_cycle=180,
            success_rate=0.98,
            production_efficiency=0.92,
            location="A区"
        )
    ]

def get_sample_formulas():
    return [
        FormulaInfo(
            formula_id="F001",
            formula_name="不锈钢配方A",
            product_type="不锈钢零件",
            material_composition={"不锈钢": 90, "镍": 8, "铬": 2},
            heat_resistance="高温",
            tensile_strength=500,
            certification="ISO9001",
            success_rate=0.95,
            process_params={"温度": 1000, "压力": 50, "时间": 30},
            cost_estimate=800,
            production_cycle=2.5,
            quality_grade="精密",
            environmental_impact="低"
        ),
        FormulaInfo(
            formula_id="F002",
            formula_name="铝合金配方B",
            product_type="铝合金零件",
            material_composition={"铝合金": 95, "铜": 3, "镁": 2},
            heat_resistance="中温",
            tensile_strength=300,
            certification="ISO9001",
            success_rate=0.93,
            process_params={"温度": 800, "压力": 40, "时间": 25},
            cost_estimate=600,
            production_cycle=2.0,
            quality_grade="标准",
            environmental_impact="低"
        ),
        FormulaInfo(
            formula_id="F003",
            formula_name="不锈钢配方C",
            product_type="不锈钢精密零件",
            material_composition={"不锈钢": 92, "镍": 6, "铬": 2},
            heat_resistance="高温",
            tensile_strength=550,
            certification="ISO9001, ISO14001",
            success_rate=0.98,
            process_params={"温度": 1100, "压力": 60, "时间": 35},
            cost_estimate=1000,
            production_cycle=3.0,
            quality_grade="超精密",
            environmental_impact="中"
        )
    ]

# 页面标题
st.title("🤖 RAG+LLM 订单匹配系统")
st.markdown("---")

# 订单输入区
st.header("1. 订单输入")
order_text = st.text_area(
    "请输入订单需求描述",
    placeholder="例如：订单号：ORD-20240101，需要生产不锈钢零件，尺寸10mm，容差0.1mm，需要精加工，质量要求高...",
    height=150
)

# 示例订单
st.markdown("### 示例订单")
sample_orders = [
    "订单号：ORD-20240101，需要生产不锈钢零件，尺寸10mm，容差0.1mm，需要精加工，质量要求高",
    "订单号：ORD-20240102，需要生产铝合金零件，尺寸10.5mm，容差0.1mm，标准质量",
    "订单号：ORD-20240103，需要生产不锈钢精密零件，尺寸9.5mm，容差0.05mm，超精密质量"
]

for i, sample in enumerate(sample_orders):
    if st.button(f"使用示例 {i+1}", key=f"sample_{i}"):
        order_text = sample

# 匹配按钮
if st.button("开始匹配"):
    if order_text:
        with st.spinner("正在解析订单..."):
            # 解析订单
            order = parser.parse_order(order_text)
            
            # 显示解析结果
            st.header("2. 参数解析结果")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.subheader("基本信息")
                st.write(f"订单ID: {order.order_id}")
                st.write(f"产品名称: {order.product_name}")
                st.write(f"生产数量: {order.production_volume}")
            with col2:
                st.subheader("技术参数")
                st.write(f"产品尺寸: {order.product_size} mm")
                st.write(f"尺寸容差: {order.size_tolerance} mm")
                st.write(f"材质类型: {order.material_type}")
            with col3:
                st.subheader("其他要求")
                st.write(f"清洁度: {order.cleanliness}")
                st.write(f"是否精加工: {'是' if order.is_fine_machining else '否'}")
                st.write(f"质量要求: {order.quality_requirement}")
            
            # 获取模拟数据
            molds = get_sample_molds()
            formulas = get_sample_formulas()
            
            # 执行匹配
            with st.spinner("正在执行匹配算法..."):
                results = matcher.match(order, molds, formulas)
            
            # 显示匹配结果
            st.header("3. 匹配结果")
            
            if results:
                # 评分对比图
                st.subheader("3.1 方案评分对比")
                scores_data = {
                    "方案": [f"方案{i+1}" for i in range(len(results))],
                    "综合评分": [result.score for result in results],
                    "尺寸匹配": [result.size_match for result in results],
                    "质量评分": [result.quality_score for result in results],
                    "成本评分": [result.cost_score for result in results],
                    "效率评分": [result.efficiency_score for result in results]
                }
                
                df_scores = pd.DataFrame(scores_data)
                fig = px.bar(df_scores, x="方案", y="综合评分", color="综合评分", 
                           color_continuous_scale="greens", range_y=[0, 1])
                st.plotly_chart(fig, use_container_width=True)
                
                # 详细结果
                st.subheader("3.2 方案详情")
                for i, result in enumerate(results):
                    with st.expander(f"方案{i+1}: {result.mold_name} + {result.formula_name} (评分: {result.score:.2f})"):
                        col1, col2 = st.columns(2)
                        with col1:
                            st.subheader("模具信息")
                            st.write(f"模具ID: {result.mold_id}")
                            st.write(f"模具名称: {result.mold_name}")
                            st.write(f"尺寸范围: {result.mold_details['size_inner']}-{result.mold_details['size_outer']} mm")
                            st.write(f"适用材质: {result.mold_details['applicable_material']}")
                            st.write(f"历史成功率: {result.mold_details['success_rate']:.2f}")
                        with col2:
                            st.subheader("配方信息")
                            st.write(f"配方ID: {result.formula_id}")
                            st.write(f"配方名称: {result.formula_name}")
                            st.write(f"适用产品: {result.formula_details['product_type']}")
                            st.write(f"质量等级: {result.formula_details['quality_grade']}")
                            st.write(f"历史成功率: {result.formula_details['success_rate']:.2f}")
                        
                        st.subheader("推荐理由")
                        st.write(result.recommendation_reason)
                        
                        st.subheader("风险评估")
                        st.write(result.risk_assessment)
                        
                        st.subheader("预估信息")
                        st.write(f"预计交货时间: {result.estimated_delivery}")
                        st.write(f"预计成本: ¥{result.estimated_cost}")
                        
                # 多维雷达图
                st.subheader("3.3 方案多维度表现")
                if results:
                    categories = ['尺寸匹配', '质量评分', '成本评分', '效率评分']
                    fig = go.Figure()
                    
                    for i, result in enumerate(results[:3]):  # 只显示前3个方案
                        values = [result.size_match, result.quality_score, result.cost_score, result.efficiency_score]
                        fig.add_trace(go.Scatterpolar(
                            r=values,
                            theta=categories,
                            fill='toself',
                            name=f'方案{i+1}'
                        ))
                    
                    fig.update_layout(
                        polar=dict(
                            radialaxis=dict(visible=True, range=[0, 1])
                        ),
                        showlegend=True
                    )
                    st.plotly_chart(fig, use_container_width=True)
                    
                # 决策支持
                st.header("4. 智能决策支持")
                best_result = results[0]
                
                st.subheader("4.1 推荐方案")
                st.write(f"**推荐方案**: {best_result.mold_name} + {best_result.formula_name}")
                st.write(f"**推荐理由**: {best_result.recommendation_reason}")
                
                st.subheader("4.2 质量预测")
                st.write(f"基于历史数据，预计产品质量等级: {best_result.formula_details['quality_grade']}")
                
                st.subheader("4.3 成本估算")
                st.write(f"预计生产成本: ¥{best_result.estimated_cost}")
                
                st.subheader("4.4 交期预测")
                st.write(f"预计生产周期: {best_result.formula_details['production_cycle']} 小时")
                st.write(f"预计交货时间: {best_result.estimated_delivery}")
                
                st.subheader("4.5 风险评估")
                st.write(best_result.risk_assessment)
            else:
                st.warning("未找到匹配的模具和配方")
    else:
        st.error("请输入订单需求描述")

# 侧边栏信息
with st.sidebar:
    st.title("系统信息")
    st.markdown("---")
    st.subheader("系统功能")
    st.write("• 智能订单解析")
    st.write("• 多维度模具匹配")
    st.write("• 动态配方推荐")
    st.write("• 实时结果可视化")
    st.write("• 智能决策支持")
    st.markdown("---")
    st.subheader("技术架构")
    st.write("• 前端: Streamlit + Plotly")
    st.write("• 核心算法: 四阶段匹配")
    st.write("• 语义理解: RAG + LLM")
    st.write("• 数据存储: 向量数据库")
    st.markdown("---")
    st.subheader("联系我们")
    st.write("📧 support@rag-order-matching.com")
    st.write("📞 400-123-4567")