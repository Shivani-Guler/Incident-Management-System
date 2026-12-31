from rest_framework import permissions, viewsets
from .models import SentNotification
from .serializers import SentNotificationSerializer


class SentNotificationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SentNotification.objects.select_related('incident').all()
    serializer_class = SentNotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
