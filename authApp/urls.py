from django.urls import path
from authApp.views import *

urlpatterns = [
    path("", index, name="index"),
    path("about/", about, name="about"),
    path("job_list/", job_list, name="job_list"),
    path("job_detail/<int:id>/", job_detail, name="job_detail"),
    path("contact/", contact, name="contact"),
    path("category/", category, name="category"),
    path("testimonial/", testimonial, name="testimonial"),
    path("error_page/", error_page, name="error_page"),
    # Authenticate
    path("SignUpPage/", SignUpPage, name="SignUpPage"),
    path("SignInPage/", SignInPage, name="SignInPage"),
    path("logutPage/", logout_page, name="logout_page"),
    path("change-password/", change_password, name="change_password"),
    # dashboard
    path("dashboard/", dashboard, name="dashboard"),
    path("profile/", profile, name="profile"),
    path("edit_profile/", edit_profile, name="edit_profile"),
    path("job_post/", job_post, name="job_post"),
    path("jobs/", jobs, name="jobs_list"),
    path("contact_us/", contact_us, name="contact_us"),
    path("applied_job/", applied_job, name="applied_job"),
    path("favourite_job/", favourite_job, name="favourite_job"),
    path("company_profile/", company_profile, name="company_profile"),
    path("edit_company/", edit_company, name="edit_company"),
    path("job-apply/<int:id>/", job_apply, name="job_apply"),
    path("job-favourite/<int:id>/", job_favourite, name="job_favourite"),
]
