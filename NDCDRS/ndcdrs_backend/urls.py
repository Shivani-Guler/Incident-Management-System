from django.conf import settings
from django.contrib import admin
from django.http import FileResponse
from django.urls import include, path


def frontend(request):
    """Serve the single-page frontend (frontend/index.html) at the site root."""
    return FileResponse(open(settings.BASE_DIR / 'frontend' / 'index.html', 'rb'), content_type='text/html')


urlpatterns = [
    path('', frontend, name='frontend'),
    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls')),
    path('api/raci/', include('raci.urls')),
    path('api/', include('incidents.urls')),
    path('api/', include('notifications.urls')),
]
