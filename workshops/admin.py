from django.contrib import admin
from .models import Workshop, WorkshopProposal, WorkshopRegistration

@admin.register(Workshop)
class WorkshopAdmin(admin.ModelAdmin):
    list_display = ('title', 'speaker_name', 'category', 'session_date', 'venue', 'created_by')
    list_filter = ('category', 'session_date')
    search_fields = ('title', 'speaker_name', 'venue')

@admin.register(WorkshopProposal)
class WorkshopProposalAdmin(admin.ModelAdmin):
    list_display = ('proposed_title', 'submitted_by', 'suggested_date', 'status')
    list_filter = ('status', 'category')

@admin.register(WorkshopRegistration)
class WorkshopRegistrationAdmin(admin.ModelAdmin):
    list_display = ('user', 'workshop', 'status', 'registration_date')
    list_filter = ('status',)