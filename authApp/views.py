from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone

from authApp.models import *


# authentication View start
# Register logic
def SignUpPage(request):
    if request.method == "POST":
        username = request.POST.get("username")
        fullname = request.POST.get("fullname")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        user_type = request.POST.get("usertype")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect("SignUpPage")

        if CustomUserModel.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return redirect("SignUpPage")

        user = CustomUserModel.objects.create_user(
            username=username,
            fullname=fullname,
            email=email,
            password=password,
            phone=phone,
            user_type=user_type,
        )

        # Auto-create profile
        if user.user_type == "Job_Seeker":
            JobSeeker.objects.create(user=user)
        elif user.user_type == "Job_Recruiter":
            JobRequriter.objects.create(user=user)
        return redirect("SignInPage")
    return render(request, "Authentication/SignUpPage.html")


# Login Logic
def SignInPage(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("index")
        else:
            messages.error(request, "User Does not Exist")
            return redirect("index")

    return render(request, "Authentication/SignInPage.html")


# change_password Logic
@login_required
def change_password(request):
    if request.method == "POST":
        current_password = request.POST.get("current_password")
        new_password = request.POST.get("new_password")
        confirm_password = request.POST.get("confirm_password")

        user = request.user
        if not user.check_password(current_password):
            messages.error(request, "Current password is incorrect.")
            return redirect("change_password")

        if new_password != confirm_password:
            messages.error(request, "New passwords do not match.")
            return redirect("change_password")

        user.set_password(new_password)
        user.save()
        messages.success(request, "Password changed successfully.")
        return redirect("dashboard")

    return render(request, "Authentication/change_password.html")


# Logout Logic
def logout_page(request):
    logout(request)
    return redirect("SignInPage")


# Dashboard Views
@login_required
def dashboard(request):
    context = dict()
    today = timezone.now().date()
    if request.user.user_type == "Job_Seeker":
        jobseeker = JobSeeker.objects.get(user=request.user)
        context["jobseeker"] = jobseeker

        jobs_applied = JobApplication.objects.filter(jobseeker=jobseeker).count()
        context["jobs_applied"] = jobs_applied

        total_favourite_jobs = JobFavourite.objects.filter(jobseeker=jobseeker).count()
        context["total_favourite_jobs"] = total_favourite_jobs

        todays_applied_jobs = JobApplication.objects.filter(jobseeker=jobseeker, applied_at__date=today).count()
        context["todays_applied_jobs"] = todays_applied_jobs

        # Get Job Application
        job_applications = JobApplication.objects.filter(jobseeker=jobseeker)
        context["job_applications"] = job_applications
    else:
        recruiter = JobRequriter.objects.get(user=request.user)

        # Get the jobs posted by the recruiter
        jobs_posted = JobPost.objects.filter(recruiter=recruiter).count()
        context["jobs_posted"] = jobs_posted

        # Get the applications received for the jobs posted by the recruiter
        applications_received = JobApplication.objects.filter(
            jobpost__recruiter=recruiter
        ).count()
        context["total_applications_received"] = applications_received

        # Get the applications received for the jobs posted by the recruiter
        todays_received = JobApplication.objects.filter(
            jobpost__recruiter=recruiter, applied_at__date=today
        ).count()
        context["todays_application_received"] = todays_received

        # Get Job Application
        job_applications = JobApplication.objects.filter(jobpost__recruiter=recruiter)
        context["job_applications"] = job_applications

    return render(request, "dashboard/dashboard.html", context=context)


# Job Seeker Profile
@login_required
def profile(request):
    user = request.user

    recruiter = JobRequriter.objects.filter(user=user).first()
    jobseeker = JobSeeker.objects.filter(user=user).first()

    context = {"user": user, "recruiter": recruiter, "jobseeker": jobseeker}
    return render(request, "dashboard/profile.html", context)


@login_required
def edit_profile(request):
    user = request.user

    # Try to get the JobSeeker profile
    try:
        profile = user.jobseeker_profile
    except JobSeeker.DoesNotExist:
        profile = JobSeeker.objects.create(user=user)

    if request.method == "POST":
        user.name = request.POST.get("name")
        user.email = request.POST.get("email")
        user.phone = request.POST.get("phone")
        user.save()

        # Update profile fields
        profile_picture = request.FILES.get("profile_picture")
        if profile_picture:
            profile.profile_picture = profile_picture

        # Optional fields from your form
        profile.designation = request.POST.get("designation", profile.designation)
        profile.education = request.POST.get("education", profile.education)
        profile.location = request.POST.get("location", profile.location)
        profile.skill = request.POST.get("skill", profile.skill)
        profile.language = request.POST.get("language", profile.language)
        profile.job_experience = request.POST.get(
            "work_experience", profile.job_experience
        )

        profile.save()

        messages.success(request, "Profile updated successfully!")
        return redirect("profile")

    context = {
        "user": user,
        "profile": profile,
    }
    return render(request, "dashboard/edit_profile.html", context)


# Job Posting
# def job_post(request):
#     return render(request, "dashboard/job_post.html")


@login_required
def job_post(request):
    if request.method == "POST":
        company = request.POST.get("company")
        title = request.POST.get("title")
        job_type = request.POST.get("job_type")
        salary = request.POST.get("salary")
        location = request.POST.get("location")
        deadline = request.POST.get("deadline")
        job_description = request.POST.get("job_description")

        recruiter = JobRequriter.objects.get(user=request.user)

        JobPost.objects.create(
            recruiter=recruiter,
            company=company,
            title=title,
            job_type=job_type,
            salary=salary,
            location=location,
            deadline=deadline,
            job_description=job_description,
        )
        return redirect("jobs_list")

    return render(request, "dashboard/job_post.html")


# job list
@login_required
def jobs(request):
    recruiter = JobRequriter.objects.get(user=request.user)
    jobs = JobPost.objects.filter(recruiter=recruiter).order_by("-created_at")
    context = {"jobs": jobs}
    return render(request, "dashboard/jobs.html", context)


def contact_us(request):
    return render(request, "dashboard/contact.html")


@login_required
def applied_job(request):
    user = request.user
    jobseeker = JobSeeker.objects.get(user=user)

    applications = JobApplication.objects.filter(jobseeker=jobseeker)

    context = {"applications": applications}
    return render(request, "dashboard/applied_job.html", context)


@login_required
def favourite_job(request):
    user = request.user
    jobseeker = JobSeeker.objects.get(user=user)

    favourites = JobFavourite.objects.filter(jobseeker=jobseeker)

    context = {"favourites": favourites}
    return render(request, "dashboard/favourite_job.html", context)


# Job Requriter
def company_profile(request):
    return render(request, "dashboard/company_profile.html")


# Frontend View
def index(request):
    jobs = JobPost.objects.all().order_by("-created_at")
    context = {"jobs": jobs}
    return render(request, "frontend/index.html", context)


def about(request):
    return render(request, "frontend/about.html")


def job_list(request):
    return render(request, "frontend/job-list.html")


def job_detail(request, id):
    job = JobPost.objects.get(id=id)
    context = {"job": job}
    return render(request, "frontend/job-detail.html", context)


@login_required
def job_apply(request, id):
    job = JobPost.objects.get(id=id)
    user = request.user
    jobseeker = JobSeeker.objects.get(user=user)

    if request.method == "POST":
        portfolio_website = request.POST.get("portfolio_website")
        resume = request.FILES.get("resume")
        cover_letter = request.POST.get("cover_letter")

        # Check if the user has already applied for this job
        if JobApplication.objects.filter(jobseeker=jobseeker, jobpost=job).exists():
            messages.error(request, "You have already applied for this job.")
            return redirect("job_detail", id=id)

        # Create a new job application
        JobApplication.objects.create(
            jobseeker=jobseeker,
            jobpost=job,
            portfolio_website=portfolio_website,
            resume=resume,
            cover_letter=cover_letter,
        )
        messages.success(request, "You have successfully applied for the job.")
        return redirect("applied_job")


@login_required
def job_favourite(request, id):
    job = JobPost.objects.get(id=id)
    user = request.user
    jobseeker = JobSeeker.objects.get(user=user)

    # Check if the user has already favourited this job
    if JobFavourite.objects.filter(jobseeker=jobseeker, jobpost=job).exists():
        messages.error(request, "You have already favourited this job.")
        return redirect("job_detail", id=id)

    # Create a new job favourite
    JobFavourite.objects.create(
        jobseeker=jobseeker,
        jobpost=job,
    )
    messages.success(request, "You have successfully favourited the job.")
    return redirect("favourite_job")    


def contact(request):

    return render(request, "frontend/contact.html")


def category(request):

    return render(request, "frontend/category.html")


def testimonial(request):

    return render(request, "frontend/testimonial.html")


def error_page(request):

    return render(request, "frontend/error_page.html")


def edit_company(request):
    return render(request, "dashboard/edit_company.html")
