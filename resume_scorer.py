from typing import Dict


class ResumeScorer:
    """简历评分器，综合各维度分数给出总分和等级"""

    def score(self, match_analysis: Dict) -> Dict:
        """
        综合评分

        Args:
            match_analysis: 匹配度分析结果

        Returns:
            评分结果
        """
        # 获取总体匹配分数
        overall_score = match_analysis.get("overall_match", {}).get("score", 0)

        # 转换为百分制
        total_score = int(overall_score * 100)

        # 获取等级
        grade = self._get_grade(total_score)

        # 获取评级说明
        grade_description = self._get_grade_description(grade)

        # 获取各项得分详情
        details = {}
        for key, value in match_analysis.items():
            if key != "overall_match" and isinstance(value, dict) and "score" in value:
                details[key] = {
                    "score": int(value["score"] * 100),
                    "details": value.get("details", "")
                }

        return {
            "total_score": total_score,
            "grade": grade,
            "description": grade_description,
            "details": details,
            "overall_match_score": overall_score
        }

    def _get_grade(self, score: int) -> str:
        """
        根据分数获取等级

        Args:
            score: 百分制分数

        Returns:
            等级
        """
        if score >= 90:
            return "S"
        elif score >= 80:
            return "A"
        elif score >= 70:
            return "B"
        elif score >= 60:
            return "C"
        else:
            return "D"

    def _get_grade_description(self, grade: str) -> str:
        """
        获取等级说明

        Args:
            grade: 等级

        Returns:
            等级说明
        """
        descriptions = {
            "S": "非常匹配，推荐投递",
            "A": "匹配度高，建议投递",
            "B": "匹配度良好，可以尝试",
            "C": "匹配度一般，谨慎考虑",
            "D": "匹配度较低，不建议投递"
        }
        return descriptions.get(grade, "")

    def get_improvement_suggestions(self, match_analysis: Dict) -> list:
        """
        根据分析结果生成改进建议

        Args:
            match_analysis: 匹配度分析结果

        Returns:
            改进建议列表
        """
        suggestions = []

        # 技能建议
        skills_match = match_analysis.get("skills_match", {})
        missing_skills = skills_match.get("missing_skills", [])
        if missing_skills:
            suggestions.append({
                "category": "技能缺失",
                "priority": "高",
                "suggestion": f"建议补充以下技能：{', '.join(missing_skills[:5])}"
            })

        # 经验建议
        exp_match = match_analysis.get("experience_match", {})
        resume_years = exp_match.get("resume_years", 0)
        required_years = exp_match.get("required_years")
        if required_years and resume_years < required_years:
            gap = required_years - resume_years
            suggestions.append({
                "category": "工作经验",
                "priority": "中",
                "suggestion": f"工作年限要求{required_years}年，你目前{resume_years}年，相差{gap}年"
            })

        # 学历建议
        edu_match = match_analysis.get("education_match", {})
        if edu_match.get("score", 1) < 0.7:
            suggestions.append({
                "category": "学历",
                "priority": "高",
                "suggestion": f"学历要求较高，建议突出项目经验和技术能力来弥补"
            })

        return suggestions


def main():
    """测试函数"""
    import json
    import sys

    if len(sys.argv) < 2:
        print("使用方法: python resume_scorer.py <匹配分析JSON>")
        return

    with open(sys.argv[1], 'r', encoding='utf-8') as f:
        match_analysis = json.load(f)

    scorer = ResumeScorer()
    result = scorer.score(match_analysis)

    print("=== 简历评分结果 ===")
    print(f"总分: {result['total_score']}")
    print(f"等级: {result['grade']} - {result['description']}")
    print(f"\n各项得分:")
    for key, value in result['details'].items():
        print(f"  {key}: {value['score']}分 - {value['details']}")

    print(f"\n改进建议:")
    for suggestion in scorer.get_improvement_suggestions(match_analysis):
        print(f"  [{suggestion['priority']}] {suggestion['category']}: {suggestion['suggestion']}")


if __name__ == "__main__":
    main()
