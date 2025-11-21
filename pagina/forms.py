
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

# --- Formulario de Registro Normal (para usuarios nuevos) ---
class RegistroForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Correo electrónico'})
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 🔸 Elimina los textos de ayuda y agrega clases a los inputs
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Nombre de usuario'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Contraseña'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirmar contraseña'})
        for fieldname in ['username', 'email', 'password1', 'password2']:
            self.fields[fieldname].help_text = None
            
# --- Formulario para el CRUD de Usuarios (solo para admin) ---
class UsuarioForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre de usuario'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Correo electrónico'}),
        
        
        }
      

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Quitar textos de ayuda y mensajes de validación de contraseña
        for fieldname in ['username', 'email', 'password1', 'password2']:
            self.fields[fieldname].help_text = None
            self.fields[fieldname].error_messages = {}
       
# forms.py
from django import forms
from .models import Compra

class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Compra
        fields = [
            'nombre_completo', 'direccion', 'ciudad', 'codigo_postal', 'telefono',
            'metodo_pago', 'numero_tarjeta', 'fecha_vencimiento', 'cvv'
        ]
        widgets = {
            'metodo_pago': forms.Select(choices=[('credito','Tarjeta de crédito'), ('debito','Tarjeta de débito')]),
            'numero_tarjeta': forms.TextInput(attrs={'placeholder':'1234567812345678'}),
            'fecha_vencimiento': forms.TextInput(attrs={'placeholder':'MM/AA'}),
            'cvv': forms.TextInput(attrs={'placeholder':'123'}),
        }
