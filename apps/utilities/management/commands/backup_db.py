from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Backup database'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Database backup functionality'))