from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('workshops/', views.workshop_list, name='workshop_list'),
    path('workshop/<int:pk>/', views.workshop_detail, name='workshop_detail'),
    path('create/', views.workshop_create, name='workshop_create'),
    path('edit/<int:pk>/', views.workshop_update, name='workshop_update'),
    path('delete/<int:pk>/', views.workshop_delete, name='workshop_delete'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('proposal/new/', views.proposal_create, name='proposal_create'),
    path('proposals/', views.proposal_list, name='proposal_list'),
    path('proposal/<int:pk>/status/', views.proposal_status, name='proposal_status'),
    path('workshop/<int:pk>/register/', views.workshop_register, name='workshop_register'),
    path('workshop/<int:pk>/cancel/', views.workshop_cancel_registration, name='workshop_cancel_registration'),
]