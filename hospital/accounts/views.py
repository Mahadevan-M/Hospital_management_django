from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from .models import CustomUser, Doctor, Patient
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from .models import Appointment, Prescription
from .models import Patient, Doctor, Appointment, Prescription
from datetime import datetime, timedelta
#register
def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        role = request.POST['role']

        user = CustomUser.objects.create_user(
            username=username,
            password=password,
            role=role
        )

        if role == 'doctor':
            Doctor.objects.create(
                user=user,
                specialization=request.POST.get('specialization', ''),
                available_from='09:00',
                available_to='17:00'
            )

        elif role == 'patient':
            Patient.objects.create(user=user)

        return redirect('login')

    return render(request, 'register.html')


#login
def user_login(request):
    if request.method == 'POST':
        user = authenticate(
            username=request.POST['username'],
            password=request.POST['password']
        )

        if user:
            login(request, user)

            # SUPERUSER SUPPORT
            if user.is_superuser or user.role == 'admin':
                return redirect('admin_dashboard')

            elif user.role == 'doctor':
                return redirect('doctor_dashboard')

            else:
                return redirect('patient_dashboard')

        else:
            return render(request, 'login.html', {'error': 'Invalid credentials'})

    return render(request, 'login.html')
#admin

@login_required
def admin_dashboard(request):
    if not (request.user.role == 'admin' or request.user.is_superuser):
        return redirect('login')

    doctors = Doctor.objects.all()
    patients = Patient.objects.all()

    return render(request, 'admin_dashboard.html', {
        'doctors': doctors,
        'patients': patients
    })

#logout

def user_logout(request):
    logout(request)
    return redirect('login')

#APPROVE DOCTOR
@login_required
def approve_doctor(request, user_id):
    if request.user.is_superuser or request.user.role == 'admin':
        user = CustomUser.objects.get(id=user_id)
        user.is_approved = True
        user.save()

    return redirect('admin_dashboard')
#delete doc
@login_required
def delete_doctor(request, user_id):
    if request.user.is_superuser or request.user.role == 'admin':
        user = CustomUser.objects.get(id=user_id)
        user.delete()

    return redirect('admin_dashboard')


#docdashboard

@login_required
def doctor_dashboard(request):
    if request.user.role != 'doctor':
        return redirect('login')

    doctor = Doctor.objects.get(user=request.user)

    appointments = Appointment.objects.filter(doctor=doctor)

    return render(request, 'doctor_dashboard.html', {
        'appointments': appointments
    })

#APPROVE / REJECT APPOINTMENT

@login_required
def update_appointment(request, id, status):
    appointment = Appointment.objects.get(id=id)
    appointment.status = status
    appointment.save()

    return redirect('doctor_dashboard')

#add prescription

@login_required
def add_prescription(request, appointment_id):
    appointment = Appointment.objects.get(id=appointment_id)

    if request.method == 'POST':
        Prescription.objects.create(
            appointment=appointment,
            description=request.POST['description']
        )
        return redirect('doctor_dashboard')

    return render(request, 'add_prescription.html', {
        'appointment': appointment
    })

#edit prescription

@login_required
def edit_prescription(request, prescription_id):
    prescription = Prescription.objects.get(id=prescription_id)

    if request.method == 'POST':
        prescription.description = request.POST['description']
        prescription.save()
        return redirect('doctor_dashboard')

    return render(request, 'edit_prescription.html', {
        'prescription': prescription
    })

#patient dashboard

@login_required
def patient_dashboard(request):
    if request.user.role != 'patient':
        return redirect('login')

    patient = Patient.objects.get(user=request.user)
    doctors = Doctor.objects.filter(user__is_approved=True)
    appointments = Appointment.objects.filter(patient=patient)

    return render(request, 'patient_dashboard.html', {
        'doctors': doctors,
        'appointments': appointments,
        'patient': patient
    })
#select doc
@login_required
def select_doctor(request):
    patient = Patient.objects.get(user=request.user)

    if request.method == 'POST':
        doctor_id = request.POST['doctor']
        patient.doctor_id = doctor_id
        patient.save()

    return redirect('patient_dashboard')

#book appointment

from django.contrib import messages

@login_required
def book_appointment(request):
    patient = Patient.objects.get(user=request.user)

    #CHECK: doctor selected or not
    if not patient.doctor:
        messages.error(request, "Please select a doctor first!")
        return redirect('patient_dashboard')

    if request.method == 'POST':
        date = request.POST['date']
        time = request.POST['time']

        #CHECK SLOT
        exists = Appointment.objects.filter(
            doctor=patient.doctor,
            date=date,
            time=time
        ).exists()

        if exists:
            messages.error(request, "Slot unavailable! Please choose another time.")
            return redirect('patient_dashboard')

        #CREATE APPOINTMENT
        Appointment.objects.create(
            patient=patient,
            doctor=patient.doctor,
            date=date,
            time=time
        )

        messages.success(request, "Appointment booked successfully!")

    return redirect('patient_dashboard')
#payment

@login_required
def pay_prescription(request, prescription_id):
    prescription = Prescription.objects.get(id=prescription_id)

    if request.method == 'POST':
        prescription.is_paid = True
        prescription.save()
        return redirect('view_prescription', prescription_id=prescription.id)

    return render(request, 'payment.html')

#view prescription
@login_required
def view_prescription(request, prescription_id):
    prescription = Prescription.objects.get(id=prescription_id)

    if not prescription.is_paid:
        return redirect('pay', prescription_id=prescription.id)

    return render(request, 'view_prescription.html', {
        'prescription': prescription
    })
