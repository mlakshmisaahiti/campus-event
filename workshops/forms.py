from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Workshop, WorkshopProposal


class WorkshopForm(forms.ModelForm):
    class Meta:
        model = Workshop
        fields = [
            'title',
            'speaker_name',
            'session_date',
            'start_time',
            'end_time',
            'venue',
            'seat_limit',
            'category',
            'description',
        ]

        widgets = {
            'session_date': forms.DateInput(attrs={'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def clean_seat_limit(self):
        seats = self.cleaned_data['seat_limit']
        if seats <= 0:
            raise forms.ValidationError("Seat limit must be positive.")
        return seats

    def clean(self):
        cleaned = super().clean()
        date = cleaned.get('session_date')
        if date and date < timezone.localdate():
            self.add_error('session_date', 'Workshop date cannot be in the past.')
        start = cleaned.get('start_time')
        end = cleaned.get('end_time')
        if start and end and end <= start:
            self.add_error('end_time', 'End time must be after start time.')
        return cleaned


class WorkshopProposalForm(forms.ModelForm):
    class Meta:
        model = WorkshopProposal
        fields = ['proposed_title', 'proposed_speaker', 'suggested_date', 'suggested_venue',
                  'category', 'description', 'expected_seats']
        widgets = {
            'suggested_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 5}),
        }

    def clean_suggested_date(self):
        date = self.cleaned_data['suggested_date']
        if date < timezone.localdate():
            raise ValidationError('Suggested date cannot be in the past.')
        return date

    def clean_expected_seats(self):
        seats = self.cleaned_data['expected_seats']
        if seats <= 0:
            raise ValidationError('Expected seat capacity must be positive.')
        return seats