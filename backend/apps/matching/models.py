from django.db import models
from apps.resume.models import Resume
from apps.jd.models import JobDescription


class MatchResult(models.Model):
    STATUS_CHOICES = [
        ("pending", "待评分"),
        ("processing", "评分中"),
        ("done", "已完成"),
        ("error", "评分失败"),
    ]
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name="match_results", verbose_name="简历")
    jd = models.ForeignKey(JobDescription, on_delete=models.CASCADE, related_name="match_results", verbose_name="岗位JD")
    total_score = models.FloatField(null=True, blank=True, verbose_name="总分")
    overall_suggestion = models.TextField(blank=True, verbose_name="综合建议")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending", verbose_name="状态")
    llm_provider = models.CharField(max_length=50, blank=True, verbose_name="使用的LLM")
    error_message = models.TextField(blank=True, verbose_name="错误信息")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "match_result"
        ordering = ["-created_at"]
        verbose_name = "匹配结果"
        verbose_name_plural = "匹配结果列表"

    def __str__(self):
        return f"{self.resume.candidate_name} vs {self.jd.title} - {self.total_score}"


class DimensionScore(models.Model):
    DIMENSION_CHOICES = [
        ("age", "年龄"),
        ("education", "学历"),
        ("major", "专业匹配度"),
        ("work_duration", "工作时长"),
        ("work_experience", "工作经历"),
        ("study_experience", "学习经历"),
        ("project_experience", "项目经历"),
        ("certificates", "证书"),
        ("skills", "技能"),
    ]
    match_result = models.ForeignKey(MatchResult, on_delete=models.CASCADE, related_name="dimensions", verbose_name="匹配结果")
    dimension = models.CharField(max_length=30, choices=DIMENSION_CHOICES, verbose_name="评分维度")
    dimension_label = models.CharField(max_length=50, verbose_name="维度名称")
    score = models.FloatField(verbose_name="分数")
    reason = models.TextField(blank=True, verbose_name="评分原因")
    suggestion = models.TextField(blank=True, verbose_name="优化建议")

    class Meta:
        db_table = "dimension_score"
        verbose_name = "维度评分"
        verbose_name_plural = "维度评分列表"

    def __str__(self):
        return f"{self.dimension_label}: {self.score}"
