from django import forms
from .models import Workshop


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