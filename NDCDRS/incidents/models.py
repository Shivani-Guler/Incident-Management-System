from django.conf import settings
from django.db import models


class Incident(models.Model):
    class Priority(models.TextChoices):
        LOW = 'Low', 'Low'
        MEDIUM = 'Medium', 'Medium'
        HIGH = 'High', 'High'
        CRITICAL = 'Critical', 'Critical'

    class Status(models.TextChoices):
        OPEN = 'Open', 'Open'
        IN_PROGRESS = 'In Progress', 'In Progress'
        RESOLVED = 'Resolved', 'Resolved'
        CLOSED = 'Closed', 'Closed'

    ticket_id = models.CharField(max_length=20, unique=True, editable=False)
    title = models.CharField(max_length=300)
    details = models.TextField(blank=True)
    source = models.ForeignKey('raci.RaciSource', on_delete=models.SET_NULL, null=True, blank=True, related_name='incidents')
    priority = models.CharField(max_length=20, choices=Priority.choices, default=Priority.MEDIUM)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='reported_incidents')
    assigned = models.CharField(max_length=200, blank=True, default='—')
    vendor = models.CharField(max_length=200, blank=True)
    vendor_details = models.CharField(max_length=300, blank=True)
    action_taken = models.TextField(blank=True)
    vendor_rating = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.ticket_id:
            last = Incident.objects.order_by('-id').first()
            next_num = 2457 + ((last.id + 1) if last else 0)
            self.ticket_id = f'INC-{next_num}'
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.ticket_id} — {self.title}'
