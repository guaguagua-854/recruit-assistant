from django.db import models
from apps.resume.models import Resume
from apps.jd.models import JobDescription


class InterviewPlan(models.Model):
    STATUS_CHOICES = [
        ("pending", "待生成"),
        ("processing", "生成中"),
        ("done", "已完成"),
        ("error", "生成失败"),
    ]
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name="interview_plans", verbose_name="简历")
    jd = models.ForeignKey(JobDescription, on_delete=models.CASCADE, related_name="interview_plans", verbose_name="岗位JD")
    company_context = models.TextField(blank=True, verbose_name="公司业务背景")
    crawled_content = models.TextField(blank=True, verbose_name="爬取的面经内容")
    interview_flow = models.JSONField(null=True, blank=True, verbose_name="面试流程")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending", verbose_name="状态")
    error_message = models.TextField(blank=True, verbose_name="错误信息")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "interview_plan"
        ordering = ["-created_at"]
        verbose_name = "面试方案"
        verbose_name_plural = "面试方案列表"

    def __str__(self):
        return f"{self.resume.candidate_name} - {self.jd.title} 面试方案"


class InterviewQuestion(models.Model):
    CATEGORY_CHOICES = [
        ("technical", "技术题"),
        ("project", "项目经验"),
        ("behavioral", "行为题"),
        ("hr", "HR问题"),
        ("comprehensive", "综合题"),
    ]
    SOURCE_CHOICES = [
        ("jd", "岗位JD"),
        ("resume", "简历"),
        ("nowcoder", "牛客网"),
        ("xiaohongshu", "小红书"),
        ("web", "网络搜索"),
        ("llm", "AI生成"),
    ]
    plan = models.ForeignKey(InterviewPlan, on_delete=models.CASCADE, related_name="questions", verbose_name="面试方案")
    round_name = models.CharField(max_length=100, verbose_name="面试轮次")
    round_order = models.IntegerField(default=1, verbose_name="轮次顺序")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="technical", verbose_name="题目类型")
    question = models.TextField(verbose_name="面试题目")
    key_points = models.TextField(blank=True, verbose_name="考察要点")
    reference_answer = models.TextField(blank=True, verbose_name="参考答案")
    difficulty = models.IntegerField(default=3, verbose_name="难度(1-5)")
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default="llm", verbose_name="题目来源")
    order_in_round = models.IntegerField(default=1, verbose_name="轮次内顺序")

    class Meta:
        db_table = "interview_question"
        ordering = ["round_order", "order_in_round"]
        verbose_name = "面试题目"
        verbose_name_plural = "面试题目列表"

    def __str__(self):
        return f"[{self.round_name}] {self.question[:50]}"
