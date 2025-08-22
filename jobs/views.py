from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.contrib import messages
from django.urls import reverse_lazy
from django.db.models import Q
from django.http import HttpResponseForbidden
from .models import Job, Application, Profile
from .forms import JobForm, ApplicationForm, JobSearchForm, CustomUserCreationForm

# Home view
def home(request):
    return render(request, 'home.html')

# Job listing view with pagination and search
class JobListView(ListView):
    model = Job
    template_name = 'jobs/job_list.html'
    context_object_name = 'jobs'
    paginate_by = 5

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get('q')
        if query:
            # Search by job title or location
            queryset = queryset.filter(Q(title__icontains=query) | Q(location__icontains=query))
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = JobSearchForm(self.request.GET)
        return context

# Job detail view
class JobDetailView(DetailView):
    model = Job
    template_name = 'jobs/job_detail.html'
    context_object_name = 'job'

# Job creation view (Employer only)
@method_decorator(login_required, name='dispatch')
class JobCreateView(CreateView):
    model = Job
    form_class = JobForm
    template_name = 'jobs/job_form.html'
    success_url = reverse_lazy('employer_dashboard')

    def form_valid(self, form):
        if self.request.user.profile.role != 'employer':
            messages.error(self.request, 'You do not have permission to post jobs.')
            return redirect('job_list')
        
        form.instance.employer = self.request.user
        messages.success(self.request, 'Job posted successfully!')
        return super().form_valid(form)

# Job update view (Employer only, and only for their own jobs)
@method_decorator(login_required, name='dispatch')
class JobUpdateView(UpdateView):
    model = Job
    form_class = JobForm
    template_name = 'jobs/job_form.html'
    success_url = reverse_lazy('employer_dashboard')

    def get_queryset(self):
        # Ensure the employer can only update their own jobs
        queryset = super().get_queryset()
        return queryset.filter(employer=self.request.user)
    
    def form_valid(self, form):
        messages.success(self.request, 'Job updated successfully!')
        return super().form_valid(form)

# Job deletion view (Employer only, and only for their own jobs)
@method_decorator(login_required, name='dispatch')
class JobDeleteView(DeleteView):
    model = Job
    template_name = 'jobs/job_confirm_delete.html'
    success_url = reverse_lazy('employer_dashboard')
    context_object_name = 'job'

    def get_queryset(self):
        # Ensure the employer can only delete their own jobs
        queryset = super().get_queryset()
        return queryset.filter(employer=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, 'Job deleted successfully!')
        return super().form_valid(form)

# View for an applicant to apply for a job
@login_required
def apply_job(request, pk):
    job = get_object_or_404(Job, pk=pk)
    if request.user.profile.role != 'applicant':
        messages.error(request, 'Only job seekers can apply for jobs.')
        return redirect('job_detail', pk=pk)
    
    if request.method == 'POST':
        form = ApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.applicant = request.user
            application.save()
            messages.success(request, 'Your application has been submitted successfully!')
            return redirect('applicant_dashboard')
        else:
            # Flash message for form validation errors
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"Error in {field}: {error}")
    else:
        form = ApplicationForm()
    
    return render(request, 'jobs/application_form.html', {'form': form, 'job': job})

# Employer's dashboard
@login_required
def employer_dashboard(request):
    if request.user.profile.role != 'employer':
        return HttpResponseForbidden()
    
    posted_jobs = Job.objects.filter(employer=request.user)
    context = {'posted_jobs': posted_jobs}
    return render(request, 'jobs/employer_dashboard.html', context)

# Applicant's dashboard
@login_required
def applicant_dashboard(request):
    if request.user.profile.role != 'applicant':
        return HttpResponseForbidden()
    
    applications = Application.objects.filter(applicant=request.user).select_related('job')
    context = {'applications': applications}
    return render(request, 'jobs/applicant_dashboard.html', context)

# Signup View
def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Account created successfully! You can now log in.')
            return redirect('login')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"Error in {field}: {error}")
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})