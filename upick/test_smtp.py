from django.core.mail import send_mail

send_mail(
    subject='Test from Django',
    message='Hello, this is a test email sent via SMTP + Django.',
    from_email='django@exnihil.net',
    recipient_list=['bill@exnihil.net'],
    fail_silently=False,
)
