from django.test import TestCase

# Create your tests here.
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from .models import Workshop, WorkshopRegistration

class WorkshopTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='student', password='StrongPass123!')
        self.owner = User.objects.create_user(username='coordinator', password='StrongPass123!')
        self.workshop = Workshop.objects.create(
            title='AI Systems Lab', speaker_name='Dr. Ada',
            session_date=timezone.localdate() + timedelta(days=7),
            start_time='10:00', end_time='12:00', venue='Innovation Lab',
            seat_limit=2, description='Hands-on AI workshop.',
            category='Artificial Intelligence', created_by=self.owner,
        )

    def test_catalog_is_paginated_at_five(self):
        for i in range(6):
            Workshop.objects.create(
                title=f'Workshop {i}', speaker_name='Speaker',
                session_date=timezone.localdate() + timedelta(days=i + 1),
                start_time='09:00', end_time='10:00', venue='Lab',
                seat_limit=20, description='Description', category='Data Science',
                created_by=self.owner,
            )
        response = self.client.get(reverse('workshop_list'))
        self.assertEqual(len(response.context['page_obj'].object_list), 5)

    def test_duplicate_registration_is_prevented(self):
        self.client.login(username='student', password='StrongPass123!')
        url = reverse('workshop_register', args=[self.workshop.pk])
        self.client.post(url)
        self.client.post(url)
        self.assertEqual(WorkshopRegistration.objects.filter(
            user=self.user, workshop=self.workshop, status='Confirmed'
        ).count(), 1)

    def test_owner_permission_for_edit(self):
        self.client.login(username='student', password='StrongPass123!')
        response = self.client.get(reverse('workshop_update', args=[self.workshop.pk]))
        self.assertRedirects(response, reverse('workshop_detail', args=[self.workshop.pk]))
