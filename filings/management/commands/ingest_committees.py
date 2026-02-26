import time
from pathlib import Path
from datetime import datetime
from dateutil import parser as dateparser
from decimal import Decimal

import requests

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from filings.models import Candidate, Committee


api_key = ""
url = "https://api.open.fec.gov"
rate_limit = 60 * 60 / 1000 # 1000 requests / minute

def get_committees(page):
    headers = { "X-Api-Key": api_key }

    params = {
        "page": {page},
        "per_page": 100,
        "cycle": 2026,
        "designation": "P",
        "sort": "name",
        "sort_hide_null": False,
        "sort_null_only": False,
        "sort_nulls_last": False
    }
    
    response = requests.get(f"{url}/v1/committees", headers=headers, params=params)

    if response.status_code == 429:
        print(response.json())

    data = response.json()
    return data

class Command(BaseCommand):
    def handle(self, *args, **opts):
        created = 0
        updated = 0
        total = 0

        committees = get_committees(1)
        total_pages = committees["pagination"]["pages"]

        while(committees["pagination"]["page"] <= total_pages):
            for committee in committees["results"]:
                instance, _created = Committee.objects.update_or_create(
                    id = committee.get('committee_id'),
                    defaults = {
                        'name': committee.get('name'),
                        'raw': committee
                    }
                )

                if(_created):
                    created += 1
                else: 
                    updated += 1
                total += 1

                # for candidate_id in committee.get('candidate_ids'):
                #     Candidate.objects.update_or_create(id=candidate_id, defaults={'committee': instance})

            print(f"{created}/{updated}/{total} - page {committees["pagination"]["page"]} of {committees["pagination"]["pages"] + 1}")
            time.sleep(rate_limit)
            committees = get_committees(committees["pagination"]["page"] + 1)