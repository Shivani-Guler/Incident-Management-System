from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register('sources', views.RaciSourceViewSet, basename='raci-source')
router.register('escalation-contacts', views.EscalationContactViewSet, basename='escalation-contact')
urlpatterns = router.urls
