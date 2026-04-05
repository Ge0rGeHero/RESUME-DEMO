import os
import json
import sys
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# 导入各个模块
from pdf_parser import PDFParser
from resume_parser import ResumeParser
from job_matcher import JobMatcher
from match_analyzer import MatchAnalyzer
from job_matcher import JobMatcher
from resume_scorer import ResumeScorer
from optimizer import ResumeOptimizer
from resume_generator import ResumeGenerator
from report_generator import ReportGenerator


class ResumeAnalyzer:
    """简历分析主类"""

    def __init__(self):
        # 初始化各个模块
        print("🚀 初始化简历分析系统...")

        self.pdf_parser = PDFParser()
        self.resume_parser = ResumeParser()
        self.job_matcher = JobMatcher()
        self.match_analyzer = MatchAnalyzer()
        self.resume_scorer = ResumeScorer()
        self.optimizer = ResumeOptimizer()
        self.resume_generator = ResumeGenerator()
        self.report_generator = ReportGenerator()

        print("✅ 系统初始化完成")

    def analyze(self, pdf_path: str, output_dir: str = "results"):
        """
        分析简历

        Args:
            pdf_path: PDF简历文件路径
            output_dir: 输出目录

        Returns:
            分析结果字典
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        print(f"\n{'='*60}")
        print(f"📄 开始分析简历: {pdf_path}")
        print(f"{'='*60}\n")

        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)

        # Step 1: PDF解析
        print("[1/7] 🔍 解析PDF文件...")
        resume_text = self.pdf_parser.extract_text(pdf_path)

        # 保存提取的文本
        text_output_path = os.path.join(output_dir, f"resume_original_{timestamp}.txt")
        self.pdf_parser.save_extracted_text(resume_text, text_output_path)
        print(f"    ✅ 文本已保存至: {text_output_path}")

        # Step 2: 简历结构化
        print("\n[2/7] 🧠 结构化简历数据...")
        resume_data = self.resume_parser.parse(resume_text)

        # 保存结构化数据
        struct_output_path = os.path.join(output_dir, f"resume_structured_{timestamp}.json")
        self.resume_parser.save_structured_data(resume_data, struct_output_path)
        print(f"    ✅ 结构化数据已保存至: {struct_output_path}")

        # Step 3: 匹配岗位检索
        print("\n[3/7] 🔎 检索匹配岗位...")
        matched_jobs = self.job_matcher.search(resume_data, top_k=3)

        if not matched_jobs:
            print("    ❌ 未找到匹配的岗位，分析中止")
            return None

        # 选择最佳匹配
        best_job = matched_jobs[0]
        print(f"    ✅ 找到最佳匹配: {best_job['job_title']} (相似度: {best_job['score']:.4f})")

        # Step 4: 匹配度分析
        print("\n[4/7] 📊 分析匹配度...")
        match_analysis = self.match_analyzer.analyze(resume_data, best_job)
        overall_score = match_analysis['overall_match']['score']
        print(f"    ✅ 总体匹配度: {overall_score:.2%}")

        # Step 5: 简历评分
        print("\n[5/7] ⭐ 生成评分...")
        score_result = self.resume_scorer.score(match_analysis)
        print(f"    ✅ 评分结果: {score_result['total_score']}分 ({score_result['grade']}级) - {score_result['description']}")

        # Step 6: 生成优化建议
        print("\n[6/7] 💡 生成优化建议...")
        suggestions = self.optimizer.generate_suggestions(resume_data, match_analysis, best_job)

        # 保存优化建议
        suggestions_output_path = os.path.join(output_dir, f"optimization_suggestions_{timestamp}.json")
        self.optimizer.save_suggestions(suggestions, suggestions_output_path)
        print(f"    ✅ 优化建议已保存至: {suggestions_output_path}")

        # Step 7: 生成优化版简历
        print("\n[7/7] ✨ 生成优化版简历...")
        optimized_resume = self.resume_generator.generate_optimized_resume(
            resume_data, suggestions, best_job
        )

        # 添加元数据
        metadata = {
            "generated_at": suggestions.get("generated_at", ""),
            "target_job": suggestions.get("target_job", "")
        }
        optimized_resume = self.resume_generator.add_metadata_section(optimized_resume, metadata)

        # 保存优化版简历
        resume_output_path = os.path.join(output_dir, f"resume_optimized_{timestamp}.md")
        self.resume_generator.save_resume(optimized_resume, resume_output_path)
        print(f"    ✅ 优化版简历已保存至: {resume_output_path}")

        # Step 8: 生成分析报告
        print("\n[8/8] 📋 生成分析报告...")
        report = self.report_generator.generate(
            resume_data, match_analysis, score_result, best_job, suggestions
        )

        # 保存报告
        report_output_path = os.path.join(output_dir, f"resume_analysis_{timestamp}.md")
        self.report_generator.save_report(report, report_output_path)
        print(f"    ✅ 分析报告已保存至: {report_output_path}")

        # 返回结果
        result = {
            "resume_data": resume_data,
            "matched_job": best_job,
            "match_analysis": match_analysis,
            "score_result": score_result,
            "suggestions": suggestions,
            "optimized_resume": optimized_resume,
            "report": report,
            "output_files": {
                "original_text": text_output_path,
                "structured_data": struct_output_path,
                "suggestions": suggestions_output_path,
                "optimized_resume": resume_output_path,
                "report": report_output_path
            }
        }

        print(f"\n{'='*60}")
        print("🎉 分析完成！")
        print(f"{'='*60}")
        print(f"\n📊 总评: {score_result['total_score']}分 ({score_result['grade']}级)")
        print(f"💼 目标岗位: {best_job['job_title']}")
        print(f"📍 工作地点: {best_job['city']}")
        print(f"💰 薪资范围: {best_job['salary']}")

        return result


def main():
    """主函数"""
    print("\n" + "="*60)
    print("   📄 简历匹配度分析与优化系统")
    print("="*60 + "\n")

    if len(sys.argv) < 2:
        print("使用方法:")
        print("  python resume_analyzer.py <PDF简历文件路径>")
        print("\n示例:")
        print("  python resume_analyzer.py my_resume.pdf")
        print("  python resume_analyzer.py /path/to/resume.pdf")
        return

    pdf_path = sys.argv[1]

    if not os.path.exists(pdf_path):
        print(f"❌ 错误: 文件不存在 - {pdf_path}")
        return

    try:
        analyzer = ResumeAnalyzer()
        result = analyzer.analyze(pdf_path)

        if result:
            print(f"\n📁 所有结果已保存至: results/ 目录")
            print("\n💡 提示: 查看分析报告以获取详细的匹配分析和优化建议")

    except Exception as e:
        print(f"\n❌ 分析过程中出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
