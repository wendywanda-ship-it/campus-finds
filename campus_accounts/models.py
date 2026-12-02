from django.conf import settings
from django.db import models


class StudentProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='student_profile',
    )
    student_registration_number = models.CharField(max_length=40, unique=True)
    department = models.CharField(max_length=120)

    def __str__(self):
        return f'{self.user.get_full_name()} ({self.student_registration_number})'

    def save(self, *args, **kwargs):
        self.student_registration_number = self.student_registration_number.strip().casefold()
        super().save(*args, **kwargs)
