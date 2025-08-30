from django.contrib.auth.models import AbstractUser
from django.db import models


# Auth Model
class CustomUserModel(AbstractUser):
    USER_TYPES = [
        ('Job_Seeker', 'Job_Seeker'),
        ('Job_Requriter', 'Job_Requriter'),
    ]
    fullname = models.CharField(max_length=100, null=True, blank=True)
    phone = models.CharField(max_length=15, null=True, blank=True)
    user_type = models.CharField(choices=USER_TYPES, max_length=15, null=True, blank=True)
    
    def __str__(self):
        return self.username


# Job Seeker Profile
class JobSeeker(models.Model):
    user = models.OneToOneField(CustomUserModel, on_delete=models.CASCADE, related_name='jobseeker_profile')
    profile_picture = models.ImageField(upload_to="jobseekers/", null=True, blank=True)
    designation = models.CharField(max_length=255, null=True, blank=True)
    education = models.TextField(null=True, blank=True)
    location = models.CharField(max_length=255, null=True, blank=True)
    skill = models.CharField(max_length=255, null=True, blank=True)
    language = models.CharField(max_length=255, null=True, blank=True)
    job_experience = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.user.username


# Job Recruiter Profile
class JobRequriter(models.Model):
    user = models.OneToOneField(CustomUserModel, on_delete=models.CASCADE, related_name='recruiter_profile')
    company_name = models.CharField(max_length=50, null=True, blank=True)
    logo = models.ImageField(upload_to="company_logos/", null=True, blank=True)
    location = models.CharField(max_length=255, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    website = models.CharField(max_length=255, null=True, blank=True)
    branches = models.CharField(max_length=255, null=True, blank=True)
    founded = models.IntegerField(null=True, blank=True)
    specialties = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return self.company_name


# Job Post
class JobPost(models.Model):
    recruiter = models.ForeignKey(JobRequriter, on_delete=models.CASCADE, related_name='job_posts', null=True, blank=True)
    company = models.CharField(max_length=100)
    title = models.CharField(max_length=100)
    job_type = models.CharField(max_length=50)
    salary = models.CharField(max_length=50, null=True, blank=True)
    location = models.CharField(max_length=255)
    deadline = models.DateField()
    job_description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    

class JobApplication(models.Model):
    jobseeker = models.ForeignKey(JobSeeker, on_delete=models.CASCADE, related_name='applications')
    jobpost = models.ForeignKey(JobPost, on_delete=models.CASCADE, related_name='applications')
    portfolio_website = models.URLField(max_length=200, null=True, blank=True)
    resume = models.FileField(upload_to="resumes/", null=True, blank=True)
    cover_letter = models.TextField(null=True, blank=True)
    applied_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.jobseeker.user.username} applied for {self.jobpost.title}"


class JobFavourite(models.Model):
    jobseeker = models.ForeignKey(JobSeeker, on_delete=models.CASCADE, related_name='favourites')
    jobpost = models.ForeignKey(JobPost, on_delete=models.CASCADE, related_name='favourited_by')
    favourited_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.jobseeker.user.username} favourited {self.jobpost.title}"

