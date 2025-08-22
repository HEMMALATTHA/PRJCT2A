from django.contrib import admin

# Register your models here.
from .models import Job, Application, Profile, CompanyProfile

admin.site.register(Job)
admin.site.register(Application)
admin.site.register(Profile)
admin.site.register(CompanyProfile)
