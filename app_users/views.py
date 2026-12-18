"""Login and logout for dealers and chat admins."""
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.views import LogoutView
from django.shortcuts import redirect, render
from django.urls import reverse, reverse_lazy
from django.utils.translation import gettext_lazy as _


def get_redirect_url_for_user(user):
    """
    Returns where a user lands after login: dealers go to the admin, chat admins to the chat.

    Example:
        >>> get_redirect_url_for_user(dealer)
        '/ru/admin/'
    """
    if getattr(user, 'is_dealer', False):
        return reverse('admin:index')
    return reverse('chat_list')


def user_login(request):
    """
    Renders the login page and signs the user in on a valid POST.

    Example:
        POST /ru/users/login/ with username and password.
    """
    if request.method == 'POST':
        user = authenticate(request, username=request.POST.get('username'), password=request.POST.get('password'))
        if user is not None:
            login(request, user)
            return redirect(get_redirect_url_for_user(user))
        messages.error(request, _('Неверный email или пароль'))
    return render(request, 'app_users/login.html')


class CustomLogoutView(LogoutView):
    """Logs out and sends staff back to the login page, everyone else to the home page."""

    def dispatch(self, request, *args, **kwargs):
        user = request.user
        if user.is_authenticated and (user.is_staff or user.is_superuser):
            self.next_page = reverse_lazy('login')
        else:
            self.next_page = reverse_lazy('index')
        return super().dispatch(request, *args, **kwargs)
