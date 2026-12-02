from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import get_user_model, authenticate, login as auth_login, logout
from django.template.response import TemplateResponse
from django.contrib import admin
from django.contrib.auth.views import LoginView

from analytics.services.analytics_manager import AnalyticsManager
from notifications.services.utils import generate_login_suggestions_for_user

User = get_user_model()

class CustomLoginView(LoginView):
    template_name = 'login.html'
    
    def get(self, request, *args, **kwargs):
        storage = messages.get_messages(request)
        filtered_messages = []
        
        for message in storage:
            # Only keep authentication-related messages
            if any(keyword in str(message).lower() for keyword in ['login', 'authentication', 'invalid', 'username', 'password']):
                filtered_messages.append(message)
        
        storage.used = True
        
        for msg in filtered_messages:
            messages.add_message(request, msg.level, msg.message, msg.tags)
            
        return super().get(request, *args, **kwargs)

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            auth_login(request, user)

            # Redirect admin users to Django admin interface
            if user.is_superuser:
                return redirect('/admin/')

            # Generate login suggestions with error handling to prevent login failures
            try:
                generate_login_suggestions_for_user(user)
            except Exception as e:
                print(f"Error generating login suggestions: {e}")

            return redirect('users:dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'login.html')

def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']
        phone_num = request.POST['phone_num']
        age = request.POST['age']

        # Validation checks
        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return redirect('users:register')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return redirect('users:register')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
            return redirect('users:register')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            phone_num=phone_num,
            age=age
        )
        messages.success(request, 'Registration successful. Please login.')
        return redirect('users:login')

    return render(request, 'register.html')

@login_required
def dashboard_view(request):
    # Generate comprehensive analytics for the user dashboard
    analytics = AnalyticsManager().generate_user_analytics(request.user)
    return render(request, 'user_dashboard.html', {
        'user': request.user,
        'user_analytics': analytics
    })

@login_required
def logout_view(request):
    logout(request)
    return redirect('users:login')

# Custom admin interface configuration
def custom_admin_index(request):
    return TemplateResponse(request, "admin/index.html", context={})

admin.site.index = custom_admin_index

@staff_member_required
def index_view(request):
    return render(request, 'admin/index.html')

@staff_member_required
def manage_users(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        user_id = request.POST.get('user_id')
        user = get_object_or_404(User, id=user_id)

        # Handle user management actions
        if action == 'edit':
            username = request.POST.get('username')
            email = request.POST.get('email')
            phone_num = request.POST.get('phone_num')
            age = request.POST.get('age')
            user.username = username
            user.email = email
            user.phone_num = phone_num
            user.age = age
            user.save()
        elif action == 'delete':
            user.delete()

        return redirect('users:manage_users')

    search_query = request.GET.get('search', '')
    user_type = request.GET.get('user_type', '')

    users = User.objects.all()
    if search_query:
        users = users.filter(username__icontains=search_query)
    if user_type:
        users = users.filter(groups__name=user_type)

    paginator = Paginator(users, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'admin/manage_users.html', {'users': page_obj})