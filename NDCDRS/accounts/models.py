import re

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        DIRECTOR = 'Director', 'Director'
        SHIFT_INCHARGE = 'Shift Incharge', 'Shift Incharge'
        ADMIN = 'Admin', 'Admin'
        USER = 'User', 'User'

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=30, choices=Role.choices, default=Role.USER)
    phone = models.CharField(max_length=20, blank=True)
    color = models.CharField(max_length=10, default='#0052cc')
    department = models.CharField(max_length=100, blank=True, default='IT Operations')
    # Serial number, generated automatically (EMP-0001, EMP-0002, ...). Never typed by hand.
    employee_id = models.CharField(max_length=50, unique=True, blank=True, default='', editable=False)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    @classmethod
    def next_employee_id(cls):
        nums = []
        for eid in cls.objects.filter(employee_id__startswith='EMP-').values_list('employee_id', flat=True):
            m = re.fullmatch(r'EMP-(\d+)', eid)
            if m:
                nums.append(int(m.group(1)))
        return f'EMP-{(max(nums) if nums else 0) + 1:04d}'

    def save(self, *args, **kwargs):
        if not self.employee_id:
            self.employee_id = self.next_employee_id()
        super().save(*args, **kwargs)

    @property
    def avatar(self):
        parts = self.get_full_name().split() or [self.username]
        initials = ''.join(p[0] for p in parts[:2]).upper()
        return initials or 'NA'

    def __str__(self):
        return f'{self.get_full_name() or self.username} ({self.role})'
