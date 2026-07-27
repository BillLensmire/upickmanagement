from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model

from apps.gratitude.models import MomentCategory, MomentSubCategory

DEFAULT_CATEGORIES = {
    "God's Provision": [
        "Rain", "Harvest", "Food", "Money", "Work", "Health", "Unexpected blessing",
    ],
    "God's Creation": [
        "Sunrise", "Flowers", "Birds", "Apple blossoms", "Butterflies", "Bees", "Clouds", "Stars",
    ],
    "Lessons God is Teaching": [
        "Patience", "Trust", "Waiting", "Faith", "Humility", "Contentment", "Hope",
    ],
    "Family": [
        "Children", "Marriage", "Parents", "Friends", "Church",
    ],
    "Farm Life": [
        "Planting", "Harvest", "Animals", "Wildlife", "Customers", "Volunteer help", "New discoveries",
    ],
    "Scripture Reflections": [
        "One verse", "Short lesson", "Application", "Prayer",
    ],
}


class Command(BaseCommand):
    help = 'Seed default gratitude categories for a user (idempotent).'

    def add_arguments(self, parser):
        parser.add_argument('--user', required=True, help='Username to seed categories for')

    def handle(self, *args, **options):
        User = get_user_model()
        username = options['user']
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            raise CommandError(f'User "{username}" not found.')

        created_buckets = 0
        created_subs = 0
        for bucket_name, subs in DEFAULT_CATEGORIES.items():
            cat, cat_created = MomentCategory.objects.get_or_create(user=user, name=bucket_name)
            if cat_created:
                created_buckets += 1
            for sub_name in subs:
                _, sub_created = MomentSubCategory.objects.get_or_create(category=cat, name=sub_name)
                if sub_created:
                    created_subs += 1

        self.stdout.write(self.style.SUCCESS(
            f'Done. Created {created_buckets} buckets and {created_subs} sub-categories for {username}.'
        ))
