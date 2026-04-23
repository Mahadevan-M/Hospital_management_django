from django.urls import path
from . import views

urlpatterns = [
    path('', views.user_login),
    path('login/', views.user_login, name='login'),
    path('register/', views.register, name='register'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('logout/', views.user_logout, name='logout'),
    path('approve-doctor/<int:user_id>/', views.approve_doctor, name='approve_doctor'),
]