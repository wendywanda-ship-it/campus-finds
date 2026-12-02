
from django.db import models
from django.conf import settings


class ItemReport(models.Model):

    REPORT_TYPES = [
        ('lost', 'Lost Item'),
        ('found', 'Found Item'),
    ]

    STATUS_CHOICES = [
        ('open', 'Open'),
        ('matched', 'Matched'),
        ('resolved', 'Resolved'),
    ]

    CATEGORY_CHOICES = [
        ('electronics', 'Electronics'),
        ('clothing', 'Clothing'),
        ('bags', 'Bags'),
        ('documents', 'Documents'),
        ('accessories', 'Accessories'),
        ('books', 'Books'),
        ('other', 'Other'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='item_reports'
    )

    report_type = models.CharField(
        max_length=10,
        choices=REPORT_TYPES
    )

    item_name = models.CharField(max_length=150)

    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES
    )

    description = models.TextField()

    location = models.CharField(max_length=200)

    date_reported = models.DateTimeField(auto_now_add=True)

    item_date = models.DateField()

    image = models.ImageField(
        upload_to='item_photos/',
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='open'
    )

    def __str__(self):
        return f"{self.report_type.title()}: {self.item_name}"
from django.db import models

# Create your models here.
