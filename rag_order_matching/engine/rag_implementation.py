import faiss
import numpy as np
from typing import List, Dict, Tuple
from rag_order_matching.models.data_models import OrderInfo, MoldInfo, FormulaInfo

class RAGImplementation:
    def __init__(self):
        self.mold_index = None
        self.formula_index = None
        self.mold_embeddings = []
        self.formula_embeddings = []
        self.mold_ids = []
        self.formula_ids = []
    
    def build_embeddings(self, molds: List[MoldInfo], formulas: List[FormulaInfo]):
        """
        构建向量索引
        """
        # 为模具构建嵌入
        self.mold_embeddings = []
        self.mold_ids = []
        for mold in molds:
            embedding = self._get_embedding(self._mold_to_text(mold))
            self.mold_embeddings.append(embedding)
            self.mold_ids.append(mold.mold_id)
        
        # 构建模具向量索引
        if self.mold_embeddings:
            self.mold_index = faiss.IndexFlatL2(len(self.mold_embeddings[0]))
            self.mold_index.add(np.array(self.mold_embeddings))
        
        # 为配方构建嵌入
        self.formula_embeddings = []
        self.formula_ids = []
        for formula in formulas:
            embedding = self._get_embedding(self._formula_to_text(formula))
            self.formula_embeddings.append(embedding)
            self.formula_ids.append(formula.formula_id)
        
        # 构建配方向量索引
        if self.formula_embeddings:
            self.formula_index = faiss.IndexFlatL2(len(self.formula_embeddings[0]))
            self.formula_index.add(np.array(self.formula_embeddings))
    
    def _mold_to_text(self, mold: MoldInfo) -> str:
        """
        将模具信息转换为文本
        """
        return f"{mold.mold_name} {mold.applicable_material} 尺寸{int(mold.size_inner)}-{int(mold.size_outer)}mm 高度{int(mold.size_height)}mm 压机吨位{int(mold.press_tonnage)}吨 成功率{int(mold.success_rate*100)}%"
    
    def _formula_to_text(self, formula: FormulaInfo) -> str:
        """
        将配方信息转换为文本
        """
        return f"{formula.formula_name} {formula.product_type} 质量等级{formula.quality_grade} 成功率{int(formula.success_rate*100)}% 成本{int(formula.cost_estimate)}元 生产周期{formula.production_cycle}小时"
    
    def _get_embedding(self, text: str) -> List[float]:
        """
        获取文本嵌入
        实际项目中应使用Sentence-BERT等模型
        """
        # 简单的字符编码作为示例
        # 实际项目中应使用真实的嵌入模型
        import hashlib
        hash_val = hashlib.md5(text.encode()).hexdigest()
        embedding = [int(hash_val[i:i+2], 16) / 255.0 for i in range(0, 32, 2)]
        return embedding
    
    def search_molds(self, query: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """
        搜索相似模具
        """
        if not self.mold_index:
            return []
        
        query_embedding = self._get_embedding(query)
        distances, indices = self.mold_index.search(np.array([query_embedding]), top_k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.mold_ids):
                results.append((self.mold_ids[idx], 1.0 - distances[0][i]))
        
        return results
    
    def search_formulas(self, query: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """
        搜索相似配方
        """
        if not self.formula_index:
            return []
        
        query_embedding = self._get_embedding(query)
        distances, indices = self.formula_index.search(np.array([query_embedding]), top_k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.formula_ids):
                results.append((self.formula_ids[idx], 1.0 - distances[0][i]))
        
        return results
    
    def enhance_matching(self, order: OrderInfo, molds: List[MoldInfo], formulas: List[FormulaInfo]) -> Dict:
        """
        使用RAG增强匹配过程
        """
        # 构建向量索引
        self.build_embeddings(molds, formulas)
        
        # 生成查询文本
        query_text = f"{order.product_name} {order.material_type} 尺寸{order.product_size}mm 质量要求{order.quality_requirement} {'需要精加工' if order.is_fine_machining else ''}"
        
        # 搜索相似模具
        mold_results = self.search_molds(query_text)
        
        # 搜索相似配方
        formula_results = self.search_formulas(query_text)
        
        return {
            'mold_matches': mold_results,
            'formula_matches': formula_results
        }