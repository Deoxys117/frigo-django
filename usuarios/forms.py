from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.password_validation import validate_password
from inventario.forms import EstiloFormMixin
from .models import Usuario


class UsuarioCreateForm(EstiloFormMixin, UserCreationForm):
    class Meta:
        model = Usuario
        fields = [
            'username', 'first_name', 'last_name', 'email',
            'telefono', 'rol', 'is_active', 'password1', 'password2'
        ]
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Ej. jperez'}),
            'first_name': forms.TextInput(attrs={'placeholder': 'Nombres'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Apellidos'}),
            'email': forms.EmailInput(attrs={'placeholder': 'usuario@frigorifico.com'}),
            'telefono': forms.TextInput(attrs={'placeholder': 'Ej. 0991234567'}),
        }
        labels = {
            'is_active': 'Usuario activo (puede iniciar sesión)',
        }

    def clean_telefono(self):
        telefono = (self.cleaned_data.get('telefono') or '').strip()
        if telefono:
            digitos = [c for c in telefono if c.isdigit()]
            if len(digitos) < 7:
                raise forms.ValidationError('Ingresa un teléfono válido (mínimo 7 dígitos).')
        return telefono


class UsuarioUpdateForm(EstiloFormMixin, forms.ModelForm):
    nueva_password = forms.CharField(
        label='Nueva contraseña (opcional)',
        required=False,
        widget=forms.PasswordInput(attrs={'placeholder': 'Déjalo vacío para mantener la actual'}),
        help_text='Llena este campo solo si deseas cambiar la contraseña del usuario.'
    )

    class Meta:
        model = Usuario
        fields = [
            'username', 'first_name', 'last_name', 'email',
            'telefono', 'rol', 'is_active'
        ]
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Ej. jperez'}),
            'first_name': forms.TextInput(attrs={'placeholder': 'Nombres'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Apellidos'}),
            'email': forms.EmailInput(attrs={'placeholder': 'usuario@frigorifico.com'}),
            'telefono': forms.TextInput(attrs={'placeholder': 'Ej. 0991234567'}),
        }
        labels = {
            'is_active': 'Usuario activo (puede iniciar sesión)',
        }

    def clean_telefono(self):
        telefono = (self.cleaned_data.get('telefono') or '').strip()
        if telefono:
            digitos = [c for c in telefono if c.isdigit()]
            if len(digitos) < 7:
                raise forms.ValidationError('Ingresa un teléfono válido (mínimo 7 dígitos).')
        return telefono

    def clean_nueva_password(self):
        password = self.cleaned_data.get('nueva_password')
        if password:
            validate_password(password, self.instance)
        return password

    def save(self, commit=True):
        user = super().save(commit=False)
        nueva_password = self.cleaned_data.get('nueva_password')
        if nueva_password:
            user.set_password(nueva_password)
        if commit:
            user.save()
        return user