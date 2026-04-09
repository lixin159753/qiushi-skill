from typing import List, Dict, Tuple
from rag_order_matching.models.data_models import OrderInfo, FormulaInfo

class FormulaRecommender:
    def __init__(self):
        self.weights = {
            'product_type_match': 0.3,
            'quality_requirement_match': 0.25,
            'success_rate': 0.2,
            'process_compatibility': 0.15,
            'cost_optimization': 0.1
        }
    
    def recommend_formulas(self, order: OrderInfo, formulas: List[FormulaInfo]) -> List[Tuple[FormulaInfo, float]]:
        """
        推荐配方并返回按评分排序的结果
        """
        recommended_formulas = []
        
        for formula in formulas:
            # 计算各维度得分
            product_type_score = self._calculate_product_type_match(order, formula)
            quality_score = self._calculate_quality_match(order, formula)
            success_score = formula.success_rate
            compatibility_score = self._calculate_process_compatibility(order, formula)
            cost_score = self._calculate_cost_optimization(formula)
            
            # 计算综合评分
            total_score = (
                product_type_score * self.weights['product_type_match'] +
                quality_score * self.weights['quality_requirement_match'] +
                success_score * self.weights['success_rate'] +
                compatibility_score * self.weights['process_compatibility'] +
                cost_score * self.weights['cost_optimization']
            )
            
            recommended_formulas.append((formula, total_score))
        
        # 按评分排序
        recommended_formulas.sort(key=lambda x: x[1], reverse=True)
        return recommended_formulas
    
    def _calculate_product_type_match(self, order: OrderInfo, formula: FormulaInfo) -> float:
        """
        计算产品类型匹配度
        """
        from difflib import SequenceMatcher
        similarity = SequenceMatcher(None, order.product_name, formula.product_type).ratio()
        return similarity
    
    def _calculate_quality_match(self, order: OrderInfo, formula: FormulaInfo) -> float:
        """
        计算质量要求匹配度
        """
        from difflib import SequenceMatcher
        similarity = SequenceMatcher(None, order.quality_requirement, formula.quality_grade).ratio()
        return similarity
    
    def _calculate_process_compatibility(self, order: OrderInfo, formula: FormulaInfo) -> float:
        """
        计算工艺兼容性
        """
        # 简单的工艺兼容性检查
        if order.is_fine_machining and '精密' in formula.quality_grade:
            return 1.0
        return 0.8
    
    def _calculate_cost_optimization(self, formula: FormulaInfo) -> float:
        """
        计算成本优化度
        """
        # 成本越低得分越高
        base_cost = 1000.0
        cost_ratio = base_cost / (formula.cost_estimate + 1)
        return min(1.0, cost_ratio)
    
    def filter_formulas(self, order: OrderInfo, formulas: List[FormulaInfo]) -> List[FormulaInfo]:
        """
        基于硬性指标筛选配方
        """
        filtered_formulas = []
        
        for formula in formulas:
            # 产品类型检查
            product_match = self._calculate_product_type_match(order, formula)
            if product_match < 0.5:
                continue
            
            # 质量要求检查
            quality_match = self._calculate_quality_match(order, formula)
            if quality_match < 0.5:
                continue
            
            # 成功率检查
            if formula.success_rate < 0.7:
                continue
            
            filtered_formulas.append(formula)
        
        return filtered_formulas