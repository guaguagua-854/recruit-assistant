from django.db import models


class Resume(models.Model):
    """简历"""
    STATUS_CHOICES = [
        ('pending', '待解析'),
        ('parsed', '已解析'),
        ('error', '解析失败'),
    ]
    title = models.CharField(max_length=200, verbose_name='简历标题')
    candidate_name = models.CharField(max_length=100, blank=True, verbose_name='候选人姓名')
    file = models.FileField(upload_to='resumes/', verbose_name='简历文件')
    raw_text = models.TextField(blank=True, verbose_name='原始文本')
    parsed_json = models.JSONField(null=True, blank=True, verbose_name='解析结果')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='解析状态')
    notes = models.TextField(blank=True, verbose_name='备注')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'resume'
        ordering = ['-created_at']
        verbose_name = '简历'
        verbose_name_plural = '简历列表'

    def __str__(self):
        return f'{self.candidate_name} - {self.title}'
