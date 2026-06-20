from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth import login
from datetime import date
from .models import Room, Booking, ClientProfile
from .forms import RegisterForm


def room_list(request):
    """главная страница со списком всех помещений"""
    # получаем все помещения из базы данных
    rooms = Room.objects.all()
    # передаём их в шаблон
    return render(request, 'room_list.html', {'rooms': rooms})


def room_detail(request, room_id):
    """страница с деталями одного помещения"""
    # находим помещение по id или возвращаем 404, если не найдено
    room = get_object_or_404(Room, id=room_id)
    return render(request, 'room_detail.html', {'room': room})


def booking_create(request, room_id):
    """обработка создания заявки на бронирование"""
    # находим помещение или возвращаем 404
    room = get_object_or_404(Room, id=room_id)
    
    # проверяем, авторизован ли пользователь
    if not request.user.is_authenticated:
        messages.error(request, 'Чтобы забронировать, нужно войти в систему')
        return redirect('login')
    
    # получаем или создаём профиль клиента для текущего пользователя
    profile, created = ClientProfile.objects.get_or_create(user=request.user)
    
    # обработка post-запроса (отправка формы)
    if request.method == 'POST':
        # получаем даты и комментарий из формы
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        comment = request.POST.get('comment', '')
        
        # проверяем, что обе даты заполнены
        if not start_date or not end_date:
            messages.error(request, 'Заполните все поля')
            return redirect('booking_create', room_id=room_id)
        
        # проверяем пересечение дат для этого помещения
        existing_bookings = Booking.objects.filter(
            room=room,
            status__in=['pending', 'active'],  # только активные и ожидающие заявки
            start_date__lte=end_date,
            end_date__gte=start_date
        )
        
        # если есть пересечения — показываем ошибку
        if existing_bookings.exists():
            messages.error(request, 'Это помещение уже занято в выбранный период')
            return redirect('booking_create', room_id=room_id)
        
        # создаём новую заявку со статусом "Ожидает подтверждения"
        booking = Booking(
            room=room,
            client=profile,
            start_date=start_date,
            end_date=end_date,
            comment=comment,
            status='pending'
        )
        booking.save()
        # показываем сообщение об успехе
        messages.success(request, 'Заявка на бронирование отправлена!')
        return redirect('room_detail', room_id=room_id)
    
    # get-запрос — показываем форму с выбором дат
    return render(request, 'booking_form.html', {
        'room': room,
        'today': date.today().isoformat()  # передаём сегодняшнюю дату для ограничения выбора
    })


def register(request):
    """обработка регистрации нового пользователя"""
    # обработка post-запроса (отправка формы регистрации)
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        # проверяем, валидна ли форма
        if form.is_valid():
            # сохраняем нового пользователя
            user = form.save()
            # автоматически входим в систему после регистрации
            login(request, user)
            # перенаправляем на главную страницу
            return redirect('room_list')
    else:
        # get-запрос — показываем пустую форму
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})