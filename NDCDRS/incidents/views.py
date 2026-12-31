from rest_framework import permissions, viewsets
from .models import Incident
from .serializers import IncidentSerializer


class IncidentViewSet(viewsets.ModelViewSet):
    queryset = Incident.objects.select_related('source', 'reporter').all()
    serializer_class = IncidentSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'ticket_id'
    lookup_url_kwarg = 'ticket_id'
