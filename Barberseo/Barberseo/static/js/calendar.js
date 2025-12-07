// Calendario interactivo para selección de fecha y hora
document.addEventListener('DOMContentLoaded', function() {
    let currentDate = new Date();
    let selectedDate = null;
    let selectedTime = null;
    
    const months = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 
                    'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'];
    
    // Horarios disponibles (puedes modificar estos horarios)
    const availableHours = [
        '09:00', '09:30', '10:00', '10:30', '11:00', '11:30',
        '12:00', '12:30', '13:00', '13:30', '14:00', '14:30',
        '15:00', '15:30', '16:00', '16:30', '17:00', '17:30',
        '18:00', '18:30', '19:00', '19:30'
    ];
    
    // Horarios ocupados obtenidos del servidor Django mediante json_script
    // Leer los datos del script tag generado por Django
    let occupiedSlots = {};
    const occupiedSlotsScript = document.getElementById('occupied-slots-data');
    if (occupiedSlotsScript) {
        try {
            occupiedSlots = JSON.parse(occupiedSlotsScript.textContent);
        } catch (e) {
            console.error('Error al parsear los datos de citas ocupadas:', e);
            occupiedSlots = {};
        }
    }
    
    function renderCalendar() {
        const year = currentDate.getFullYear();
        const month = currentDate.getMonth();
        
        // Actualizar mes y año en el header
        document.getElementById('currentMonth').textContent = `${months[month]} ${year}`;
        
        // Primer día del mes y día de la semana
        const firstDay = new Date(year, month, 1);
        const firstDayWeek = firstDay.getDay() === 0 ? 6 : firstDay.getDay() - 1; // Lunes = 0
        
        // Último día del mes
        const lastDay = new Date(year, month + 1, 0);
        const daysInMonth = lastDay.getDate();
        
        // Día actual
        const today = new Date();
        today.setHours(0, 0, 0, 0);
        
        const calendarDays = document.getElementById('calendarDays');
        calendarDays.innerHTML = '';
        
        // Días vacíos al inicio
        for (let i = 0; i < firstDayWeek; i++) {
            const emptyDay = document.createElement('div');
            emptyDay.className = 'calendar-day empty';
            calendarDays.appendChild(emptyDay);
        }
        
        // Días del mes
        for (let day = 1; day <= daysInMonth; day++) {
            const dayElement = document.createElement('div');
            dayElement.className = 'calendar-day';
            dayElement.textContent = day;
            
            const date = new Date(year, month, day);
            date.setHours(0, 0, 0, 0);
            
            // Marcar día seleccionado
            if (selectedDate && 
                selectedDate.getFullYear() === year &&
                selectedDate.getMonth() === month &&
                selectedDate.getDate() === day) {
                dayElement.classList.add('selected');
            }
            
            // Deshabilitar días pasados
            if (date < today) {
                dayElement.classList.add('disabled');
            } else {
                dayElement.addEventListener('click', function() {
                    selectDate(year, month, day, dayElement);
                });
            }
            
            // Marcar día actual
            if (date.getTime() === today.getTime()) {
                dayElement.classList.add('today');
            }
            
            calendarDays.appendChild(dayElement);
        }
    }
    
    function selectDate(year, month, day, dayElement) {
        selectedDate = new Date(year, month, day);
        selectedTime = null;
        
        // Actualizar visual del calendario
        document.querySelectorAll('.calendar-day').forEach(dayEl => {
            dayEl.classList.remove('selected');
        });
        dayElement.classList.add('selected');
        
        // Actualizar input hidden
        const dateStr = `${year}-${String(month + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
        document.getElementById('fecha').value = dateStr;
        
        // Mostrar horarios disponibles
        showTimeSlots(dateStr);
    }
    
    function showTimeSlots(dateStr) {
        const timeSlotsContainer = document.getElementById('timeSlots');
        timeSlotsContainer.innerHTML = '';
        
        // Obtener horarios ocupados para esta fecha
        const occupied = occupiedSlots[dateStr] || [];
        
        // Crear botones para todos los horarios disponibles
        availableHours.forEach(hour => {
            const isOccupied = occupied.includes(hour);
            const timeBtn = document.createElement('button');
            timeBtn.type = 'button';
            timeBtn.className = 'time-slot-btn';
            
            // Si está ocupado, agregar clase y deshabilitar
            if (isOccupied) {
                timeBtn.classList.add('occupied');
                timeBtn.disabled = true;
                timeBtn.textContent = hour + ' (Ocupado)';
            } else {
                timeBtn.textContent = hour;
                timeBtn.addEventListener('click', function() {
                    // Remover selección anterior
                    document.querySelectorAll('.time-slot-btn').forEach(btn => {
                        btn.classList.remove('selected');
                    });
                    
                    // Seleccionar nuevo horario
                    timeBtn.classList.add('selected');
                    selectedTime = hour;
                    document.getElementById('hora').value = hour;
                });
            }
            
            timeSlotsContainer.appendChild(timeBtn);
        });
        
        // Si todos los horarios están ocupados
        if (occupied.length === availableHours.length) {
            timeSlotsContainer.innerHTML = '<p class="no-slots">No hay horarios disponibles para esta fecha</p>';
        }
    }
    
    // Navegación de meses
    document.getElementById('prevMonth').addEventListener('click', function() {
        currentDate.setMonth(currentDate.getMonth() - 1);
        renderCalendar();
    });
    
    document.getElementById('nextMonth').addEventListener('click', function() {
        currentDate.setMonth(currentDate.getMonth() + 1);
        renderCalendar();
    });
    
    // Validar formulario antes de enviar
    document.getElementById('citaForm').addEventListener('submit', function(e) {
        if (!selectedDate || !selectedTime) {
            e.preventDefault();
            alert('Por favor, selecciona una fecha y hora para tu cita.');
            return false;
        }
    });
    
    // Renderizar calendario inicial
    renderCalendar();
});

