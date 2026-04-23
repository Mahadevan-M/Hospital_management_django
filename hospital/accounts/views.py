from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from .models import CustomUser, Doctor, Patient
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout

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

        # create doctor or patient profile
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

            # CHECK DOCTOR APPROVAL
            if user.role == 'doctor' and not user.is_approved:
                return render(request, 'login.html', {
                    'error': 'Waiting for admin approval'
                })

            login(request, user)

            if user.role == 'admin':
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
    if request.user.role != 'admin':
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
    if request.user.role == 'admin':
        user = CustomUser.objects.get(id=user_id)
        user.is_approved = True
        user.save()

    return redirect('admin_dashboard')