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

def datify(value):
    try:
        naive_dt = dateparser.parse(value)
        aware_dt = timezone.make_aware(naive_dt)
        return aware_dt
    except dateparser.ParserError:
        past_date = timezone.make_aware(datetime(2025,1,1))
        return past_date


def retrieve_filing(row):
    file_number = int(row.get('file_number'))

    updates = {
        'committee_id': row.get('committee_id'),
        "receipt_date": datify(row.get('receipt_date')),
        "coverage_start_date": datify(row.get('coverage_start_date')),
        "coverage_end_date": datify(row.get('coverage_end_date')),
        "link": f"https://docquery.fec.gov/cgi-bin/forms/{row.get("committee_id")}/{file_number}/"
    }
    return file_number, updates

class Command(BaseCommand):
    def add_arguments(self, parser):
        parser.add_argument("csv_path", type=str, help="Path to CSV file")

    def handle(self, *args, **opts):
        csv_path = Path(opts["csv_path"])
        if not csv_path.exists():
            raise CommandError(f"File not found: {csv_path}")

        created = 0
        updated = 0
        total = 0
        
        with open(csv_path, "r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            for row in reader:
                file_number, record = retrieve_filing(row)
                if(Committee.objects.filter(id=record.get("committee_id")).exists()):
                    _, is_new = Filing.objects.update_or_create(id=file_number, defaults=record) 
                updated += 1
                total += 1
                if total % 100 == 0:
                    print(f"{updated} of {total} updated: {updated}")
