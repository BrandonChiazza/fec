from django.core.management.base import BaseCommand

from filings.models import Candidate, Committee

class Command(BaseCommand):
    def handle(self, *args, **opts):
        created = 0
        updated = 0
        total = 0

        committees = Committee.objects.filter(raw__designation = 'P')
        for committee in committees:
            candidate_ids = committee.raw.get('candidate_ids')

            for id in candidate_ids:
                _updated = Candidate.objects.filter(id=id).update(id=id, committee=committee)

            if _updated:
                updated += 1
            total += 1
            
            print( f"{updated} / {total}")    
