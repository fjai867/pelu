from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import Cita
from datetime import datetime, date
from django.utils import timezone

# Create your views here.

# Vista para la página de Inicio
def home(request):
    return render(request, 'home.html')

# Vista para la página de Muestras
def muestras(request):
    return render(request, 'muestras.html')

# Vista para la página de Cita
def cita(request):
    # Obtener todas las citas futuras o del día actual
    hoy = date.today()
    citas_ocupadas = Cita.objects.filter(fecha__gte=hoy).order_by('fecha', 'hora')
    
    # Crear diccionario con fechas y horas ocupadas
    # Formato: {'YYYY-MM-DD': ['HH:MM', 'HH:MM', ...]}
    occupied_slots = {}
    for cita_obj in citas_ocupadas:
        fecha_str = cita_obj.fecha.strftime('%Y-%m-%d')
        hora_str = cita_obj.hora.strftime('%H:%M')
        
        if fecha_str not in occupied_slots:
            occupied_slots[fecha_str] = []
        occupied_slots[fecha_str].append(hora_str)
    
    if request.method == 'POST':
        try:
            # Obtener los datos del formulario
            nombre = request.POST.get('nombre')
            telefono = request.POST.get('telefono')
            mail = request.POST.get('mail')
            fecha_str = request.POST.get('fecha')
            hora_str = request.POST.get('hora')
            servicio = request.POST.get('servicio')
            informacion = request.POST.get('informacion', '').strip()
            
            # Validar que todos los campos requeridos estén presentes
            if not all([nombre, telefono, mail, fecha_str, hora_str, servicio]):
                messages.error(request, 'Por favor, completa todos los campos requeridos.')
                return render(request, 'cita.html', {'occupied_slots': occupied_slots})
            
            # Convertir fecha y hora a los formatos correctos
            try:
                fecha = datetime.strptime(fecha_str, '%Y-%m-%d').date()
                hora = datetime.strptime(hora_str, '%H:%M').time()
            except ValueError:
                messages.error(request, 'La fecha u hora seleccionada no es válida.')
                return render(request, 'cita.html', {'occupied_slots': occupied_slots})
            
            # Validar que la fecha no sea en el pasado
            fecha_hora_cita = datetime.combine(fecha, hora)
            if fecha_hora_cita < datetime.now():
                messages.error(request, 'No puedes reservar una cita en el pasado.')
                return render(request, 'cita.html', {'occupied_slots': occupied_slots})
            
            # Validar que la hora no esté ocupada
            if fecha_str in occupied_slots and hora_str in occupied_slots[fecha_str]:
                messages.error(request, 'Este horario ya está ocupado. Por favor, selecciona otro.')
                return render(request, 'cita.html', {'occupied_slots': occupied_slots})
            
            # Crear y guardar la cita
            nueva_cita = Cita(
                nombre=nombre,
                telefono=telefono,
                mail=mail,
                fecha=fecha,
                hora=hora,
                servicio=servicio,
                informacion=informacion if informacion else None
            )
            nueva_cita.save()
            
            messages.success(request, f'¡Cita reservada exitosamente! Te esperamos el {fecha.strftime("%d/%m/%Y")} a las {hora.strftime("%H:%M")}.')
            return redirect('cita')
            
        except Exception as e:
            messages.error(request, f'Error al procesar la solicitud: {str(e)}')
            return render(request, 'cita.html', {'occupied_slots': occupied_slots})
    
    return render(request, 'cita.html', {'occupied_slots': occupied_slots})

# Vista para la página de Links
def links(request):
    return render(request, 'links.html')

# Vista para la página de Login
def login_view(request):
    # Si el usuario ya está autenticado, redirigir al menú
    if request.user.is_authenticated:
        return redirect('menulog')
    
    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if username and password:
            # Autenticar al usuario
            user = authenticate(request, username=username, password=password)
            if user is not None:
                # Si el usuario es superusuario o staff, iniciar sesión
                if user.is_superuser or user.is_staff:
                    login(request, user)
                    messages.success(request, f'¡Bienvenido, {user.username}!')
                    return redirect('menulog')
                else:
                    error = 'No tienes permisos para acceder al panel de administración.'
            else:
                error = 'Usuario o contraseña incorrectos.'
        else:
            error = 'Por favor, completa todos los campos.'
    
    return render(request, 'login.html', {'error': error})

# Vista para el menú después del login
@login_required
def menulog(request):
    return render(request, 'menulog.html')

# Vista para acceder al administrador
@login_required
def admin_view(request):
    # Verificar que el usuario tenga permisos de staff o superusuario
    if request.user.is_staff or request.user.is_superuser:
        return redirect('admin:index')
    else:
        messages.error(request, 'No tienes permisos para acceder al administrador.')
        return redirect('menulog')

# Vista para cerrar sesión
@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'Has cerrado sesión correctamente.')
    return redirect('home')

# Vista para visualizar citas pendientes
@login_required
def citaspendientes(request):
    # Obtener todas las citas futuras o del día actual
    hoy = date.today()
    citas_pendientes = Cita.objects.filter(fecha__gte=hoy).order_by('fecha', 'hora')
    
    return render(request, 'citaspendientes.html', {'citas': citas_pendientes})

# Vista para anular citas
def anulacita(request):
    citas = None
    telefono = None
    
    if request.method == 'POST':
        # Verificar si se está eliminando citas o buscando por teléfono
        if 'citas_seleccionadas' in request.POST:
            # Eliminar las citas seleccionadas
            citas_ids = request.POST.getlist('citas_seleccionadas')
            if citas_ids:
                citas_eliminadas = Cita.objects.filter(id__in=citas_ids)
                count = citas_eliminadas.count()
                citas_eliminadas.delete()
                messages.success(request, f'Se han eliminado {count} cita(s) correctamente.')
                return redirect('anulacita')
            else:
                messages.error(request, 'Por favor, selecciona al menos una cita para eliminar.')
        else:
            # Buscar citas por teléfono
            telefono = request.POST.get('telefono', '').strip()
            if telefono:
                hoy = date.today()
                citas = Cita.objects.filter(telefono=telefono, fecha__gte=hoy).order_by('fecha', 'hora')
                if not citas.exists():
                    messages.info(request, 'No hay citas pendientes para este número de teléfono.')
            else:
                messages.error(request, 'Por favor, introduce un número de teléfono.')
    
    return render(request, 'anulacita.html', {'citas': citas, 'telefono': telefono})
