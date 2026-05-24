from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import JobDescriptionViewSet

router = DefaultRouter()
router.register(r"", JobDescriptionViewSet, basename="jd")
urlpatterns = router.urls
