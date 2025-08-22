from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from .models import Job, Application, Profile

# This signal is to automatically create a profile for new users
@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        # A simple way to handle profile creation without a form field
        # In a real app, this would be handled via the signup form
        if not hasattr(instance, 'profile'):
            Profile.objects.create(user=instance, role='applicant')


@receiver(post_save, sender=Job)
def notify_new_job(sender, instance, created, **kwargs):
    """
    Sends an email to all registered applicants when a new job is posted.
    """
    if created:
        subject = f"New Job Posted: {instance.title}"
        message = render_to_string('jobs/email/new_job_notification.txt', {'job': instance})
        
        # Get all users who are applicants
        applicants = User.objects.filter(profile__role='applicant')
        recipient_list = [applicant.email for applicant in applicants if applicant.email]
        
        # Send the email
        if recipient_list:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                recipient_list,
                fail_silently=True,
            )

@receiver(post_save, sender=Application)
def notify_new_application(sender, instance, created, **kwargs):
    """
    Sends an email to the employer when a new application is submitted.
    """
    if created:
        subject = f"New Application for {instance.job.title}"
        message = render_to_string('jobs/email/new_application_notification.txt', {'application': instance})
        
        recipient = instance.job.employer.email
        
        if recipient:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [recipient],
                fail_silently=True,
            )