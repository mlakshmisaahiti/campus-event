
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.utils import timezone

from .models import Workshop
from .forms import WorkshopForm


def workshop_list(request):
    workshops = Workshop.objects.filter(
        session_date__gte=timezone.localdate()
    ).order_by('session_date', 'start_time')

    paginator = Paginator(workshops, 5)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'workshops/workshop_list.html', {
        'page_obj': page_obj,
'today': timezone.localdate(),
    })


def workshop_detail(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk)
    return render(request, 'workshops/workshop_detail.html', {
        'workshop': workshop,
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

    if request.method == 'POST':
        workshop.delete()
        messages.success(request, "Workshop deleted successfully!")
        return redirect('workshop_list')

    return render(request, 'workshops/workshop_confirm_delete.html', {
        'workshop': workshop,
    })
