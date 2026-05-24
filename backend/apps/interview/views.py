import threading
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import InterviewPlan, InterviewQuestion
from .serializers import InterviewPlanSerializer, InterviewQuestionSerializer


class InterviewPlanViewSet(viewsets.ModelViewSet):
    queryset = InterviewPlan.objects.prefetch_related('questions').select_related('resume', 'jd').all()
    serializer_class = InterviewPlanSerializer
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        from .generator import run_interview_generation
        t = threading.Thread(target=run_interview_generation, args=(instance.id,), daemon=True)
        t.start()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def regenerate(self, request, pk=None):
        instance = self.get_object()
        if instance.status == 'processing':
            return Response({'message': '正在生成中，请稍候'}, status=status.HTTP_400_BAD_REQUEST)
        instance.status = 'pending'
        instance.save()
        from .generator import run_interview_generation
        t = threading.Thread(target=run_interview_generation, args=(instance.id,), daemon=True)
        t.start()
        return Response({'message': '已重新触发生成'})

    @action(detail=True, methods=['get'])
    def questions_by_round(self, request, pk=None):
        instance = self.get_object()
        questions = instance.questions.all()
        rounds = {}
        for q in questions:
            key = q.round_name
            if key not in rounds:
                rounds[key] = {
                    'round_name': q.round_name,
                    'round_order': q.round_order,
                    'questions': [],
                }
            rounds[key]['questions'].append(InterviewQuestionSerializer(q).data)
        result = sorted(rounds.values(), key=lambda x: x['round_order'])
        return Response(result)
