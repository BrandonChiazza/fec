from django.db import models
from django_extensions.db.models import TimeStampedModel
from .committees import Committee

class Candidate(TimeStampedModel):
    id = models.CharField(primary_key=True, max_length=16)

    committee = models.ForeignKey(
        Committee, 
        on_delete=models.SET_NULL,
        related_name='candidates',
        null=True
    )
    
    name = models.CharField(max_length=255, blank=True)
    district = models.IntegerField(blank=True,null=True)
    state = models.CharField(max_length=8, blank=True, null=True)
    party_full = models.CharField(max_length=64, blank=True, null=True)
    raw = models.JSONField(null=True)

def __str__(self):
    return f"{self.name} - {self.id}"
