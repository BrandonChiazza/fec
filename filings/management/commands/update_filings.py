import time
from pathlib import Path
from datetime import datetime
from dateutil import parser as dateparser
from decimal import Decimal

import requests

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from filings.models import Candidate


api_key = ""
url = "https://api.open.fec.gov"
endpoint = "/v1/candidates";
headers = {"X-Api-Key": "X7Y0er01szKNRhhs9d59tpHwfsgHvKcCMYwPG3Fz"}

def get_financials(committee_id):
    params = {
        "page": 1,
        "per_page": 50,
        "cycle":2026,
        "sort": "-coverage_end_date",
        "sort_hide_null": False,
        "sort_null_only": False,
        "sort_nulls_last": False
    }
    
    response = requests.get(f"{url}/v1/committee/{committee_id}/reports/", headers=headers, params=params)
    data = response.json()
    if response.status_code != 200:
        print(response.status_code)
    return data

class Command(BaseCommand):
    def handle(self, *args, **opts):
        created = 0
        updated = 0
        total = 0

        candidates = Candidate.objects.filter(total_receipts_period = None)
        print(f"Missing data: {len(candidates)}")
        for candidate in candidates:
            time.sleep(3)
            try:
                financials = get_financials(candidate.committee_id)["results"][0]
                candidate.total_receipts_period = financials.get('total_receipts_period')
                candidate.total_individual_contributions_period = financials.get('total_individual_contributions_period')
                candidate.total_disbursements_period = financials.get('total_disbursements_period')
                candidate.cash_on_hand_end_period = financials.get('cash_on_hand_end_period')
                candidate.total_loans_received_period = financials.get('total_loans_received_period')
                candidate.coverage_start_date = financials.get('coverage_start_date')
                candidate.coverage_end_date = financials.get('coverage_end_date')
                candidate.receipt_date = financials.get('receipt_date')
                candidate.link = f"https://docquery.fec.gov/cgi-bin/forms/{candidate.committee_id}/{financials.get("file_number", '')}/"
                candidate.save()
                updated += 1
            except:
                print("")
            
            print(candidate.total_receipts_period)
            total += 1

            print(f"{updated}/{total} of {len(candidates)} | {candidate.name}")