import time
from pathlib import Path
from datetime import datetime
from dateutil import parser as dateparser
from decimal import Decimal
from django.db.models import Q, Subquery, OuterRef, Exists
import requests

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from filings.models import Candidate, Committee


api_key = ""
url = "https://api.open.fec.gov"
headers = {"X-Api-Key": f"{api_key}"}

def get_candidate(candidate_id):
    params = {
        "page": 1,
        "per_page": 100,
        "sort": "name",
        "sort_hide_null": False,
        "sort_null_only": False,
        "sort_nulls_last": False,
        "candidate": candidate_id
    }
    
    response = requests.get(f"{url}/v1/candidate/{candidate_id}", headers=headers, params=params)
    data = response.json()
    print(data)
    return data

class Command(BaseCommand):
    def handle(self, *args, **opts):
        created = 0
        updated = 0
        total = 0

        candidates = (
            Candidate.objects
            .filter(name="")
            .filter(committee__filings__isnull=False)
            .filter(committee__filings__raw__report_code="Q3")
            .distinct()
        )   

        print(len(candidates))
            
        for candidate in candidates:
            try:
                data = get_candidate(candidate.id)["results"][0]
                candidate.name = data.get("candidate_name", "error")
                candidate.party_full = data.get("party_full")
                candidate.state = data.get("state")
                candidate.district = data.get("district")
                candidate.save()
                total += 1
            except:
                print("oops")

            print(f"updated: {updated} - created: {created} - total: {total}")
            time.sleep(3)
                