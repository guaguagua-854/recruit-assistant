import threading
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import MatchResult, DimensionScore
from .serializers import MatchResultSerializer


class MatchResultViewSet(viewsets.ModelViewSet):
    queryset = MatchResult.objects.prefetch_related('dimensions').select_related('resume', 'jd').all()
    serializer_class = MatchResultSerializer
    http_method_names = ['get', 'post', 'delete', 'head', 'options']

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        # 异步触发打分
        from .scorer import run_matching_score
        t = threading.Thread(target=run_matching_score, args=(instance.id,), daemon=True)
        t.start()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def rescore(self, request, pk=None):
        instance = self.get_object()
        if instance.status == 'processing':
            return Response({'message': '正在评分中，请稍候'}, status=status.HTTP_400_BAD_REQUEST)
        instance.status = 'pending'
        instance.save()
        from .scorer import run_matching_score
        t = threading.Thread(target=run_matching_score, args=(instance.id,), daemon=True)
        t.start()
        return Response({'message': '已重新触发评分'})

    @action(detail=False, methods=['get'])
    def stats(self, request):
        total = MatchResult.objects.count()
        done = MatchResult.objects.filter(status='done').count()
        return Response({'total': total, 'done': done})
