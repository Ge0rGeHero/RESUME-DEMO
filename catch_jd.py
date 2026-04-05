import os
import json
import time
import random
import re
from playwright.sync_api import Playwright, sync_playwright

def clean_filename(name):
    """过滤掉文件名中不合法的字符"""
    return re.sub(r'[\/:*?"<>|]', '', name).strip()

def run(playwright: Playwright) -> None:
    # 创建存放 JD 数据的文件夹
    output_dir = "jd_data"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 启动 Firefox
    browser = playwright.firefox.launch(headless=False, slow_mo=500)
    context = browser.new_context(storage_state="auth.json")
    page = context.new_page()
    
    # 1. 访问推荐页面
    page.goto("https://www.zhaopin.com/recommend")
    
    # 2. 等待岗位列表加载
    page.wait_for_selector(".joblist-box__item", timeout=10000)
    
    # 3. 获取当前页面所有的岗位链接
    job_cards = page.query_selector_all(".joblist-box__item")
    print(f"检测到 {len(job_cards)} 个岗位，开始抓取...")

    for i, card in enumerate(job_cards):
        try:
            job_link = card.query_selector(".jobinfo__name")
            if not job_link: continue
            
            job_name = job_link.inner_text()
            print(f"[{i+1}/{len(job_cards)}] 正在处理岗位: {job_name}")

            # 4. 点击打开新页面（处理弹窗）
            with page.expect_popup() as popup_info:
                job_link.click()
            detail_page = popup_info.value
            
            # 5. 在详情页抓取完整 JD
            detail_page.wait_for_selector(".summary-planes__title", timeout=5000)
            detail_page.wait_for_selector(".summary-planes__left", timeout=5000)
            detail_page.wait_for_selector(".describtion-card__detail-content", timeout=5000)
            
            # 抓取指定的三个核心数据
            title_data = detail_page.query_selector(".summary-planes__title").inner_text()
            basic_info = detail_page.query_selector(".summary-planes__left").inner_text()
            detail_content = detail_page.query_selector(".describtion-card__detail-content").inner_text()
            
            # 整合为结构化字典
            jd_item = {
                "job_id": i + 1,
                "job_name": job_name.strip(),
                "title_raw": title_data.strip(),
                "basic_info": basic_info.strip(),
                "detail_content": detail_content.strip(),
                "scraped_at": time.strftime("%Y-%m-%d %H:%M:%S")
            }

            # 写入本地 JSON 文件
            safe_title = clean_filename(job_name)
            filename = f"jd_{i+1}_{safe_title}.json"
            filepath = os.path.join(output_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(jd_item, f, ensure_ascii=False, indent=4)
                
            print(f"✅ 已成功保存至: {filepath}")
            
            # 6. 完成后关闭详情页
            detail_page.close()
            
            # 随机等待，模拟真人阅读
            time.sleep(random.uniform(1.5, 3.5))
            
        except Exception as e:
            print(f"❌ 抓取第 {i+1} 个岗位时出错: {e}")
            continue

    context.close()
    browser.close()

if __name__ == "__main__":
    with sync_playwright() as playwright:
        run(playwright)
