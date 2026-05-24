from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/resumes/', include('apps.resume.urls')),
    path('api/jds/', include('apps.jd.urls')),
    path('api/matching/', include('apps.matching.urls')),
    path('api/interview/', include('apps.interview.urls')),
    path('api/llm/', include('apps.llm.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
