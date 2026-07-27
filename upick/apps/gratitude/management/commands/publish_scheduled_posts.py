from django.core.management.base import BaseCommand
from django.utils import timezone


class Command(BaseCommand):
    help = 'Publish gratitude posts whose scheduled_at time has passed'

    def handle(self, *args, **options):
        from apps.gratitude.models import GratitudePost
        from apps.gratitude import publish_service

        now = timezone.now()
        posts = GratitudePost.objects.filter(status='SCHEDULED', scheduled_at__lte=now)
        count = posts.count()
        if count == 0:
            self.stdout.write('No scheduled posts to publish.')
            return

        self.stdout.write(f'Publishing {count} post(s)...')
        for post in posts:
            results = publish_service.publish(post)
            for platform, (success, msg) in results.items():
                status = 'OK' if success else 'FAILED'
                self.stdout.write(f'  [{status}] Post {post.pk} ({post.title}) → {platform}: {msg[:120]}')
