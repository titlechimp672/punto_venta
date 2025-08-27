from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import Cliente, TipoNegocio, Negocio
import re


class RegistroClienteForm(forms.Form):
    """Formulario para registro de nuevos clientes"""
    
    nombre = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Juan Pérez González'
        })
    )
    
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'tu@correo.com'
        })
    )
    
    telefono = forms.CharField(
        max_length=15,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '55 1234 5678'
        })
    )
    
    rfc = forms.CharField(
        max_length=13,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'XAXX010101000',
            'style': 'text-transform: uppercase;'
        })
    )
    
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '••••••••'
        })
    )
    
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '••••••••'
        })
    )
    
    terminos = forms.BooleanField(
        required=True,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )
    
    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise ValidationError('Ya existe una cuenta con este correo electrónico.')
        return email
    
    def clean_rfc(self):
        rfc = self.cleaned_data.get('rfc', '').upper()
        if rfc and not re.match(r'^[A-Z&Ñ]{3,4}[0-9]{6}[A-Z0-9]{3}$', rfc):
            raise ValidationError('RFC inválido. Formato: XAXX010101000')
        return rfc
    
    def clean_password(self):
        password = self.cleaned_data['password']
        
        # Validaciones de contraseña
        if len(password) < 8:
            raise ValidationError('La contraseña debe tener al menos 8 caracteres.')
        
        if not re.search(r'[A-Z]', password):
            raise ValidationError('La contraseña debe contener al menos una letra mayúscula.')
        
        if not re.search(r'[0-9]', password):
            raise ValidationError('La contraseña debe contener al menos un número.')
        
        return password
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password2 = cleaned_data.get('password2')
        
        if password and password2 and password != password2:
            raise ValidationError('Las contraseñas no coinciden.')
        
        return cleaned_data


class LoginForm(forms.Form):
    """Formulario para login de clientes"""
    
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'tu@correo.com'
        })
    )
    
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': '••••••••'
        })
    )
    
    remember = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )


class CrearNegocioForm(forms.ModelForm):
    """Formulario para crear un nuevo negocio"""
    
    class Meta:
        model = Negocio
        fields = ['nombre', 'tipo_negocio', 'direccion', 'ciudad', 'estado', 'codigo_postal']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Abarrotes San José'
            }),
            'tipo_negocio': forms.Select(attrs={
                'class': 'form-control'
            }),
            'direccion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Calle 123, Colonia Centro'
            }),
            'ciudad': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ciudad de México'
            }),
            'estado': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'CDMX'
            }),
            'codigo_postal': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '12345'
            })
        }
        labels = {
            'nombre': 'Nombre del Negocio',
            'tipo_negocio': 'Tipo de Negocio',
            'direccion': 'Dirección',
            'ciudad': 'Ciudad',
            'estado': 'Estado',
            'codigo_postal': 'Código Postal'
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ordenar tipos de negocio alfabéticamente
        self.fields['tipo_negocio'].queryset = TipoNegocio.objects.all().order_by('nombre')
        self.fields['tipo_negocio'].empty_label = "Selecciona el tipo de negocio"
    
    def clean_nombre(self):
        nombre = self.cleaned_data['nombre']
        if len(nombre) < 3:
            raise ValidationError('El nombre debe tener al menos 3 caracteres.')
        return nombre
    
    def clean_codigo_postal(self):
        codigo_postal = self.cleaned_data['codigo_postal']
        if not re.match(r'^\d{5}$', codigo_postal):
            raise ValidationError('El código postal debe tener 5 dígitos.')
        return codigo_postal