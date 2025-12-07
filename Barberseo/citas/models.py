from django.db import models
from django.core.validators import RegexValidator

# Create your models here.

class Cita(models.Model):
    """Modelo para gestionar las citas de la peluquería"""
    
    # Opciones para el servicio
    SERVICIOS_CHOICES = [
        ('corte', 'Corte de pelo'),
        ('color', 'Colorimetría'),
        ('tratamiento', 'Tratamiento capilar'),
        ('peinado', 'Peinado'),
        ('completo', 'Servicio completo'),
    ]
    
    nombre = models.CharField(
        max_length=100,
        verbose_name='Nombre completo',
        help_text='Nombre completo del cliente'
    )
    
    telefono = models.CharField(
        max_length=20,
        verbose_name='Teléfono',
        help_text='Número de teléfono de contacto',
        validators=[
            RegexValidator(
                regex=r'^\+?1?\d{9,15}$',
                message="El teléfono debe tener entre 9 y 15 dígitos."
            )
        ]
    )
    
    mail = models.EmailField(
        verbose_name='Email',
        help_text='Dirección de correo electrónico',
        max_length=254
    )
    
    fecha = models.DateField(
        verbose_name='Fecha',
        help_text='Fecha de la cita'
    )
    
    hora = models.TimeField(
        verbose_name='Hora',
        help_text='Hora de la cita'
    )
    
    servicio = models.CharField(
        max_length=20,
        choices=SERVICIOS_CHOICES,
        verbose_name='Servicio',
        help_text='Tipo de servicio solicitado'
    )
    
    informacion = models.TextField(
        verbose_name='Información adicional',
        help_text='Información adicional o comentarios',
        blank=True,
        null=True
    )
    
    fecha_creacion = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de creación',
        help_text='Fecha y hora en que se creó la cita'
    )
    
    class Meta:
        verbose_name = 'Cita'
        verbose_name_plural = 'Citas'
        ordering = ['fecha', 'hora']
        indexes = [
            models.Index(fields=['fecha', 'hora']),
            models.Index(fields=['fecha_creacion']),
        ]
    
    def __str__(self):
        return f"{self.nombre} - {self.fecha} {self.hora} - {self.get_servicio_display()}"
