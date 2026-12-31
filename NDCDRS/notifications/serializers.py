from rest_framework import serializers
from .models import SentNotification


class SentNotificationSerializer(serializers.ModelSerializer):
    incidentId = serializers.CharField(source='incident.ticket_id', read_only=True)

    class Meta:
        model = SentNotification
        fields = ['id', 'incidentId', 'channel', 'raci_role', 'recipient_name',
                  'recipient_address', 'status', 'demo_mode', 'error', 'sent_at']
