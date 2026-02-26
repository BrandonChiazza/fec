from django.db import models
from django_extensions.db.models import TimeStampedModel

class Committee(TimeStampedModel):
    id = models.CharField(primary_key=True, max_length=16, blank=True)
    name = models.CharField(max_length=255, blank=True)
    raw = models.JSONField(null=True)

def __str__(self):
    return f"{self.name} - {self.id}"
