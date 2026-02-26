import time,csv,json
from pprint import pprint
from pathlib import Path
from datetime import datetime
from dateutil import parser as dateparser
from decimal import Decimal
from django.utils import timezone

import requests, fecfile

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from filings.models import Filing, Committee


class Command(BaseCommand):
    def handle(self, *args, **opts):
        csv_path = Path("csvs/filings-2025-10-16T00_11_44.csv")
        if not csv_path.exists():
            raise CommandError(f"File not found: {csv_path}")

        created = 0
        updated = 0
        total = 0
        
        filings = Filing.objects.values('committee_id', 'committee_name')
        for filing in filings:
            total += 1
            Committee.objects.update_or_create(committee_id=filing.get('committee_id'), defaults=filing)
            print(total) 

