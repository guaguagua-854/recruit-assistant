from rest_framework import serializers
from .models import MatchResult, DimensionScore


class DimensionScoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = DimensionScore
        fields = ['id', 'dimension', 'dimension_label', 'score', 'reason', 'suggestion']


class MatchResultSerializer(serializers.ModelSerializer):
    dimensions = DimensionScoreSerializer(many=True, read_only=True)
    resume_title = serializers.CharField(source='resume.title', read_only=True)
    resume_name = serializers.CharField(source='resume.candidate_name', read_only=True)
    jd_title = serializers.CharField(source='jd.title', read_only=True)
    jd_company = serializers.CharField(source='jd.company', read_only=True)

    class Meta:
        model = MatchResult
        fields = ['id', 'resume', 'resume_title', 'resume_name',
                  'jd', 'jd_title', 'jd_company',
                  'total_score', 'overall_suggestion', 'status',
                  'llm_provider', 'error_message', 'dimensions',
                  'created_at', 'updated_at']
        read_only_fields = ['total_score', 'overall_suggestion', 'status',
                            'llm_provider', 'error_message', 'dimensions',
                            'created_at', 'updated_at']
