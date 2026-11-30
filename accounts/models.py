from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
import os


def validate_profile_image(image):
    allowed_extensions = ['.jpg', '.jpeg', '.png', '.webp']

    extension = os.path.splitext(image.name)[1].lower()

    if extension not in allowed_extensions:
        raise ValidationError("Only JPG, PNG and WEBP images are allowed.")

    if image.size > 2 * 1024 * 1024:
        raise ValidationError("Image size must not exceed 2 MB.")


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_image = models.ImageField(
        upload_to='profile_images/',
        validators=[validate_profile_image],
        blank=True,
        null=True
    )

    def __str__(self):
        return self.user.username