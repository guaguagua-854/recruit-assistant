from django.urls import path
from .views import LLMConfigView, LLMTestView

urlpatterns = [
    path("config/", LLMConfigView.as_view(), name="llm-config"),
    path("test/", LLMTestView.as_view(), name="llm-test"),
]
