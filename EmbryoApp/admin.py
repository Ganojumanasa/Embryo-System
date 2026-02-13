from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import (
    CustomUser,
    Profile,
    Feedback,
    UserReport,
    ClassificationResult
)

# Optional: Use built-in UserAdmin if extending AbstractUser
from django.contrib.auth.admin import UserAdmin

# Register CustomUser if you're using it as AUTH_USER_MODEL
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    pass

# Register Profile model
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'bio')

# Register Feedback model
@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'submitted_at')
    search_fields = ('name', 'email', 'subject')

# Register UserReport model
@admin.register(UserReport)
class UserReportAdmin(admin.ModelAdmin):
    list_display = ('name', 'age', 'sex', 'email')
    search_fields = ('name', 'email', 'sex')

# Register ClassificationResult model
@admin.register(ClassificationResult)
class ClassificationResultAdmin(admin.ModelAdmin):
    list_display = ('user', 'result', 'timestamp', 'report')
    list_filter = ('result', 'timestamp')
    search_fields = ('user', 'result')
