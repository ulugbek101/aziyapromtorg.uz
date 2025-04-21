from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy


class CustomLoginView(LoginView):
    template_name = 'app_users/login.html'
    success_url = reverse_lazy('chat_list')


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
