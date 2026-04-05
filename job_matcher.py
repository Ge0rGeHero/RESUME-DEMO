import os
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from typing import List, Dict, Optional


class JobMatcher:
    """岗位匹配器，基于向量检索最匹配的岗位"""

    def __init__(
        self,
        db_path: str = "./rag_database",
        collection_name: str = "job_positions",
        model_name: str = "BAAI/bge-small-zh-v1.5",
    ):
        """
        初始化岗位匹配器

        Args:
            db_path: Qdrant数据库路径
            collection_name: 集合名称
            model_name: 嵌入模型名称
        """
        self.db_path = db_path
        self.collection_name = collection_name
        self.model_name = model_name

        # 加载模型
        print(f"正在加载嵌入模型: {model_name}...")
        self.model = SentenceTransformer(model_name)

        # 初始化客户端
        self.client = QdrantClient(path=db_path)

    def _generate_text_for_search(self, resume_data: Dict) -> str:
        """
        将简历数据组合成适合搜索的文本

        Args:
            resume_data: 结构化简历数据

        Returns:
            组合后的文本
        """
        parts = []

        # 添加技能
        skills_list = []
        skills = resume_data.get("skills", {})
        for key, value in skills.items():
            if isinstance(value, list):
                skills_list.extend(value)
        if skills_list:
            parts.append("技能：" + ", ".join(skills_list))

        # 添加工作经历
        experiences = resume_data.get("work_experience", [])
        if experiences:
            exp_text = "工作经历："
            for exp in experiences:
                company = exp.get("company", "")
                position = exp.get("position", "")
                description = exp.get("description", "")
                exp_text += f"{company} {position} {description} "
            parts.append(exp_text)

        # 添加项目经历
        projects = resume_data.get("projects", [])
        if projects:
            project_text = "项目经历："
            for proj in projects:
                name = proj.get("name", "")
                tech = ", ".join(proj.get("technologies", []))
                project_text += f"{name} 技术栈：{tech} "
            parts.append(project_text)

        # 添加教育背景
        education = resume_data.get("education", [])
        if education:
            edu_text = "教育背景："
            for edu in education:
                school = edu.get("school", "")
                major = edu.get("major", "")
                degree = edu.get("degree", "")
                edu_text += f"{school} {major} {degree} "
            parts.append(edu_text)

        return " ".join(parts)

    def search(self, resume_data: Dict, top_k: int = 5) -> List[Dict]:
        """
        搜索最匹配的岗位

        Args:
            resume_data: 结构化简历数据
            top_k: 返回的岗位数量

        Returns:
            匹配的岗位列表，每个岗位包含原始数据和相似度分数
        """
        # 生成搜索文本
        search_text = self._generate_text_for_search(resume_data)

        print(f"🔍 正在搜索匹配岗位，搜索文本长度: {len(search_text)}")

        # 生成向量
        query_vector = self.model.encode(
            search_text, normalize_embeddings=True
        ).tolist()

        # 执行搜索
        try:
            results = self.client.query_points(
                collection_name=self.collection_name,
                query=query_vector,
                limit=top_k,
                with_payload=True,
            )

            # 转换结果为统一格式
            matched_jobs = []
            for result in results.points:
                payload = result.payload if result.payload else {}
                job = {
                    "score": result.score,
                    "job_title": payload.get("job_title", ""),
                    "city": payload.get("city", ""),
                    "salary": payload.get("salary", ""),
                    "hard_skills": payload.get("hard_skills", []),
                    "soft_skills": payload.get("soft_skills", []),
                    "experience": payload.get("experience", ""),
                    "education": payload.get("education", ""),
                    "raw_text": payload.get("raw_text", ""),
                }
                matched_jobs.append(job)

            return matched_jobs

        except Exception as e:
            raise RuntimeError(f"岗位检索失败: {e}")

    def get_best_match(self, resume_data: Dict) -> Optional[Dict]:
        """
        获取最佳匹配的岗位

        Args:
            resume_data: 结构化简历数据

        Returns:
            最佳匹配的岗位
        """
        matches = self.search(resume_data, top_k=1)
        return matches[0] if matches else None


def main():
    """测试函数"""
    import sys
    import json

    if len(sys.argv) < 2:
        print("使用方法: python job_matcher.py <结构化简历JSON文件>")
        return

    json_path = sys.argv[1]

    with open(json_path, "r", encoding="utf-8") as f:
        resume_data = json.load(f)

    matcher = JobMatcher()

    print("正在搜索匹配岗位...")
    matched_jobs = matcher.search(resume_data, top_k=3)

    print(f"\n找到 {len(matched_jobs)} 个匹配岗位:")
    for i, job in enumerate(matched_jobs, 1):
        print(f"\n【匹配 #{i}】 相似度: {job['score']:.4f}")
        print(f"岗位: {job['job_title']} | {job['city']}")
        print(f"薪资: {job['salary']} | 经验: {job['experience']}")
        print(f"技能: {', '.join(job['hard_skills'][:5])}")


if __name__ == "__main__":
    main()
