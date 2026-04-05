import re
from typing import Dict, List, Tuple, Optional


class MatchAnalyzer:
    """简历与岗位匹配度分析器"""

    def __init__(self):
        # 学历等级映射
        self.degree_levels = {
            "博士": 5,
            "硕士": 4,
            "研究生": 4,
            "本科": 3,
            "大专": 2,
            "专科": 2,
            "高中": 1,
            "中专": 1,
        }

    def analyze(self, resume_data: Dict, job_data: Dict) -> Dict:
        """
        分析简历与岗位的匹配度

        Args:
            resume_data: 结构化简历数据
            job_data: 岗位数据

        Returns:
            匹配度分析结果
        """
        results = {}

        # 1. 硬技能匹配度
        results["skills_match"] = self._analyze_skills(resume_data, job_data)

        # 2. 经验匹配度
        results["experience_match"] = self._analyze_experience(resume_data, job_data)

        # 3. 学历匹配度
        results["education_match"] = self._analyze_education(resume_data, job_data)

        # 4. 软技能匹配度
        results["soft_skills_match"] = self._analyze_soft_skills(resume_data, job_data)

        # 计算总体匹配度（加权平均）
        weights = {
            "skills_match": 0.4,
            "experience_match": 0.3,
            "education_match": 0.2,
            "soft_skills_match": 0.1,
        }

        total_score = sum(
            results[key]["score"] * weights[key] for key in weights.keys()
        )
        results["overall_match"] = {
            "score": total_score,
            "label": self._get_score_label(total_score),
        }

        return results

    def _analyze_skills(self, resume_data: Dict, job_data: Dict) -> Dict:
        """
        分析硬技能匹配度

        Args:
            resume_data: 简历数据
            job_data: 岗位数据

        Returns:
            技能匹配分析结果
        """
        # 获取简历技能
        resume_skills = self._extract_resume_skills(resume_data)

        # 获取岗位要求的技能
        job_skills = job_data.get("hard_skills", [])

        if not job_skills:
            return {
                "score": 0.8,  # 没有明确技能要求，给较高分数
                "matched_skills": [],
                "missing_skills": [],
                "extra_skills": resume_skills,
                "details": "岗位未明确指定技能要求",
            }

        # 计算匹配的技能
        matched_skills = []
        missing_skills = []
        extra_skills = []

        job_skills_lower = [s.lower() for s in job_skills]
        resume_skills_lower = [s.lower() for s in resume_skills]

        # 查找匹配的技能
        for i, skill_lower in enumerate(resume_skills_lower):
            original_skill = resume_skills[i]

            # 精确匹配
            if skill_lower in job_skills_lower:
                matched_skills.append(original_skill)

            # 模糊匹配（包含关系）
            else:
                for j, job_skill_lower in enumerate(job_skills_lower):
                    if job_skill_lower in skill_lower or skill_lower in job_skill_lower:
                        matched_skills.append(original_skill)
                        break
                else:
                    extra_skills.append(original_skill)

        # 查找缺失的技能
        for i, skill_lower in enumerate(job_skills_lower):
            if not any(
                skill_lower in rs or rs in skill_lower for rs in resume_skills_lower
            ):
                missing_skills.append(job_skills[i])

        # 计算匹配分数
        if job_skills:
            match_ratio = len(matched_skills) / len(job_skills)
            score = min(1.0, match_ratio * 1.1)  # 稍微提高奖励
        else:
            score = 0.5

        return {
            "score": score,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "extra_skills": extra_skills,
            "match_count": len(matched_skills),
            "require_count": len(job_skills),
            "details": f"匹配 {len(matched_skills)}/{len(job_skills)} 个技能",
        }

    def _extract_resume_skills(self, resume_data: Dict) -> List[str]:
        """从简历中提取所有技能"""
        skills = []
        skills_dict = resume_data.get("skills", {})

        for value in skills_dict.values():
            if isinstance(value, list):
                skills.extend(value)

        # 去重
        return list(set(skills))

    def _analyze_experience(self, resume_data: Dict, job_data: Dict) -> Dict:
        """
        分析工作经历匹配度

        Args:
            resume_data: 简历数据
            job_data: 岗位数据

        Returns:
            经验匹配分析结果
        """
        # 获取简历工作年限
        resume_years = resume_data.get("total_experience_years", 0)
        if not isinstance(resume_years, (int, float)):
            resume_years = 0

        # 解析岗位要求的年限
        job_exp_text = job_data.get("experience", "")
        job_years = self._parse_experience_years(job_exp_text)

        # 计算匹配分数
        if job_years is None:
            # 岗位未明确年限要求
            score = 0.8
            details = "岗位未明确要求工作年限"
        elif resume_years >= job_years:
            # 满足要求，根据超出程度给分
            excess = resume_years - job_years
            if excess > 5:
                score = 0.95  # 经验非常丰富
            elif excess > 2:
                score = 1.0  # 经验丰富，加分
            else:
                score = 0.9  # 刚好满足
            details = f"满足要求（简历{resume_years}年 vs 岗位要求{job_years}年）"
        else:
            # 不满足要求
            gap = job_years - resume_years
            if gap <= 1:
                score = 0.7  # 稍微不足
            elif gap <= 3:
                score = 0.5  # 不足
            else:
                score = 0.3  # 严重不足
            details = (
                f"经验不足（简历{resume_years}年 vs 岗位要求{job_years}年，差{gap}年）"
            )

        return {
            "score": score,
            "resume_years": resume_years,
            "required_years": job_years,
            "details": details,
        }

    def _parse_experience_years(self, exp_text: str) -> Optional[int]:
        """
        解析经验年限文本

        Args:
            exp_text: 经验要求文本

        Returns:
            要求的年限，无法解析则返回None
        """
        if not exp_text:
            return None

        # 匹配数字 + 年
        match = re.search(r"(\d+)\s*年", exp_text)
        if match:
            return int(match.group(1))

        # 匹配数字 + 年以上
        match = re.search(r"(\d+)\s*年以上", exp_text)
        if match:
            return int(match.group(1))

        # 匹配1-3年格式
        match = re.search(r"(\d+)-(\d+)\s*年", exp_text)
        if match:
            return int(match.group(1))  # 取最小值

        return None

    def _analyze_education(self, resume_data: Dict, job_data: Dict) -> Dict:
        """
        分析学历匹配度

        Args:
            resume_data: 简历数据
            job_data: 岗位数据

        Returns:
            学历匹配分析结果
        """
        # 获取简历最高学历
        resume_degree = resume_data.get("highest_degree", "")

        # 获取岗位学历要求
        job_education = job_data.get("education", "")

        # 计算分数
        resume_level = self._get_degree_level(resume_degree)
        job_level = self._get_degree_level(job_education)

        if job_level is None:
            # 岗位未明确要求
            score = 0.8
            details = "岗位未明确学历要求"
        elif resume_level >= job_level:
            # 满足要求
            score = 1.0
            details = f"满足要求（简历{resume_degree} vs 岗位要求{job_education}）"
        elif resume_level >= job_level - 1:
            # 稍微不足（差一级）
            score = 0.6
            details = (
                f"学历略低于要求（简历{resume_degree} vs 岗位要求{job_education}）"
            )
        else:
            # 严重不足
            score = 0.3
            details = f"学历不足（简历{resume_degree} vs 岗位要求{job_education}）"

        return {
            "score": score,
            "resume_degree": resume_degree,
            "required_degree": job_education,
            "details": details,
        }

    def _get_degree_level(self, degree_text: str) -> int:
        """
        获取学历等级

        Args:
            degree_text: 学历文本

        Returns:
            学历等级，无法识别返回0
        """
        if not degree_text:
            return 0

        degree_text = degree_text.lower()

        for degree, level in self.degree_levels.items():
            if degree.lower() in degree_text or degree_text in degree.lower():
                return level

        return 0

    def _analyze_soft_skills(self, resume_data: Dict, job_data: Dict) -> Dict:
        """
        分析软技能匹配度

        Args:
            resume_data: 简历数据
            job_data: 岗位数据

        Returns:
            软技能匹配分析结果
        """
        # 获取简历软技能
        resume_soft_skills = resume_data.get("skills", {}).get("soft_skills", [])

        # 获取岗位软技能
        job_soft_skills = job_data.get("soft_skills", [])

        if not job_soft_skills:
            return {"score": 0.8, "matched": [], "details": "岗位未明确要求软技能"}

        # 计算匹配
        matched = []
        job_lower = [s.lower() for s in job_soft_skills]

        for skill in resume_soft_skills:
            if skill.lower() in job_lower:
                matched.append(skill)

        match_ratio = len(matched) / len(job_soft_skills) if job_soft_skills else 0

        return {
            "score": min(1.0, match_ratio * 1.2),  # 软技能要求通常较宽松
            "matched": matched,
            "details": f"匹配 {len(matched)}/{len(job_soft_skills)} 个软技能",
        }

    def _get_score_label(self, score: float) -> str:
        """
        根据分数获取标签

        Args:
            score: 分数

        Returns:
            标签
        """
        if score >= 0.9:
            return "优秀"
        elif score >= 0.75:
            return "良好"
        elif score >= 0.6:
            return "合格"
        elif score >= 0.4:
            return "一般"
        else:
            return "较差"


def main():
    """测试函数"""
    import json
    import sys

    if len(sys.argv) < 3:
        print("使用方法: python match_analyzer.py <简历JSON> <岗位JSON>")
        return

    with open(sys.argv[1], "r", encoding="utf-8") as f:
        resume_data = json.load(f)

    with open(sys.argv[2], "r", encoding="utf-8") as f:
        job_data = json.load(f)

    analyzer = MatchAnalyzer()
    results = analyzer.analyze(resume_data, job_data)

    print("=== 匹配度分析结果 ===")
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
