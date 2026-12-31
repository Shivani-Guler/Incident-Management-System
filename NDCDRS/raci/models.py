from django.db import models


class RaciSource(models.Model):
    key = models.CharField(max_length=20, unique=True)
    label = models.CharField(max_length=250)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'key']

    def __str__(self):
        return self.label


class RaciScenario(models.Model):
    source = models.ForeignKey(RaciSource, related_name='scenarios', on_delete=models.CASCADE)
    text = models.CharField(max_length=500)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.text


class RaciContact(models.Model):
    class RaciRole(models.TextChoices):
        RESPONSIBLE = 'R', 'Responsible'
        ACCOUNTABLE = 'A', 'Accountable'
        CONSULTED = 'C', 'Consulted'
        INFORMED = 'I', 'Informed'

    source = models.ForeignKey(RaciSource, related_name='raci_contacts', on_delete=models.CASCADE)
    role = models.CharField(max_length=1, choices=RaciRole.choices)
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)

    class Meta:
        ordering = ['role']

    def __str__(self):
        return f'{self.get_role_display()}: {self.name}'


class RaciTeamMember(models.Model):
    source = models.ForeignKey(RaciSource, related_name='team_members', on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.name


class EscalationContact(models.Model):
    """Vendor/OEM support-escalation contacts and NDC-DRS-BLR officer/CPWD
    contacts, sourced from escalation_matrix.pdf. Separate from the internal
    RACI failover matrix (RaciSource/RaciContact above), which covers only
    the B1-B16 CMMS failure scenarios.
    """
    category = models.CharField(
        max_length=120,
        help_text='Vendor or group name, e.g. "Trellix", "FortiNet", "Officers Contacts (NDC-DRS-BLR)"',
    )
    level = models.CharField(max_length=80, blank=True, help_text='e.g. "Level 1", "Escalation-2", blank if N/A')
    name = models.CharField(max_length=200)
    designation = models.CharField(max_length=200, blank=True)
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    notes = models.CharField(max_length=300, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['category', 'order', 'id']

    def __str__(self):
        return f'{self.category} - {self.name}'
