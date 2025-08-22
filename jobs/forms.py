from django import forms
from .models import Job, Application
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profile

class JobSearchForm(forms.Form):
    """
    A simple form for searching jobs by title or location.
    It uses a single character field for the search query.
    """
    q = forms.CharField(max_length=100, required=False, label="Search")

class JobForm(forms.ModelForm):
    """
    A ModelForm for the Job model. This form is used by employers
    to post new jobs or update existing ones.
    """
    class Meta:
        model = Job
        fields = ['title', 'description', 'company', 'salary', 'location']

class ApplicationForm(forms.ModelForm):
    """
    A ModelForm for the Application model. This is used by job seekers
    to submit their resume and apply for a job.
    """
    class Meta:
        model = Application
        fields = ['resume']

    def clean_resume(self):
        """
        Custom validation for the resume file.
        Checks for file size (max 5MB) and file type (PDF, DOC, DOCX).
        """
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
    """
    A custom user creation form that extends Django's built-in form
    to include a role selection field for 'employer' or 'applicant'.
    """
    ROLE_CHOICES = [
        ('employer', 'Employer'),
        ('applicant', 'Job Seeker'),
    ]
    role = forms.ChoiceField(choices=ROLE_CHOICES)

    class Meta(UserCreationForm.Meta):
        fields = UserCreationForm.Meta.fields + ('first_name', 'last_name', 'email')

    def save(self, commit=True):
        """
        Overrides the save method to also create a Profile instance
        with the selected role for the new user.
        """
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            Profile.objects.create(user=user, role=self.cleaned_data['role'])
        return user
