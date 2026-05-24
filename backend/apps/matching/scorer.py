import django
django.setup = lambda: None  # 防止重复 setup

from apps.llm.client import get_llm_client
from apps.matching.prompt_templates import MATCHING_SYSTEM_PROMPT, MATCHING_USER_PROMPT


DIMENSION_WEIGHTS = {
    'skills': 0.25,
    'work_experience': 0.20,
    'project_experience': 0.20,
    'education': 0.10,
    'major': 0.10,
    'work_duration': 0.05,
    'study_experience': 0.05,
    'certificates': 0.03,
    'age': 0.02,
}


def run_matching_score(match_result_id: int):
    from apps.matching.models import MatchResult, DimensionScore

    result = MatchResult.objects.get(id=match_result_id)
    result.status = 'processing'
    result.save()

    try:
        resume_text = result.resume.raw_text or '（简历内容为空）'
        jd_text = result.jd.raw_text or '（JD内容为空）'

        client = get_llm_client()
        result.llm_provider = f"{client.provider}/{client.model}"

        messages = [
            {'role': 'system', 'content': MATCHING_SYSTEM_PROMPT},
            {'role': 'user', 'content': MATCHING_USER_PROMPT.format(
                jd_text=jd_text,
                resume_text=resume_text,
            )},
        ]

        data = client.chat_json(messages, temperature=0.3)

        # 计算加权总分
        dimensions = data.get('dimensions', [])
        weighted_sum = 0.0
        total_weight = 0.0
        for dim in dimensions:
            name = dim.get('name', '')
            score = float(dim.get('score', 0))
            weight = DIMENSION_WEIGHTS.get(name, 0.05)
            weighted_sum += score * weight
            total_weight += weight

        if total_weight > 0:
            total = round(weighted_sum / total_weight * 10) / 10
        else:
            total = data.get('total_score', 0)

        # 清除旧的维度评分
        DimensionScore.objects.filter(match_result=result).delete()

        # 保存各维度
        for dim in dimensions:
            DimensionScore.objects.create(
                match_result=result,
                dimension=dim.get('name', 'skills'),
                dimension_label=dim.get('label', dim.get('name', '')),
                score=float(dim.get('score', 0)),
                reason=dim.get('reason', ''),
                suggestion=dim.get('suggestion', ''),
            )

        result.total_score = total
        result.overall_suggestion = data.get('overall_suggestion', '')
        result.status = 'done'

        # 存储额外信息到 jd 的 parsed_json（临时，可独立字段扩展）
        result.error_message = ''
        result.save()

    except Exception as e:
        result.status = 'error'
        result.error_message = str(e)
        result.save()
        raise
