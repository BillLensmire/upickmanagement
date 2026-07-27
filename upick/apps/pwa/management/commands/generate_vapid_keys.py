from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Generate VAPID key pair for Web Push notifications'

    def handle(self, *args, **options):
        try:
            from py_vapid import Vapid
        except ImportError:
            try:
                from pywebpush import Vapid
            except ImportError:
                self.stderr.write(self.style.ERROR(
                    'pywebpush is not installed. Run: pip install pywebpush'
                ))
                return

        vapid = Vapid()
        vapid.generate_keys()

        private_key = vapid.private_pem().decode('utf-8').strip()
        public_key = vapid.public_key.public_bytes(
            encoding=__import__('cryptography.hazmat.primitives.serialization', fromlist=['Encoding']).Encoding.PEM,
            format=__import__('cryptography.hazmat.primitives.serialization', fromlist=['PublicFormat']).PublicFormat.SubjectPublicKeyInfo,
        ).decode('utf-8').strip()

        # Also get the raw URL-safe base64 public key for the client
        import base64
        raw_public_key = base64.urlsafe_b64encode(
            vapid.public_key.public_bytes(
                encoding=__import__('cryptography.hazmat.primitives.serialization', fromlist=['Encoding']).Encoding.X962,
                format=__import__('cryptography.hazmat.primitives.serialization', fromlist=['PublicFormat']).PublicFormat.UncompressedPoint,
            )
        ).decode('utf-8').rstrip('=')

        self.stdout.write(self.style.SUCCESS('\n=== VAPID Keys Generated ===\n'))
        self.stdout.write('Add these to your .env file:\n')
        self.stdout.write(f'VAPID_PUBLIC_KEY={raw_public_key}')
        self.stdout.write(f'VAPID_PRIVATE_KEY={private_key}')
        self.stdout.write(f'VAPID_CLAIMS_EMAIL=mailto:your-email@example.com')
        self.stdout.write(self.style.WARNING('\nKeep the private key secret! Never commit it to version control.\n'))
