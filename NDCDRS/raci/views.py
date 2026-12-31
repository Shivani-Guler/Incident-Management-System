from rest_framework import permissions, viewsets
from .models import EscalationContact, RaciSource
from .serializers import EscalationContactSerializer, RaciSourceDetailSerializer, RaciSourceListSerializer


class RaciSourceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = RaciSource.objects.filter(is_active=True).prefetch_related('scenarios', 'raci_contacts', 'team_members')
    lookup_field = 'key'
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'list':
            return RaciSourceListSerializer
        return RaciSourceDetailSerializer


class EscalationContactViewSet(viewsets.ReadOnlyModelViewSet):
    """Vendor/OEM escalation contacts and NDC-DRS-BLR officer contacts (seeded from escalation_matrix.pdf).
    Supports ?category=Trellix to filter by category."""
    serializer_class = EscalationContactSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = EscalationContact.objects.all()
        category = self.request.query_params.get('category')
        if category:
            qs = qs.filter(category__iexact=category)
        return qs
