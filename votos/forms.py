from django import forms
from .models import TipoDocumento



class LoginForm(forms.Form):
    documento = forms.IntegerField(
        label='Número de Documento',
        widget=forms.NumberInput(attrs={'class': 'shadow appearance-none border rounded w-full py-3 px-4 text-gray-700 leading-tight focus:outline-none focus:ring-2 focus:ring-green-500', 'placeholder': 'Ingresa tu número de documento'}),
    )

    contrasena = forms.CharField(
        label='Contraseña',
        max_length=100,
        widget=forms.PasswordInput(attrs={
            'id': 'id_contrasena',
            'class': 'shadow appearance-none border rounded w-full py-3 px-4 text-gray-700 leading-tight focus:outline-none focus:ring-2 focus:ring-green-500', 
            'placeholder': 'Ingresa tu contraseña'}),
        )
    # remember_me = forms.BooleanField(required=False, label='Recordarme')






class LoginVotanteForm(forms.Form):
    tipo_documento = forms.ModelChoiceField(
        label='Tipo de Documento',
        queryset=TipoDocumento.objects.all(),
        empty_label="Seleccione un tipo de documento",
        to_field_name="sigla",  # Esto devuelve la sigla al limpiar el formulario
        widget=forms.Select(attrs={
            'class': 'shadow appearance-none border rounded w-full py-3 px-4 text-gray-700 leading-tight focus:outline-none focus:ring-2 focus:ring-green-500'
        })
    )

    numero_documento = forms.IntegerField(
        label='Número de Documento',
        widget=forms.NumberInput(attrs={
            'class': 'shadow appearance-none border rounded w-full py-3 px-4 text-gray-700 leading-tight focus:outline-none focus:ring-2 focus:ring-green-500',
            'placeholder': 'Ingresa tu número de documento'
        })
    )
    tipo_documento = forms.ChoiceField(
        label='Tipo de Documento',
        choices=[
            ('CC', 'Cédula de ciudadanía'),
            ('TI', 'Tarjeta de identidad'),
            ('CE', 'Cédula de extranjería'),
        ],
        widget=forms.Select(attrs={
            'class': 'shadow appearance-none border rounded w-full py-3 px-4 text-gray-700 leading-tight focus:outline-none focus:ring-2 focus:ring-green-500'
        })
    )

    numero_documento = forms.IntegerField(
        label='Número de Documento',
        widget=forms.NumberInput(attrs={
            'class': 'shadow appearance-none border rounded w-full py-3 px-4 text-gray-700 leading-tight focus:outline-none focus:ring-2 focus:ring-green-500',
            'placeholder': 'Ingresa tu número de documento'
        })
    )