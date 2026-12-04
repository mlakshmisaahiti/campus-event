
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.utils import timezone
from django.db import transaction
from django.db.models import Q, Count

from django.contrib.auth.models import User
from .models import Workshop, WorkshopProposal, WorkshopRegistration
from .forms import WorkshopForm, WorkshopProposalForm


def home(request):
    today = timezone.localdate()
    upcoming = Workshop.objects.filter(session_date__gte=today).order_by('session_date', 'start_time')
    context = {
        'featured_workshops': upcoming[:6],
        'upcoming_events': upcoming[:3],
        'total_workshops': Workshop.objects.count(),
        'upcoming_count': upcoming.count(),
        'participant_count': WorkshopRegistration.objects.filter(status='Confirmed').values('user').distinct().count(),
        'speaker_count': Workshop.objects.exclude(speaker_name='').values('speaker_name').distinct().count(),
    }
    return render(request, 'home.html', context)


def workshop_list(request):
    workshops = Workshop.objects.all()
    search = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
    period = request.GET.get('period', '')
    sort = request.GET.get('sort', 'date_asc')
    today = timezone.localdate()

    if search:
        workshops = workshops.filter(Q(title__icontains=search) | Q(speaker_name__icontains=search))
    if category:
        workshops = workshops.filter(category=category)
    if period == 'upcoming':
        workshops = workshops.filter(session_date__gte=today)
    elif period == 'past':
        workshops = workshops.filter(session_date__lt=today)

    if sort == 'date_desc':
        workshops = workshops.order_by('-session_date', '-start_time')
    else:
        workshops = workshops.order_by('session_date', 'start_time')

    paginator = Paginator(workshops, 5)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'workshops/workshop_list.html', {
        'page_obj': page_obj,
        'today': today,
        'categories': Workshop.CATEGORY_CHOICES,
        'search': search,
        'selected_category': category,
        'selected_period': period,
        'selected_sort': sort,
    })


def workshop_detail(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk)
    is_registered = False
    if request.user.is_authenticated:
        is_registered = WorkshopRegistration.objects.filter(
            user=request.user, workshop=workshop, status='Confirmed'
        ).exists()
    return render(request, 'workshops/workshop_detail.html', {
        'workshop': workshop,
        'is_registered': is_registered,
        'available_seats': workshop.available_seats,
    })


@login_required
def workshop_create(request):
    if request.method == 'POST':
        form = WorkshopForm(request.POST)
        if form.is_valid():
            workshop = form.save(commit=False)
            workshop.created_by = request.user
            workshop.save()
            messages.success(request, "Workshop created successfully!")
            return redirect('workshop_list')
    else:
        form = WorkshopForm()

    return render(request, 'workshops/workshop_form.html', {
        'form': form,
        'heading': 'Create a Workshop',
    })


@login_required
def workshop_update(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk)
    if workshop.created_by_id != request.user.id and not request.user.is_staff:
        messages.error(request, 'You do not have permission to edit this workshop.')
        return redirect('workshop_detail', pk=pk)

    if request.method == 'POST':
        form = WorkshopForm(request.POST, instance=workshop)
        if form.is_valid():
            form.save()
            messages.success(request, "Workshop updated successfully!")
            return redirect('workshop_detail', pk=workshop.pk)
    else:
        form = WorkshopForm(instance=workshop)

    return render(request, 'workshops/workshop_form.html', {
        'form': form,
        'heading': 'Update Workshop',
    })


@login_required
def workshop_delete(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk)
    if workshop.created_by_id != request.user.id and not request.user.is_staff:
        messages.error(request, 'You do not have permission to delete this workshop.')
        return redirect('workshop_detail', pk=pk)

    if request.method == 'POST':
        workshop.delete()
        messages.success(request, "Workshop deleted successfully!")
        return redirect('workshop_list')

    return render(request, 'workshops/workshop_confirm_delete.html', {
        'workshop': workshop,
    })


@login_required
def dashboard(request):
    workshops = Workshop.objects.filter(created_by=request.user)
    proposals = WorkshopProposal.objects.filter(submitted_by=request.user)
    registrations = WorkshopRegistration.objects.filter(user=request.user, status='Confirmed').select_related('workshop')
    return render(request, 'dashboard/dashboard.html', {
        'created_count': workshops.count(),
        'proposal_count': proposals.count(),
        'registration_count': registrations.count(),
        'recent_workshops': workshops.order_by('-created_at')[:5],
        'recent_proposals': proposals.order_by('-submitted_at')[:5],
        'registered_workshops': registrations[:5],
    })


@login_required
def proposal_create(request):
    if request.method == 'POST':
        form = WorkshopProposalForm(request.POST)
        if form.is_valid():
            proposal = form.save(commit=False)
            proposal.submitted_by = request.user
            proposal.save()
            messages.success(request, 'Your workshop proposal was submitted successfully!')
            return redirect('proposal_list')
    else:
        form = WorkshopProposalForm()
    return render(request, 'workshops/proposal_form.html', {'form': form})


@login_required
def proposal_list(request):
    if request.user.is_staff:
        proposals = WorkshopProposal.objects.all()
    else:
        proposals = WorkshopProposal.objects.filter(submitted_by=request.user)
    return render(request, 'workshops/proposal_list.html', {'proposals': proposals.order_by('-submitted_at')})


@login_required
def proposal_status(request, pk):
    proposal = get_object_or_404(WorkshopProposal, pk=pk)
    if not request.user.is_staff:
        messages.error(request, 'Only coordinators can manage proposal status.')
        return redirect('proposal_list')
    if request.method == 'POST':
        status = request.POST.get('status')
        if status in ('Approved', 'Rejected', 'Pending'):
            proposal.status = status
            proposal.save(update_fields=['status'])
            messages.success(request, 'Proposal status updated.')
    return redirect('proposal_list')


@login_required
def workshop_register(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk)
    if request.method != 'POST':
        return redirect('workshop_detail', pk=pk)
    if workshop.session_date < timezone.localdate():
        messages.error(request, 'Registration is closed for past workshops.')
        return redirect('workshop_detail', pk=pk)
    with transaction.atomic():
        workshop = Workshop.objects.select_for_update().get(pk=pk)
        if WorkshopRegistration.objects.filter(user=request.user, workshop=workshop, status='Confirmed').exists():
            messages.warning(request, 'You are already registered for this workshop.')
        elif workshop.available_seats <= 0:
            messages.error(request, 'This workshop has reached its seat capacity.')
        else:
            WorkshopRegistration.objects.create(user=request.user, workshop=workshop)
            messages.success(request, 'You are registered successfully!')
    return redirect('workshop_detail', pk=pk)


@login_required
def workshop_cancel_registration(request, pk):
    registration = get_object_or_404(
        WorkshopRegistration, workshop_id=pk, user=request.user, status='Confirmed'
    )
    if request.method == 'POST':
        registration.status = 'Cancelled'
        registration.save(update_fields=['status'])
        messages.success(request, 'Your workshop registration was cancelled.')
    return redirect('dashboard')
