from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from .client import LLMClient, reset_llm_client


class LLMConfigView(APIView):
    def get(self, request):
        cfg = settings.LLM_CONFIG.copy()
        cfg.pop('api_key', None)  # 不返回 key
        cfg['configured'] = bool(settings.LLM_CONFIG.get('api_key'))
        return Response(cfg)

    def post(self, request):
        data = request.data
        allowed = ['provider', 'api_key', 'model', 'base_url']
        for key in allowed:
            if key in data:
                settings.LLM_CONFIG[key] = data[key]
        reset_llm_client()
        return Response({'message': 'LLM 配置已更新'})


class LLMTestView(APIView):
    def post(self, request):
        try:
            client = LLMClient()
            result = client.chat([
                {'role': 'user', 'content': '请回复"连接成功"三个字。'}
            ])
            return Response({'success': True, 'response': result, 'info': client.get_info()})
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
