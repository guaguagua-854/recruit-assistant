from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import InterviewPlanViewSet

router = DefaultRouter()
router.register(r"", InterviewPlanViewSet, basename="interview")
urlpatterns = router.urls
