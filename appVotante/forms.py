from django import forms
from votos.models import TipoDocumento

class LoginVotanteForm(forms.Form):

    tipo_documento = forms.ModelChoiceField(
        label='Tipo de Documento',
        queryset=TipoDocumento.objects.all(),  # ← trae lo que está en la BD
        empty_label="Seleccione un tipo de documento",
        to_field_name="sigla",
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
    
    fecha_expedicion = forms.DateField(
        label='Fecha de Expedición', 
        widget=forms.DateInput(attrs={ 
            'type': 'date', 
            'class': 'shadow appearance-none border rounded w-full py-3 px-4 text-gray-700 leading-tight focus:outline-none focus:ring-2 focus:ring-green-500' }) )
