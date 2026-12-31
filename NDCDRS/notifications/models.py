from django.db import models


class SentNotification(models.Model):
    class Channel(models.TextChoices):
        EMAIL = 'email', 'Email'
        SMS = 'sms', 'SMS'

    class Status(models.TextChoices):
        SENT = 'sent', 'Sent'
        DEMO = 'demo', 'Demo (not actually sent)'
        FAILED = 'failed', 'Failed'
        SKIPPED = 'skipped', 'Skipped (no address on file)'

    incident = models.ForeignKey('incidents.Incident', on_delete=models.CASCADE, related_name='notifications')
    channel = models.CharField(max_length=10, choices=Channel.choices, default=Channel.EMAIL)
    raci_role = models.CharField(max_length=1, blank=True)
    recipient_name = models.CharField(max_length=200)
    recipient_address = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices)
    demo_mode = models.BooleanField(default=True)
    error = models.TextField(blank=True)
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-sent_at']

    def __str__(self):
        return f'{self.incident.ticket_id} -> {self.recipient_name} ({self.status})'
