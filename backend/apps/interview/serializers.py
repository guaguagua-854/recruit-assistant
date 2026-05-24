from rest_framework import serializers
from .models import InterviewPlan, InterviewQuestion


class InterviewQuestionSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    source_display = serializers.CharField(source='get_source_display', read_only=True)

    class Meta:
        model = InterviewQuestion
        fields = ['id', 'round_name', 'round_order', 'category', 'category_display',
                  'question', 'key_points', 'reference_answer', 'difficulty',
                  'source', 'source_display', 'order_in_round']


class InterviewPlanSerializer(serializers.ModelSerializer):
    questions = InterviewQuestionSerializer(many=True, read_only=True)
    resume_title = serializers.CharField(source='resume.title', read_only=True)
    resume_name = serializers.CharField(source='resume.candidate_name', read_only=True)
    jd_title = serializers.CharField(source='jd.title', read_only=True)
    jd_company = serializers.CharField(source='jd.company', read_only=True)

    class Meta:
        model = InterviewPlan
        fields = ['id', 'resume', 'resume_title', 'resume_name',
                  'jd', 'jd_title', 'jd_company',
                  'company_context', 'crawled_content',
                  'interview_flow', 'status', 'error_message',
                  'questions', 'created_at', 'updated_at']
        read_only_fields = ['crawled_content', 'interview_flow', 'status',
                            'error_message', 'questions', 'created_at', 'updated_at']
