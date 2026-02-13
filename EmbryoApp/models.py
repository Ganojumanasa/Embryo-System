from django.db import models

# Create your models here.
'''from django.contrib.auth.models import AbstractUser
from django.db import models
from django.contrib.auth.models import User
# If you're using a custom user model (optional):
from django.contrib.auth.models import AbstractUser, Group, Permission

class CustomUser(AbstractUser):
    groups = models.ManyToManyField(
        Group,
        related_name='customuser_set',
        blank=True
    )
    user_permissions = models.ManyToManyField(
        Permission,
        related_name='customuser_permissions_set',
        blank=True
    )


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField()
    # add other fields as required

from django.db import models

class Feedback(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.subject}"

from django.db import models

from django.db import models

class ClassificationResult(models.Model):
    user_name = models.CharField(max_length=100)
    message = models.TextField()
    result = models.CharField(max_length=100)
    uploaded_file = models.FileField(upload_to='uploads/')
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user_name} - {self.result} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"
from django.db import models

class UserReport(models.Model):
    name = models.CharField(max_length=100)
    age = models.PositiveIntegerField()
    sex = models.CharField(max_length=10)
    address = models.TextField()
    email = models.EmailField()

    def __str__(self):
        return self.name

class ClassificationResult(models.Model):
    user = models.CharField(max_length=100)  # Logged-in username
    image = models.FileField(upload_to='uploads/')
    result = models.CharField(max_length=100)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    report = models.ForeignKey(UserReport, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.user} - {self.result}"'''
        
from django.db import models
from django.contrib.auth.models import AbstractUser, Group, Permission, User

# ✅ Optional: Custom user model
class CustomUser(AbstractUser):
    groups = models.ManyToManyField(
        Group,
        related_name='customuser_set',
        blank=True
    )
    user_permissions = models.ManyToManyField(
        Permission,
        related_name='customuser_permissions_set',
        blank=True
    )

# ✅ User profile for additional fields
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField()

    def __str__(self):
        return self.user.username

# ✅ Feedback form data
class Feedback(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.subject}"

# ✅ UserReport: Optional user details if user selects "Yes"
class UserReport(models.Model):
    name = models.CharField(max_length=100)
    age = models.PositiveIntegerField()
    sex = models.CharField(max_length=10)
    address = models.TextField()
    email = models.EmailField()

    def __str__(self):
        return self.name

# ✅ ClassificationResult linked to UserReport
class ClassificationResult(models.Model):
    user = models.CharField(max_length=100)  # Logged-in username
    image = models.FileField(upload_to='uploads/')
    result = models.CharField(max_length=100)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    report = models.ForeignKey(UserReport, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.user} - {self.result}"

