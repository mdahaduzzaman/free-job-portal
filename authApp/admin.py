from django.contrib import admin

# Register your models here.
from authApp.models import (
    CustomUserModel,
    JobSeeker,
    JobRequriter,
    JobPost,
    JobApplication,
    JobFavourite,
)

admin.site.register(CustomUserModel)
admin.site.register(JobSeeker)
admin.site.register(JobRequriter)
admin.site.register(JobPost)
admin.site.register(JobApplication)
admin.site.register(JobFavourite)