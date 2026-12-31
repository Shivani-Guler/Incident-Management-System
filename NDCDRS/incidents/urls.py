from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register('incidents', views.IncidentViewSet, basename='incident')
urlpatterns = router.urls
