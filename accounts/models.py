from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

# -------------------
# Custom User with role
# -------------------
class User(AbstractUser):
    ROLE_CHOICES = (
        ("student", "Student"),
        ("instructor", "Instructor"),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="student")

    def __str__(self):
        return f"{self.username} ({self.role})"


# -------------------
# Student Profile
# -------------------
class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)

    def __str__(self):
        return f"Student: {self.user.username}"


# -------------------
# Instructor Profile
# -------------------
class InstructorProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    expertise = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"Instructor: {self.user.username}"


# -------------------
# Student Progress (example data linked to student)
# -------------------
class StudentProgress(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="progress")
    course_name = models.CharField(max_length=200)
    completed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.student.user.username} - {self.course_name}"


# -------------------
# SIGNALS
# -------------------

# Auto-create profile after user signup
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        if instance.role == "student":
            StudentProfile.objects.create(user=instance)
        elif instance.role == "instructor":
            InstructorProfile.objects.create(user=instance)

# Delete student progress data when StudentProfile is deleted
@receiver(post_delete, sender=StudentProfile)
def delete_student_progress(sender, instance, **kwargs):
    instance.progress.all().delete()
