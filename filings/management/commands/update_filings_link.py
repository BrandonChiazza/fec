import time
from pathlib import Path
from datetime import datetime
from dateutil import parser as dateparser
from decimal import Decimal

import requests

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from filings.models import Candidate, Filing

class Command(BaseCommand):
    def handle(self, *args, **opts):
        created = 0
        updated = 0
        total = 0
        
        files = Filing.objects.all()
        total = len(files) 
        for file in files:
            file.link = f"https://docquery.fec.gov/cgi-bin/forms/{file.committee_id}/{file.id}/"
            file.save()
            updated += 1
            print(f"{updated} / {total}") 
