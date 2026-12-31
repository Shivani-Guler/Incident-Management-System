from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register('notifications', views.SentNotificationViewSet, basename='notification')
urlpatterns = router.urls
