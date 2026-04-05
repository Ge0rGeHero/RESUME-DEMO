import os
from datetime import datetime
from typing import Dict


class ReportGenerator:
    """分析报告生成器"""

    def generate(
        self,
        resume_data: Dict,
        match_analysis: Dict,
        score_result: Dict,
        job_data: Dict,
        suggestions: Dict
    ) -> str:
        """
        生成完整的分析报告

        Args:
            resume_data: 结构化简历数据
            match_analysis: 匹配度分析结果
            score_result: 评分结果
            job_data: 匹配的岗位数据
            suggestions: 优化建议

        Returns:
            Markdown格式的报告文本
        """
        report_parts = []

        # 标题和概览
        report_parts.append(self._generate_header(resume_data, job_data, score_result))

        # 岗位匹配分析
        report_parts.append(self._generate_job_match_section(job_data, score_result))

        # 详细匹配分析
        report_parts.append(self._generate_detailed_analysis(match_analysis))

        # 优化建议
        report_parts.append(self._generate_suggestions_section(suggestions))

        # 评分详情
        report_parts.append(self._generate_score_details(score_result))

        # 简历摘要
        report_parts.append(self._generate_resume_summary(resume_data))

        # 页脚
        report_parts.append(self._generate_footer())

        return "\n\n".join(report_parts)

    def _generate_header(self, resume_data: Dict, job_data: Dict, score_result: Dict) -> str:
        """生成报告头部"""
        name = resume_data.get("personal_info", {}).get("name", "未知")
        job_title = job_data.get("job_title", "未知")
        city = job_data.get("city", "未知")
        score = score_result.get("total_score", 0)
        grade = score_result.get("grade", "N")
        description = score_result.get("description", "")

        return f"""# 简历匹配度分析报告

---

## 📋 分析概览

| 项目 | 内容 |
|------|------|
| **候选人** | {name} |
| **目标岗位** | {job_title} |
| **工作地点** | {city} |
| **总体匹配度** | {score}分 |
| **评级** | **{grade}级** - {description} |
| **生成时间** | {datetime.now().strftime("%Y-%m-%d %H:%M:%S")} |

---

## 🎯 匹配度评分

### 总评

**总分：{score}分（{grade}级）**

{description}
"""

    def _generate_job_match_section(self, job_data: Dict, score_result: Dict) -> str:
        """生成岗位匹配部分"""
        job_title = job_data.get("job_title", "未知")
        city = job_data.get("city", "未知")
        salary = job_data.get("salary", "未知")
        hard_skills = ", ".join(job_data.get("hard_skills", []))
        soft_skills = ", ".join(job_data.get("soft_skills", []))
        experience = job_data.get("experience", "未知")
        education = job_data.get("education", "未知")

        return f"""## 📌 目标岗位信息

- **岗位名称**：{job_title}
- **工作地点**：{city}
- **薪资范围**：{salary}
- **经验要求**：{experience}
- **学历要求**：{education}
- **硬技能要求**：{hard_skills}
- **软技能要求**：{soft_skills}
"""

    def _generate_detailed_analysis(self, match_analysis: Dict) -> str:
        """生成详细分析部分"""
        sections = []

        # 技能匹配
        skills_match = match_analysis.get("skills_match", {})
        sections.append(self._generate_skills_analysis(skills_match))

        # 经验匹配
        exp_match = match_analysis.get("experience_match", {})
        sections.append(self._generate_experience_analysis(exp_match))

        # 学历匹配
        edu_match = match_analysis.get("education_match", {})
        sections.append(self._generate_education_analysis(edu_match))

        # 软技能匹配
        soft_match = match_analysis.get("soft_skills_match", {})
        sections.append(self._generate_soft_skills_analysis(soft_match))

        return "## 🔍 详细匹配分析\n\n" + "\n".join(sections)

    def _generate_skills_analysis(self, skills_match: Dict) -> str:
        """生成技能分析"""
        score = int(skills_match.get("score", 0) * 100)
        matched = skills_match.get("matched_skills", [])
        missing = skills_match.get("missing_skills", [])
        details = skills_match.get("details", "")

        matched_text = ", ".join(matched) if matched else "无"
        missing_text = ", ".join(missing) if missing else "无"

        return f"""### 💻 技能匹配度：{score}分

{details}

**已掌握的技能**：
> {matched_text}

**缺失的技能**：
> {missing_text}
"""

    def _generate_experience_analysis(self, exp_match: Dict) -> str:
        """生成经验分析"""
        score = int(exp_match.get("score", 0) * 100)
        resume_years = exp_match.get("resume_years", 0)
        required_years = exp_match.get("required_years", "未要求")
        details = exp_match.get("details", "")

        return f"""### 💼 工作经验匹配度：{score}分

{details}

- **我的工作经验**：{resume_years} 年
- **岗位要求**：{required_years}
"""

    def _generate_education_analysis(self, edu_match: Dict) -> str:
        """生成学历分析"""
        score = int(edu_match.get("score", 0) * 100)
        resume_degree = edu_match.get("resume_degree", "未知")
        required_degree = edu_match.get("required_degree", "未要求")
        details = edu_match.get("details", "")

        return f"""### 🎓 学历匹配度：{score}分

{details}

- **我的学历**：{resume_degree}
- **岗位要求**：{required_degree}
"""

    def _generate_soft_skills_analysis(self, soft_match: Dict) -> str:
        """生成软技能分析"""
        score = int(soft_match.get("score", 0) * 100)
        matched = soft_match.get("matched", [])
        details = soft_match.get("details", "")

        matched_text = ", ".join(matched) if matched else "无"

        return f"""### 🤝 软技能匹配度：{score}分

{details}

**匹配的软技能**：
> {matched_text}
"""

    def _generate_suggestions_section(self, suggestions: Dict) -> str:
        """生成优化建议部分"""
        skills_suggestions = suggestions.get("skills_suggestions", [])
        experience_opt = suggestions.get("experience_optimization", [])
        project_opt = suggestions.get("project_optimization", [])
        summary_opt = suggestions.get("summary_optimization", "")
        keywords = suggestions.get("keywords_to_add", [])
        overall = suggestions.get("overall_advice", "")

        sections = []

        # 技能建议
        if skills_suggestions:
            skills_section = "### 📚 技能补充建议\n\n"
            for item in skills_suggestions:
                skills_section += f"**{item.get('missing_skill', '')}**\n"
                skills_section += f"- 学习建议：{item.get('learning_suggestion', '')}\n"
                skills_section += f"- 展示方法：{item.get('showcase_method', '')}\n\n"
            sections.append(skills_section)

        # 经验优化
        if experience_opt:
            exp_section = "### ✨ 工作经历优化建议\n\n"
            for item in experience_opt:
                exp_section += f"**{item.get('company', '')} - {item.get('position', '')}**\n"
                exp_section += f"- 优化原因：{item.get('optimization_reason', '')}\n"
                exp_section += f"- 优化后描述（STAR法则）：\n"
                exp_section += f"  {item.get('optimized_desc', '')}\n\n"
            sections.append(exp_section)

        # 项目优化
        if project_opt:
            project_section = "### 🚀 项目经历优化建议\n\n"
            for item in project_opt:
                project_section += f"**{item.get('project_name', '')}**\n"
                project_section += f"- 建议：{item.get('suggestion', '')}\n\n"
            sections.append(project_section)

        # 关键词
        if keywords:
            keywords_section = "### 🔑 建议添加的关键词\n\n"
            keywords_section += ", ".join(keywords) + "\n\n"
            sections.append(keywords_section)

        # 个人简介优化
        if summary_opt:
            summary_section = "### 📝 个人简介优化\n\n"
            summary_section += summary_opt + "\n\n"
            sections.append(summary_section)

        # 综合建议
        if overall:
            overall_section = "### 💡 综合建议\n\n"
            overall_section += overall + "\n\n"
            sections.append(overall_section)

        if not sections:
            return "## ✨ 优化建议\n\n暂无具体优化建议。"

        return "## ✨ 优化建议\n\n" + "\n".join(sections)

    def _generate_score_details(self, score_result: Dict) -> str:
        """生成评分详情"""
        details = score_result.get("details", {})

        sections = []
        for key, value in details.items():
            label_map = {
                "skills_match": "技能匹配",
                "experience_match": "经验匹配",
                "education_match": "学历匹配",
                "soft_skills_match": "软技能匹配"
            }
            label = label_map.get(key, key)
            sections.append(f"- **{label}**：{value['score']}分 - {value['details']}")

        return "## 📊 各项得分详情\n\n" + "\n".join(sections)

    def _generate_resume_summary(self, resume_data: Dict) -> str:
        """生成简历摘要"""
        personal_info = resume_data.get("personal_info", {})
        name = personal_info.get("name", "未知")
        phone = personal_info.get("phone", "未提供")
        email = personal_info.get("email", "未提供")
        location = personal_info.get("location", "未提供")

        education = resume_data.get("education", [])
        edu_text = ", ".join([f"{e.get('school', '')} {e.get('degree', '')}" for e in education if e])

        total_exp = resume_data.get("total_experience_years", 0)

        return f"""## 👤 候选人简历摘要

**个人信息**
- 姓名：{name}
- 电话：{phone}
- 邮箱：{email}
- 所在地：{location}

**教育背景**
> {edu_text if edu_text else '未提供'}

**工作经历**
- 总工作年限：{total_exp} 年

**核心技能**
> {self._format_all_skills(resume_data)}
"""

    def _format_all_skills(self, resume_data: Dict) -> str:
        """格式化所有技能"""
        skills_dict = resume_data.get("skills", {})
        all_skills = []

        for key, value in skills_dict.items():
            if isinstance(value, list) and value:
                all_skills.extend(value)

        return ", ".join(all_skills[:15]) + "..." if len(all_skills) > 15 else ", ".join(all_skills)

    def _generate_footer(self) -> str:
        """生成报告页脚"""
        return f"""---

*本报告由AI简历分析系统生成，仅供参考。请根据实际情况调整简历后使用。*

生成时间：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""

    def save_report(self, report_text: str, output_path: str):
        """
        保存报告到文件

        Args:
            report_text: 报告文本
            output_path: 输出文件路径
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_text)


def main():
    """测试函数"""
    import json
    import sys

    if len(sys.argv) < 6:
        print("使用方法: python report_generator.py <简历JSON> <匹配分析JSON> <评分结果JSON> <岗位JSON> <优化建议JSON>")
        return

    with open(sys.argv[1], 'r', encoding='utf-8') as f:
        resume_data = json.load(f)

    with open(sys.argv[2], 'r', encoding='utf-8') as f:
        match_analysis = json.load(f)

    with open(sys.argv[3], 'r', encoding='utf-8') as f:
        score_result = json.load(f)

    with open(sys.argv[4], 'r', encoding='utf-8') as f:
        job_data = json.load(f)

    with open(sys.argv[5], 'r', encoding='utf-8') as f:
        suggestions = json.load(f)

    generator = ReportGenerator()

    print("正在生成分析报告...")
    report = generator.generate(resume_data, match_analysis, score_result, job_data, suggestions)

    print("\n=== 分析报告 ===")
    print(report)

    # 保存
    output_dir = "results"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(output_dir, f"resume_analysis_{timestamp}.md")
    generator.save_report(report, output_path)
    print(f"\n报告已保存至: {output_path}")


if __name__ == "__main__":
    main()
