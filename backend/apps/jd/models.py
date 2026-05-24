from django.db import models


class JobDescription(models.Model):
    title = models.CharField(max_length=200, verbose_name="岗位名称")
    company = models.CharField(max_length=200, blank=True, verbose_name="公司名称")
    department = models.CharField(max_length=100, blank=True, verbose_name="部门")
    location = models.CharField(max_length=100, blank=True, verbose_name="工作地点")
    salary_range = models.CharField(max_length=100, blank=True, verbose_name="薪资范围")
    raw_text = models.TextField(verbose_name="JD原文")
    parsed_json = models.JSONField(null=True, blank=True, verbose_name="解析结果")
    requirements = models.TextField(blank=True, verbose_name="岗位要求摘要")
    notes = models.TextField(blank=True, verbose_name="备注")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "job_description"
        ordering = ["-created_at"]
        verbose_name = "岗位JD"
        verbose_name_plural = "岗位JD列表"

    def __str__(self):
        return f"{self.company} - {self.title}"
