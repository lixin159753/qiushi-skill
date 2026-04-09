from typing import Dict, Optional
from rag_order_matching.models.data_models import OrderInfo
import re
import json

class OrderParser:
    def __init__(self):
        pass
    
    def parse_order(self, order_text: str) -> OrderInfo:
        """
        解析订单文本，转换为结构化的OrderInfo对象
        """
        # 提取订单ID
        order_id = self._extract_order_id(order_text)
        
        # 提取产品名称
        product_name = self._extract_product_name(order_text)
        
        # 提取产品尺寸
        product_size = self._extract_product_size(order_text)
        
        # 提取尺寸容差
        size_tolerance = self._extract_size_tolerance(order_text)
        
        # 提取材质类型
        material_type = self._extract_material_type(order_text)
        
        # 提取清洁度要求
        cleanliness = self._extract_cleanliness(order_text)
        
        # 提取是否需要精加工
        is_fine_machining = self._extract_fine_machining(order_text)
        
        # 提取压机吨位
        pressure_tonnage = self._extract_pressure_tonnage(order_text)
        
        # 提取质量要求
        quality_requirement = self._extract_quality_requirement(order_text)
        
        # 提取生产数量
        production_volume = self._extract_production_volume(order_text)
        
        # 提取交货日期
        delivery_date = self._extract_delivery_date(order_text)
        
        # 提取其他要求
        notes = self._extract_notes(order_text)
        
        # 创建OrderInfo对象
        order = OrderInfo(
            order_id=order_id,
            product_name=product_name,
            product_size=product_size,
            size_tolerance=size_tolerance,
            material_type=material_type,
            cleanliness=cleanliness,
            is_fine_machining=is_fine_machining,
            pressure_tonnage=pressure_tonnage,
            quality_requirement=quality_requirement,
            production_volume=production_volume,
            delivery_date=delivery_date,
            notes=notes,
            created_at="2024-01-01"
        )
        
        return order
    
    def _extract_order_id(self, text: str) -> str:
        """
        提取订单ID
        """
        match = re.search(r'订单[号ID]?[:：]?\s*([A-Za-z0-9-]+)', text)
        return match.group(1) if match else f"ORD-{hash(text) % 10000}"
    
    def _extract_product_name(self, text: str) -> str:
        """
        提取产品名称
        """
        patterns = [
            r'产品[名称]?[:：]?\s*([^，,。.]+)',
            r'需要生产[:：]?\s*([^，,。.]+)',
            r'加工[:：]?\s*([^，,。.]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        return "未知产品"
    
    def _extract_product_size(self, text: str) -> float:
        """
        提取产品尺寸
        """
        match = re.search(r'(尺寸|规格)[:：]?\s*(\d+\.?\d*)\s*mm?', text)
        if match:
            return float(match.group(2))
        
        # 尝试提取数字
        match = re.search(r'(\d+\.?\d*)\s*mm?', text)
        if match:
            return float(match.group(1))
        
        return 0.0
    
    def _extract_size_tolerance(self, text: str) -> float:
        """
        提取尺寸容差
        """
        match = re.search(r'容差[:：]?\s*(\d+\.?\d*)\s*mm?', text)
        if match:
            return float(match.group(1))
        return 0.1
    
    def _extract_material_type(self, text: str) -> str:
        """
        提取材质类型
        """
        materials = ['不锈钢', '铝合金', '铜', '铁', '塑料', '橡胶', '陶瓷']
        for material in materials:
            if material in text:
                return material
        return "未知材质"
    
    def _extract_cleanliness(self, text: str) -> str:
        """
        提取清洁度要求
        """
        match = re.search(r'清洁度[:：]?\s*([^，,。.]+)', text)
        if match:
            return match.group(1).strip()
        return "标准"
    
    def _extract_fine_machining(self, text: str) -> bool:
        """
        提取是否需要精加工
        """
        keywords = ['精加工', '精密', '高精度', '抛光', '研磨']
        for keyword in keywords:
            if keyword in text:
                return True
        return False
    
    def _extract_pressure_tonnage(self, text: str) -> Optional[int]:
        """
        提取压机吨位
        """
        match = re.search(r'(压机|压力)[:：]?\s*(\d+)\s*吨', text)
        if match:
            return int(match.group(2))
        return None
    
    def _extract_quality_requirement(self, text: str) -> str:
        """
        提取质量要求
        """
        match = re.search(r'质量要求[:：]?\s*([^，,。.]+)', text)
        if match:
            return match.group(1).strip()
        return "标准"
    
    def _extract_production_volume(self, text: str) -> int:
        """
        提取生产数量
        """
        match = re.search(r'(数量|批量)[:：]?\s*(\d+)', text)
        if match:
            return int(match.group(2))
        return 1
    
    def _extract_delivery_date(self, text: str) -> Optional[str]:
        """
        提取交货日期
        """
        match = re.search(r'(交货|交期)[:：]?\s*([^，,。.]+)', text)
        if match:
            return match.group(1).strip()
        return None
    
    def _extract_notes(self, text: str) -> str:
        """
        提取其他要求
        """
        return text
    
    def parse_with_llm(self, order_text: str) -> OrderInfo:
        """
        使用LLM解析订单文本
        实际项目中这里会调用真实的LLM API
        """
        # 模拟LLM解析结果
        # 实际项目中，这里应该构造prompt并调用LLM API
        
        # 简单的规则解析作为fallback
        return self.parse_order(order_text)