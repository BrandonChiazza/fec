import time,csv,json
from pprint import pprint
from pathlib import Path
from datetime import datetime
from dateutil import parser as dateparser
from decimal import Decimal
from django.utils import timezone
from django.db.models import Q, Subquery, OuterRef, Exists
import requests, fecfile

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from filings.models import Filing, Candidate, Committee

def datify(value):
    try:
        naive_dt = dateparser.parse(value)
        aware_dt = timezone.make_aware(naive_dt)
        return aware_dt
    except dateparser.ParserError:
        past_date = timezone.make_aware(datetime(2025,1,1))
        return past_date

def decimalize(value):
    if not value:
        return None
    return Decimal(value)

def retrieve_and_update_file(file):
    filing = fecfile.from_http(file.id)['filing']

    file.total_receipts_period = decimalize(filing.get("col_a_total_receipts_period"))
    file.total_individual_contributions_period =  decimalize(filing.get("col_a_total_individual_contributions"))
    file.total_disbursements_period = decimalize(filing.get("col_a_total_disbursements_period"))
    file.cash_on_hand_end_period = decimalize(filing.get("col_a_cash_on_hand_close_of_period"))
    file.total_loans_received_period = decimalize(filing.get("col_a_total_loans"))
    file.link = f"https://docquery.fec.gov/cgi-bin/forms/{filing.get('committee.id')}/{file.id}/"
    file.raw = json.loads(json.dumps(filing, default=str))

    file.save()

class Command(BaseCommand):
    def handle(self, *args, **opts):
        csv_path = Path("csvs/filings-2025-10-16T00_11_44.csv")
        if not csv_path.exists():
            raise CommandError(f"File not found: {csv_path}")

        created = 0
        updated = 0
        total = 0
        
        committee_ids = Candidate.objects.exclude(committee__isnull=True).values('committee_id').distinct()

        files = Filing.objects.filter(raw__isnull=True)
        
        total = len(files)
        print(total)
        for file in files:
            retrieve_and_update_file(file)
            updated += 1
            print(f"{updated} / {total}")
