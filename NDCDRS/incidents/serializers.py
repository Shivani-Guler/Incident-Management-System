from rest_framework import serializers
from raci.models import RaciSource
from raci.serializers import RaciSourceDetailSerializer
from .models import Incident


class IncidentSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source='ticket_id', read_only=True)
    title = serializers.CharField(required=False, allow_blank=True)
    category = serializers.CharField(source='source.label', read_only=True, default='')
    reporter = serializers.SerializerMethodField()
    date = serializers.DateTimeField(source='created_at', format='%d %b %Y', read_only=True)
    sourceKey = serializers.CharField(source='source.key', read_only=True, default='')
    sourceData = serializers.SerializerMethodField()
    vendorRating = serializers.IntegerField(source='vendor_rating', required=False)
    vendorDetails = serializers.CharField(source='vendor_details', required=False, allow_blank=True)
    actionTaken = serializers.CharField(source='action_taken', required=False, allow_blank=True)
    source_key = serializers.CharField(write_only=True)

    class Meta:
        model = Incident
        fields = ['id', 'title', 'details', 'category', 'priority', 'status', 'reporter',
                  'assigned', 'date', 'sourceKey', 'sourceData', 'vendor', 'vendorDetails',
                  'actionTaken', 'vendorRating', 'source_key']
        read_only_fields = ['status', 'assigned', 'vendor']

    def get_reporter(self, obj):
        return obj.reporter.get_full_name() if obj.reporter else '—'

    def get_sourceData(self, obj):
        if not obj.source:
            return None
        return RaciSourceDetailSerializer(obj.source).data

    def create(self, validated_data):
        source_key = validated_data.pop('source_key')
        try:
            source = RaciSource.objects.get(key=source_key)
        except RaciSource.DoesNotExist:
            raise serializers.ValidationError({'source_key': 'Unknown source.'})

        validated_data['source'] = source
        details = validated_data.get('details', '')
        title = validated_data.get('title') or details
        validated_data['title'] = (title[:50] + '…') if len(title) > 50 else title

        first_r = source.raci_contacts.filter(role='R').first()
        if first_r:
            validated_data['vendor'] = first_r.name

        request = self.context.get('request')
        if request and request.user and request.user.is_authenticated:
            validated_data['reporter'] = request.user

        return super().create(validated_data)
