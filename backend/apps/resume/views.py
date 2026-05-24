import threading
import os
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from .models import Resume
from .serializers import ResumeSerializer


def parse_resume_file(resume_id):
    try:
        resume = Resume.objects.get(id=resume_id)
        file_path = resume.file.path
        ext = os.path.splitext(file_path)[1].lower()
        text = ''

        if ext == '.pdf':
            import pdfplumber
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    t = page.extract_text()
                    if t:
                        text += t + '\n'
        elif ext in ['.doc', '.docx']:
            import docx
            doc = docx.Document(file_path)
            text = '\n'.join([p.text for p in doc.paragraphs if p.text.strip()])

        resume.raw_text = text.strip()
        resume.parsed_json = {'raw_text': text.strip(), 'length': len(text)}
        resume.status = 'parsed'
        resume.save()
    except Exception:
        try:
            resume = Resume.objects.get(id=resume_id)
            resume.status = 'error'
            resume.save()
        except Exception:
            pass


class ResumeViewSet(viewsets.ModelViewSet):
    queryset = Resume.objects.all()
    serializer_class = ResumeSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        t = threading.Thread(target=parse_resume_file, args=(instance.id,), daemon=True)
        t.start()
        return Response(
            self.get_serializer(instance, context={'request': request}).data,
            status=status.HTTP_201_CREATED
        )

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

    @action(detail=True, methods=['post'])
    def reparse(self, request, pk=None):
        instance = self.get_object()
        t = threading.Thread(target=parse_resume_file, args=(instance.id,), daemon=True)
        t.start()
        return Response({'message': '已触发重新解析'})
