from django.contrib import admin
from .models import Cita

# Register your models here.

@admin.register(Cita)
class CitaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'telefono', 'mail', 'fecha', 'hora', 'servicio', 'fecha_creacion')
    list_filter = ('fecha', 'servicio', 'fecha_creacion')
    search_fields = ('nombre', 'telefono', 'mail')
    date_hierarchy = 'fecha'
    readonly_fields = ('fecha_creacion',)
    
    fieldsets = (
        ('Información del Cliente', {
            'fields': ('nombre', 'telefono', 'mail')
        }),
        ('Detalles de la Cita', {
            'fields': ('fecha', 'hora', 'servicio')
        }),
        ('Información Adicional', {
            'fields': ('informacion',)
        }),
        ('Metadatos', {
            'fields': ('fecha_creacion',),
            'classes': ('collapse',)
        }),
    )
