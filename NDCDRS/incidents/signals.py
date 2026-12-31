from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Incident


@receiver(post_save, sender=Incident)
def notify_on_incident_created(sender, instance, created, **kwargs):
    if not created:
        return
    from notifications.services import notify_incident_created
    notify_incident_created(instance)
