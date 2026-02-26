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
rate_limit = 60 * 60 / 1000
url = "https://api.open.fec.gov"
endpoint = "/v1/candidates"
headers = {"X-Api-Key": f"{api_key}"}

def get_candidates(page):
    params = {
        "page": page,
        "per_page": 100,
        "cycle": 2026,
        "office":["H","S"],
        "sort": "name",
        "sort_hide_null": False,
        "sort_null_only": False,
        "sort_nulls_last": False
    }
    
    response = requests.get(f"{url}/v1/candidates", headers=headers, params=params)
    data = response.json()
    return data

class Command(BaseCommand):
    def handle(self, *args, **opts):
        created = 0
        updated = 0
        total = 0

        candidates = get_candidates(1)
        total_pages = candidates["pagination"]["pages"]

        while(candidates["pagination"]["page"] <= total_pages):
            for candidate in candidates["results"]:
                _, _created = Candidate.objects.update_or_create(
                    id = candidate.get('candidate_id'),
                    defaults = {
                        'name': candidate.get('name'),
                        'party_full': candidate.get('party_full'),
                        'state': candidate.get('state'),
                        'district': candidate.get('district_number'),
                        'raw': candidate
                    }
                )

                if _created:
                    created += 1
                else:
                    updated += 1
                total += 1

                print(f"created: {created} | updated: {updated} | total: {total} - {candidates["pagination"]["page"]} of {total_pages} pages")
                
            time.sleep(rate_limit)
            candidates = get_candidates(candidates["pagination"]["page"] + 1)