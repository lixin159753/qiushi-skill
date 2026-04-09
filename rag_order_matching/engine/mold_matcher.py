from typing import List, Dict, Tuple
from rag_order_matching.models.data_models import OrderInfo, MoldInfo

class MoldMatcher:
    def __init__(self):
        self.weights = {
            'size_match': 0.4,
            'material_compatibility': 0.25,
            'status': 0.15,
            'success_rate': 0.1,
            'production_efficiency': 0.1
        }
    
    def match_molds(self, order: OrderInfo, molds: List[MoldInfo]) -> List[Tuple[MoldInfo, float]]:
        """
        匹配模具并返回按评分排序的结果
        """
        matched_molds = []
        
        for mold in molds:
            # 计算各维度得分
            size_match_score = self._calculate_size_match(order, mold)
            material_score = self._calculate_material_compatibility(order, mold)
            status_score = self._calculate_status_score(mold)
            success_score = mold.success_rate
            efficiency_score = mold.production_efficiency
            
            # 计算综合评分
            total_score = (
                size_match_score * self.weights['size_match'] +
                material_score * self.weights['material_compatibility'] +
                status_score * self.weights['status'] +
                success_score * self.weights['success_rate'] +
                efficiency_score * self.weights['production_efficiency']
            )
            
            matched_molds.append((mold, total_score))
        
        # 按评分排序
        matched_molds.sort(key=lambda x: x[1], reverse=True)
        return matched_molds
    
    def _calculate_size_match(self, order: OrderInfo, mold: MoldInfo) -> float:
        """
        计算尺寸匹配度
        """
        # 计算平均尺寸
        mold_avg_size = (mold.size_inner + mold.size_outer) / 2
        order_size = order.product_size
        
        # 计算尺寸差异
        size_diff = abs(order_size - mold_avg_size)
        
        # 计算容差范围
        total_tolerance = max(order.size_tolerance, mold.tolerance)
        
        # 计算匹配度
        if total_tolerance == 0:
            return 1.0 if size_diff == 0 else 0.5
        
        match_score = 1.0 - (size_diff / (total_tolerance * 2))
        return max(0.5, min(1.0, match_score))
    
    def _calculate_material_compatibility(self, order: OrderInfo, mold: MoldInfo) -> float:
        """
        计算材质兼容性
        """
        if order.material_type in mold.applicable_material:
            return 1.0
        return 0.5
    
    def _calculate_status_score(self, mold: MoldInfo) -> float:
        """
        计算状态得分
        """
        status_scores = {
            '可用': 1.0,
            '维护中': 0.5,
            '故障': 0.0
        }
        return status_scores.get(mold.status, 0.5)
    
    def filter_molds(self, order: OrderInfo, molds: List[MoldInfo]) -> List[MoldInfo]:
        """
        基于硬性指标筛选模具
        """
        filtered_molds = []
        
        for mold in molds:
            # 尺寸检查
            size_match = self._calculate_size_match(order, mold)
            if size_match < 0.7:
                continue
            
            # 材质检查
            material_match = self._calculate_material_compatibility(order, mold)
            if material_match < 0.5:
                continue
            
            # 压机吨位检查
            if order.pressure_tonnage and mold.press_tonnage < order.pressure_tonnage:
                continue
            
            # 状态检查
            if mold.status != '可用':
                continue
            
            filtered_molds.append(mold)
        
        return filtered_molds