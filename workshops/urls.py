from django.urls import path
from . import views

urlpatterns = [
    path('', views.workshop_list, name='workshop_list'),
    path('workshop/<int:pk>/', views.workshop_detail, name='workshop_detail'),
    path('create/', views.workshop_create, name='workshop_create'),
    path('edit/<int:pk>/', views.workshop_update, name='workshop_update'),
    path('delete/<int:pk>/', views.workshop_delete, name='workshop_delete'),
]