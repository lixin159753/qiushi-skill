import numpy as np
from typing import List, Dict, Tuple
from rag_order_matching.models.data_models import OrderInfo, MoldInfo, FormulaInfo, MatchResult

class MatchingAlgorithm:
    def __init__(self):
        pass
    
    def calculate_size_match(self, order_size: float, mold_size: float, tolerance: float) -> float:
        """
        计算尺寸匹配度
        公式：1.0 - |订单尺寸 - 模具尺寸| / (容差×2)
        范围：0.5-1.0
        """
        diff = abs(order_size - mold_size)
        max_allowed = tolerance * 2
        return max(0.5, 1.0 - diff / max_allowed) if max_allowed > 0 else 0.5
    
    def calculate_semantic_similarity(self, text1: str, text2: str) -> float:
        """
        计算文本语义相似度
        返回值：0-1，值越大表示相似度越高
        """
        # 这里使用简单的字符串相似度计算，实际项目中应使用Sentence-BERT等模型
        from difflib import SequenceMatcher
        return SequenceMatcher(None, text1, text2).ratio()
    
    def calculate_certification_match(self, formula: FormulaInfo, order: OrderInfo) -> float:
        """
        计算认证匹配度
        """
        if order.quality_requirement in formula.certification:
            return 1.0
        return 0.7
    
    def calculate_cost_optimization(self, formula: FormulaInfo, order: OrderInfo) -> float:
        """
        计算成本优化度
        """
        # 简单的成本评估逻辑
        base_cost = 1000.0
        cost_ratio = base_cost / (formula.cost_estimate + 1)
        return min(1.0, cost_ratio)
    
    def calculate_formula_score(self, formula: FormulaInfo, order: OrderInfo) -> float:
        """
        计算配方综合评分
        公式：语义相似度×0.4 + 历史成功率×0.3 + 认证匹配×0.15 + 成本优化×0.15
        """
        semantic_score = self.calculate_semantic_similarity(
            f"{formula.product_type} {formula.quality_grade}",
            f"{order.product_name} {order.quality_requirement}"
        )
        success_score = formula.success_rate
        certification_score = self.calculate_certification_match(formula, order)
        cost_score = self.calculate_cost_optimization(formula, order)
        
        return semantic_score * 0.4 + success_score * 0.3 + certification_score * 0.15 + cost_score * 0.15
    
    def stage1_exact_filtering(self, order: OrderInfo, molds: List[MoldInfo]) -> List[MoldInfo]:
        """
        阶段1: 精确筛选
        基于硬性指标的初步筛选，排除明显不匹配项
        """
        filtered_molds = []
        for mold in molds:
            # 尺寸匹配检查
            size_match = self.calculate_size_match(
                order.product_size, 
                (mold.size_inner + mold.size_outer) / 2, 
                max(order.size_tolerance, mold.tolerance)
            )
            
            # 材质兼容性检查
            material_match = order.material_type in mold.applicable_material
            
            # 压机吨位检查
            tonnage_match = not order.pressure_tonnage or mold.press_tonnage >= order.pressure_tonnage
            
            # 状态检查
            status_match = mold.status == "可用"
            
            if size_match >= 0.7 and material_match and tonnage_match and status_match:
                filtered_molds.append(mold)
        
        return filtered_molds
    
    def stage2_semantic_matching(self, order: OrderInfo, molds: List[MoldInfo]) -> List[Tuple[MoldInfo, float]]:
        """
        阶段2: 语义匹配
        基于RAG技术的语义相似度匹配
        """
        matched_molds = []
        for mold in molds:
            # 计算语义相似度
            semantic_score = self.calculate_semantic_similarity(
                f"{order.product_name} {order.material_type} {order.quality_requirement}",
                f"{mold.mold_name} {mold.applicable_material}"
            )
            matched_molds.append((mold, semantic_score))
        
        # 按语义相似度排序
        matched_molds.sort(key=lambda x: x[1], reverse=True)
        return matched_molds
    
    def stage3_multi_dimension_scoring(self, order: OrderInfo, molds: List[Tuple[MoldInfo, float]], 
                                     formulas: List[FormulaInfo]) -> List[MatchResult]:
        """
        阶段3: 多维度评分
        基于多维度指标的综合评分
        """
        results = []
        
        for mold, semantic_score in molds[:10]:  # 只处理前10个模具
            # 为每个模具匹配最优配方
            best_formula = None
            best_formula_score = 0
            
            for formula in formulas:
                formula_score = self.calculate_formula_score(formula, order)
                if formula_score > best_formula_score:
                    best_formula = formula
                    best_formula_score = formula_score
            
            if best_formula:
                # 计算综合评分
                size_match = self.calculate_size_match(
                    order.product_size, 
                    (mold.size_inner + mold.size_outer) / 2, 
                    max(order.size_tolerance, mold.tolerance)
                )
                
                # 多维度评分
                quality_score = best_formula.success_rate
                cost_score = self.calculate_cost_optimization(best_formula, order)
                efficiency_score = mold.production_efficiency
                
                # 综合评分
                total_score = (
                    size_match * 0.4 +
                    semantic_score * 0.2 +
                    quality_score * 0.2 +
                    cost_score * 0.1 +
                    efficiency_score * 0.1
                )
                
                # 创建匹配结果
                match_result = MatchResult(
                    match_id=f"match_{mold.mold_id}_{best_formula.formula_id}",
                    mold_id=mold.mold_id,
                    mold_name=mold.mold_name,
                    formula_id=best_formula.formula_id,
                    formula_name=best_formula.formula_name,
                    score=total_score,
                    confidence=total_score,
                    size_match=size_match,
                    quality_score=quality_score,
                    cost_score=cost_score,
                    efficiency_score=efficiency_score,
                    recommendation_reason=f"尺寸匹配度高({size_match:.2f})，配方成功率高({quality_score:.2f})",
                    risk_assessment="低风险" if total_score > 0.8 else "中等风险",
                    estimated_delivery="7天",
                    estimated_cost=best_formula.cost_estimate,
                    mold_details=mold.__dict__,
                    formula_details=best_formula.__dict__,
                    created_at="2024-01-01"
                )
                results.append(match_result)
        
        # 按综合评分排序
        results.sort(key=lambda x: x.score, reverse=True)
        return results
    
    def stage4_dynamic_optimization(self, results: List[MatchResult]) -> List[MatchResult]:
        """
        阶段4: 动态优化
        基于实时数据和反馈的动态优化
        """
        # 这里可以添加动态优化逻辑，比如根据实时生产数据调整评分
        return results
    
    def match(self, order: OrderInfo, molds: List[MoldInfo], formulas: List[FormulaInfo]) -> List[MatchResult]:
        """
        执行完整的四阶段匹配流程
        """
        # 阶段1: 精确筛选
        filtered_molds = self.stage1_exact_filtering(order, molds)
        
        if not filtered_molds:
            return []
        
        # 阶段2: 语义匹配
        semantic_matched = self.stage2_semantic_matching(order, filtered_molds)
        
        # 阶段3: 多维度评分
        scored_results = self.stage3_multi_dimension_scoring(order, semantic_matched, formulas)
        
        # 阶段4: 动态优化
        optimized_results = self.stage4_dynamic_optimization(scored_results)
        
        return optimized_results[:5]  # 返回Top-5结果