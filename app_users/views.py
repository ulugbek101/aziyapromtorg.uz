from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.views import LogoutView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy, reverse
from django.utils.translation import gettext_lazy as _


def get_redirect_url_for_user(user):
    if getattr(user, 'is_dealer', False):
        return reverse('dealer_cabinet')
    else:
        return reverse('chat_list')


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect(get_redirect_url_for_user(user))
        else:
            messages.error(request, _('Неверный email или пароль'))

    return render(request, 'app_users/login.html')


class CustomLogoutView(LogoutView):
    def dispatch(self, request, *args, **kwargs):
        # Get user info before logout happens
        user = request.user

        if user.is_authenticated and (user.is_staff or user.is_superuser):
            self.next_page = reverse_lazy('login')
        else:
            self.next_page = reverse_lazy('index')

        # Now proceed with the default logout behavior
        return super().dispatch(request, *args, **kwargs)
