from rest_framework import serializers
from .models import Resume


class ResumeSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = Resume
        fields = ['id', 'title', 'candidate_name', 'file', 'file_url',
                  'raw_text', 'parsed_json', 'status', 'notes', 'created_at', 'updated_at']
        read_only_fields = ['raw_text', 'parsed_json', 'status', 'created_at', 'updated_at']

    def get_file_url(self, obj):
        request = self.context.get('request')
        if obj.file and request:
            return request.build_absolute_uri(obj.file.url)
        return None
