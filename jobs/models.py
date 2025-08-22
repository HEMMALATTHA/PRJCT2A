from django.db import models

# Create your models here.
from django.contrib.auth.models import User

# User Profile to store roles
class Profile(models.Model):
    ROLES = [
        ('employer', 'Employer'),
        ('applicant', 'Job Seeker'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=10, choices=ROLES)

    def __str__(self):
        return f"{self.user.username}'s Profile"

# Company Profile for employer's company details
class CompanyProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='company_profile')
    company_name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    website = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.company_name

# Job model
class Job(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    company = models.CharField(max_length=255)
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    location = models.CharField(max_length=255)
    employer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posted_jobs')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

# Application model
class Application(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    applicant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    resume = models.FileField(upload_to='resumes/')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    applied_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Application for {self.job.title} by {self.applicant.username}"

#----------------------------------------------------------------------------------------------------

# File: jobs/forms.py
from django import forms
from .models import Job, Application
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profile

class JobSearchForm(forms.Form):
    q = forms.CharField(max_length=100, required=False, label="Search")

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ['title', 'description', 'company', 'salary', 'location']

class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['resume']

    def clean_resume(self):
        resume = self.cleaned_data.get('resume')
        if not resume:
            raise forms.ValidationError("Resume is required.")
        
        # File size validation (e.g., max 5MB)
        if resume.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Resume file size must be no larger than 5MB.")

        # File type validation
        if not resume.name.endswith(('.pdf', '.doc', '.docx')):
            raise forms.ValidationError("Only PDF, DOC, or DOCX files are allowed.")
            
        return resume

class CustomUserCreationForm(UserCreationForm):
    ROLE_CHOICES = [
        ('employer', 'Employer'),
        ('applicant', 'Job Seeker'),
    ]
    role = forms.ChoiceField(choices=ROLE_CHOICES)

    class Meta(UserCreationForm.Meta):
        fields = UserCreationForm.Meta.fields + ('first_name', 'last_name', 'email')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            Profile.objects.create(user=user, role=self.cleaned_data['role'])
        return user