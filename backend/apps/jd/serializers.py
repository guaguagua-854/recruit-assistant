from rest_framework import serializers
from .models import JobDescription


class JobDescriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobDescription
        fields = ['id', 'title', 'company', 'department', 'location', 'salary_range',
                  'raw_text', 'parsed_json', 'requirements', 'notes', 'created_at', 'updated_at']
        read_only_fields = ['parsed_json', 'created_at', 'updated_at']
