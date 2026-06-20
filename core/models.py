# Подключение необходимых модулей Django
from django.db import models  # Для создания моделей базы данных
from django.contrib.auth.models import User  # Стандартная модель пользователя Django
from django.core.validators import MinValueValidator  # Валидатор для проверки минимального значения
from datetime import date  # Для работы с датами
from datetime import datetime 
from decimal import Decimal


class Room(models.Model):
    """
    модель помещения для аренды.
    отвечает за хранение информации о каждом помещении.
    """
    
 # список возможных статусов помещения
    STATUS_CHOICES = [
        ('available', 'Доступно'),        # Свободно для аренды
        ('rented', 'Арендовано'),         # Уже сдано в аренду
        ('under_repair', 'На ремонте'),   # Временно недоступно
    ]

    # уникальный номер помещения
    number = models.CharField(max_length=10, unique=True, verbose_name="Номер помещения")  # Уникальный номер
    # этаж, на котором находится помещение
    floor = models.IntegerField(verbose_name="Этаж")  # Номер этажа
    # площадь помещения с проверкой, что она не меньше 1 м2
    area = models.DecimalField(
        max_digits=8, 
        decimal_places=2, 
        verbose_name="Площадь (м²)", 
        validators=[MinValueValidator(1)]  # Площадь не может быть меньше 1 м²
    )
    # стоимость аренды за месяц
    price_per_month = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name="Цена за месяц (₽)", 
        validators=[MinValueValidator(0)]  # Цена не может быть отрицательной
    )
    # описание помещения (необязательное поле)
    description = models.TextField(blank=True, null=True, verbose_name="Описание")  # Необязательное поле
    # текущий статус помещения (по умолчанию доступно)
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES,  # ограничивает выбор только вариантами из списка
        default='available',     
        verbose_name="Статус"
    )
    # фотография помещения (загружается в папку rooms/)
    photo = models.ImageField(
        upload_to='rooms/',      # папка для загрузки фотографий
        blank=True, 
        null=True, 
        verbose_name="Фото"
    )
    # дата и время создания записи (заполняется автоматически)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")  # Заполняется автоматически при создании
    # дата и время последнего обновления (обновляется при каждом сохранении)
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")  # Обновляется при каждом сохранении

    def __str__(self):
        """строковое представление объекта для админки и вывода"""
        return f"Помещение {self.number} (этаж {self.floor})"

    def is_available(self):
        """проверяет, доступно ли помещение для аренды"""
        return self.status == 'available'  # возвращает True, если статус "Доступно"

    class Meta:
        verbose_name = "Помещение"          
        verbose_name_plural = "Помещения"   
        ordering = ['floor', 'number']      # сортировка по умолчанию: сначала по этажу, затем по номеру


class ClientProfile(models.Model):
    """профиль клиента, расширяющий стандартную модель пользователя django"""
    
    # связь один-к-одному с моделью User (один пользователь — один профиль)
    # on_delete=models.CASCADE означает, что при удалении пользователя удалится и профиль
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    phone = models.CharField(max_length=20, verbose_name="Телефон")  # Обязательное поле
    company_name = models.CharField(max_length=100, blank=True, null=True, verbose_name="Название компании")  # Для юр. лиц
    inn = models.CharField(max_length=12, blank=True, null=True, verbose_name="ИНН")  # Идентификационный номер налогоплательщика
    address = models.TextField(blank=True, null=True, verbose_name="Юридический адрес")  # Адрес компании или физ. лица
    # флаг, подтверждающий проверку документов клиента
    is_verified = models.BooleanField(default=False, verbose_name="Подтвержден")  # Флаг проверки документации

    def __str__(self):
        """возвращает полное имя пользователя или его логин, если имя не указано"""
        return f"{self.user.get_full_name() or self.user.username}"

    class Meta:
        verbose_name = "профиль клиента"
        verbose_name_plural = "профили клиентов"


class Booking(models.Model):
    """модель договора аренды, связывающая помещение и клиента"""
    
    # список возможных статусов договора
    STATUS_CHOICES = [
        ('pending', 'Ожидает подтверждения'),  # новый договор, ждет одобрения
        ('active', 'Активна'),                 # Ддействующий договор
        ('completed', 'Завершена'),            # истек срок аренды
        ('cancelled', 'Отменена'),             # отменен до начала или во время
    ]

    # внешний ключ к модели Room (помещение)
    # related_name позволяет получать все бронирования через объекты room или client
    room = models.ForeignKey(Room, on_delete=models.CASCADE, verbose_name="Помещение", related_name='bookings')
    client = models.ForeignKey(ClientProfile, on_delete=models.CASCADE, verbose_name="Арендатор", related_name='bookings')
    
    # поля с датами
    start_date = models.DateField(verbose_name="Дата начала аренды")
    end_date = models.DateField(verbose_name="Дата окончания аренды")
    
    # итоговая стоимость (рассчитывается автоматически, поэтому blank=True для ручного ввода не требуется)
    total_price = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        verbose_name="Итоговая стоимость", 
        blank=True, 
        null=True
    )
    
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='pending',  # новый договор создается со статусом "Ожидает подтверждения"
        verbose_name="Статус"
    )
    comment = models.TextField(blank=True, null=True, verbose_name="Комментарий")  # Примечания к договору
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания договора")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")



    def save(self, *args, **kwargs):
        # проверяем, что все данные для расчёта присутствуют
        if self.start_date and self.end_date and self.room:
            # преобразуем строки в даты, если они ещё не являются объектами date
            if isinstance(self.start_date, str):
                start = datetime.strptime(self.start_date, '%Y-%m-%d').date()
            else:
                start = self.start_date
                
            if isinstance(self.end_date, str):
                end = datetime.strptime(self.end_date, '%Y-%m-%d').date()
            else:
                end = self.end_date
            
            days = (end - start).days
            if days > 0:
                months = Decimal(days / 30.44)  # приобразуем в DECIMAL
                self.total_price = self.room.price_per_month * months
            else:
                self.total_price = self.room.price_per_month
        # вызываем стандартный метод save для сохранения в базу данных
        super().save(*args, **kwargs)

    def __str__(self):
        """строковое представление договора"""
        return f"Договор №{self.id}: {self.room.number} - {self.client.user.username}"

    class Meta:
        verbose_name = "Договор аренды"
        verbose_name_plural = "Договоры аренды"
        ordering = ['-created_at']  # сортировка: сначала новые договоры (по убыванию даты создания)