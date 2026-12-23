from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect


class RolRequeridoMixin(LoginRequiredMixin, UserPassesTestMixin):
    roles_permitidos = []

    def test_func(self):
        user = self.request.user
        if user.is_superuser:
            return True
        return user.rol in self.roles_permitidos

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            messages.error(self.request, 'No tienes permisos para acceder a esta sección.')
            return redirect('usuarios:dashboard')
        return super().handle_no_permission()