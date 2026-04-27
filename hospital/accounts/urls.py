from django.urls import path
from . import views

urlpatterns = [
    path('', views.user_login),
    path('login/', views.user_login, name='login'),
    path('register/', views.register, name='register'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('logout/', views.user_logout, name='logout'),
    path('approve-doctor/<int:user_id>/', views.approve_doctor, name='approve_doctor'),
    path('delete-doctor/<int:user_id>/', views.delete_doctor, name='delete_doctor'),
    path('doctor-dashboard/', views.doctor_dashboard, name='doctor_dashboard'),
    path('update/<int:id>/<str:status>/', views.update_appointment, name='update'),
    path('add-prescription/<int:appointment_id>/', views.add_prescription, name='add_prescription'),
    path('patient-dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path('select-doctor/', views.select_doctor, name='select_doctor'),
    path('book-appointment/', views.book_appointment, name='book_appointment'),
    path('pay/<int:prescription_id>/', views.pay_prescription, name='pay'),
    path('view/<int:prescription_id>/', views.view_prescription, name='view_prescription'),
    path('edit-prescription/<int:prescription_id>/', views.edit_prescription, name='edit_prescription'),
    path('accounts/login/', views.user_login),
]