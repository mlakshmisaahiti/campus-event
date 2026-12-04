from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.utils import timezone


class Workshop(models.Model):
    CATEGORY_CHOICES = [
        ('Artificial Intelligence', 'Artificial Intelligence'),
        ('Web Development', 'Web Development'),
        ('Cybersecurity', 'Cybersecurity'),
        ('Data Science', 'Data Science'),
        ('Cloud Computing', 'Cloud Computing'),
        ('Research & Innovation', 'Research & Innovation'),
    ]

    title = models.CharField(max_length=200)
    speaker_name = models.CharField(max_length=150)
    session_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    venue = models.CharField(max_length=200)
    seat_limit = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    description = models.TextField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='Research & Innovation')

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def status(self):
        today = timezone.localdate()
        if self.session_date < today:
            return 'Past'
        if self.session_date == today:
            return 'Today'
        return 'Upcoming'

    @property
    def registered_count(self):
        return self.registrations.filter(status='Confirmed').count()

    @property
    def available_seats(self):
        return max(0, self.seat_limit - self.registered_count)

    def clean(self):
        errors = {}

        if self.session_date and self.session_date < timezone.localdate():
            errors['session_date'] = "Workshop date cannot be in the past."

        if self.start_time and self.end_time:
            if self.end_time <= self.start_time:
                errors['end_time'] = "End time must be after start time."

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return self.title


class WorkshopProposal(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]

    submitted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='proposals')
    proposed_title = models.CharField(max_length=200)
    proposed_speaker = models.CharField(max_length=150)
    suggested_date = models.DateField()
    suggested_venue = models.CharField(max_length=200)
    category = models.CharField(max_length=50, choices=Workshop.CATEGORY_CHOICES)
    description = models.TextField()
    expected_seats = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    submitted_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        if self.suggested_date and self.suggested_date < timezone.localdate():
            raise ValidationError({'suggested_date': 'Suggested date cannot be in the past.'})

    def __str__(self):
        return self.proposed_title


class WorkshopRegistration(models.Model):
    STATUS_CHOICES = [('Confirmed', 'Confirmed'), ('Cancelled', 'Cancelled')]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='workshop_registrations')
    workshop = models.ForeignKey(Workshop, on_delete=models.CASCADE, related_name='registrations')
    registration_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Confirmed')

    class Meta:
        unique_together = ('user', 'workshop')

    def __str__(self):
        return f'{self.user.username} - {self.workshop.title}'
