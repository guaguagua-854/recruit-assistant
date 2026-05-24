from apps.llm.client import get_llm_client
from apps.matching.prompt_templates import INTERVIEW_SYSTEM_PROMPT, INTERVIEW_USER_PROMPT


def run_interview_generation(plan_id: int):
    from apps.interview.models import InterviewPlan, InterviewQuestion
    from apps.interview.crawler import collect_interview_materials

    plan = InterviewPlan.objects.get(id=plan_id)
    plan.status = 'processing'
    plan.save()

    try:
        resume_text = plan.resume.raw_text or '（简历内容为空）'
        jd_text = plan.jd.raw_text or '（JD内容为空）'
        company = plan.jd.company or '目标公司'
        position = plan.jd.title or '目标岗位'

        # 爬取面经
        crawled = collect_interview_materials(company, position)
        plan.crawled_content = crawled
        plan.save()

        client = get_llm_client()
        messages = [
            {'role': 'system', 'content': INTERVIEW_SYSTEM_PROMPT},
            {'role': 'user', 'content': INTERVIEW_USER_PROMPT.format(
                jd_text=jd_text,
                resume_text=resume_text,
                company_context=plan.company_context or f'{company} 是一家知名公司，专注于 {position} 相关业务',
                crawled_content=crawled[:3000] if crawled else '暂无面经数据',
            )},
        ]

        data = client.chat_json(messages, temperature=0.5)

        # 保存面试流程
        plan.interview_flow = data.get('interview_flow', [])
        plan.status = 'done'
        plan.save()

        # 清除旧题目
        InterviewQuestion.objects.filter(plan=plan).delete()

        # 保存题目
        questions = data.get('questions', [])
        CATEGORY_MAP = {
            'technical': 'technical',
            'project': 'project',
            'behavioral': 'behavioral',
            'hr': 'hr',
            'comprehensive': 'comprehensive',
        }
        SOURCE_MAP = {
            'jd': 'jd', 'resume': 'resume', 'nowcoder': 'nowcoder',
            'xiaohongshu': 'xiaohongshu', 'web': 'web', 'llm': 'llm',
        }
        for i, q in enumerate(questions):
            InterviewQuestion.objects.create(
                plan=plan,
                round_name=q.get('round_name', f'第{q.get("round", 1)}轮'),
                round_order=int(q.get('round', 1)),
                category=CATEGORY_MAP.get(q.get('category', 'technical'), 'technical'),
                question=q.get('question', ''),
                key_points=q.get('key_points', ''),
                reference_answer=q.get('reference_answer', ''),
                difficulty=int(q.get('difficulty', 3)),
                source=SOURCE_MAP.get(q.get('source', 'llm'), 'llm'),
                order_in_round=int(q.get('order', i + 1)),
            )

    except Exception as e:
        plan.status = 'error'
        plan.error_message = str(e)
        plan.save()
        raise
