from rest_framework import viewsets
from .models import JobDescription
from .serializers import JobDescriptionSerializer


class JobDescriptionViewSet(viewsets.ModelViewSet):
    queryset = JobDescription.objects.all()
    serializer_class = JobDescriptionSerializer
