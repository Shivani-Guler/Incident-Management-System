from rest_framework import serializers
from .models import EscalationContact, RaciContact, RaciSource


class EscalationContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = EscalationContact
        fields = ['id', 'category', 'level', 'name', 'designation', 'phone', 'email', 'notes']


class RaciSourceListSerializer(serializers.ModelSerializer):
    class Meta:
        model = RaciSource
        fields = ['key', 'label']


class RaciSourceDetailSerializer(serializers.ModelSerializer):
    scenarios = serializers.SerializerMethodField()
    raci = serializers.SerializerMethodField()

    class Meta:
        model = RaciSource
        fields = ['key', 'label', 'scenarios', 'raci']

    def get_scenarios(self, obj):
        return [s.text for s in obj.scenarios.all()]

    def get_raci(self, obj):
        contacts = {c.role: c for c in obj.raci_contacts.all()}
        if not contacts:
            return None

        def fmt(c):
            if not c:
                return ''
            return f'{c.name} — {c.phone}' if c.phone else c.name

        return {
            'R': fmt(contacts.get(RaciContact.RaciRole.RESPONSIBLE)),
            'A': fmt(contacts.get(RaciContact.RaciRole.ACCOUNTABLE)),
            'C': fmt(contacts.get(RaciContact.RaciRole.CONSULTED)),
            'I': fmt(contacts.get(RaciContact.RaciRole.INFORMED)),
            'team': [(f'{m.name} — {m.phone}' if m.phone else m.name) for m in obj.team_members.all()],
        }
