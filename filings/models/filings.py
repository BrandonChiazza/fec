from django.db import models
from django_extensions.db.models import TimeStampedModel
from .committees import Committee

class Filing(TimeStampedModel):
    id = models.IntegerField(primary_key=True)

    committee = models.ForeignKey(
        Committee, 
        on_delete=models.SET_NULL,
        related_name='filings',
        null=True
    )
    form_type = models.CharField(max_length=16, blank=True, null=True)
    total_receipts_period = models.DecimalField(max_digits=16, decimal_places=2, blank=True, null=True)
    total_individual_contributions_period = models.DecimalField(max_digits=16, decimal_places=2, blank=True, null=True)
    total_disbursements_period = models.DecimalField(max_digits=16, decimal_places=2, blank=True, null=True)
    cash_on_hand_end_period = models.DecimalField(max_digits=16, decimal_places=2, blank=True, null=True)
    total_loans_received_period = models.DecimalField(max_digits=16, decimal_places=2, blank=True, null=True)
    receipt_date = models.DateTimeField(blank=True, null=True)
    coverage_start_date = models.DateTimeField(blank=True, null=True)
    coverage_end_date = models.DateTimeField(blank=True, null=True)
    link = models.CharField(max_length=255, blank=True, null=True)
    
    raw = models.JSONField(null=True)

def __str__(self):
    return f"{self.name} - {self.id}"
