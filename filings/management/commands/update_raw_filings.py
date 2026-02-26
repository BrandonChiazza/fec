import time,csv
from pprint import pprint
from pathlib import Path
from datetime import datetime
from dateutil import parser as dateparser
from decimal import Decimal
from django.utils import timezone

import requests, fecfile

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from filings.models import Candidate

def datify(value):
    try:
        naive_dt = dateparser.parse(value)
        aware_dt = timezone.make_aware(naive_dt)
        return aware_dt
    except dateparser.ParserError:
        past_date = timezone.make_aware(datetime(2025,1,1))
        return past_date


def retrieve_filing(row):
    filing = fecfile.from_http(row.get("file_number"))['filing']

    updates = {
        'cash_on_hand_end_period': filing["col_a_cash_on_hand_close_of_period"],
        "total_receipts_period": filing["col_a_total_receipts_period"],
        "total_disbursements_period": filing["col_a_total_disbursements_period"],
        "total_individual_contributions_period": filing["col_a_total_individual_contributions"],
        "total_loans_received_period": filing["col_a_total_loans"),
        "coverage_start_date": datify(row.get('coverage_start_date')),
        "coverage_end_date": datify(row.get('coverage_end_date')),
        "receipt_date": datify(row.get('receipt_date')),
        "link": f"https://docquery.fec.gov/cgi-bin/forms/{row.get("committee_id")}/{row.get("file_number")}/"
    }


    return updates

class Command(BaseCommand):
    def handle(self, *args, **opts):
        csv_path = Path("csvs/filings-2025-10-16T00_06_01.csv")
        if not csv_path.exists():
            raise CommandError(f"File not found: {csv_path}")

        created = 0
        updated = 0
        total = 0
        
        with open(csv_path, "r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            for row in reader:
                candidates = Candidate.objects.filter(committee_id = row.get("committee_id"))
                if candidates:
                    filing = retrieve_filing(row)
                    if datify(row.get('receipt_date')) >= candidates.first().receipt_date:
                        candidates.update(**filing)
                        updated += 1
                total += 1
                if total % 100 == 0:
                    print(f"{updated} of {total} updated")
