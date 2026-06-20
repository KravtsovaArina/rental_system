from django.contrib import admin
from .models import Room, ClientProfile, Booking

# регистрация модели помещения с настройкой отображения
@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('number', 'floor', 'area', 'price_per_month', 'status')
    list_filter = ('status', 'floor')
    search_fields = ('number', 'description')

# регистрация модели профиля клиента
@admin.register(ClientProfile)
class ClientProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'company_name', 'is_verified')
    search_fields = ('user__username', 'company_name')

# регистрация модели договора аренды
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'room', 'client', 'start_date', 'end_date', 'status')
    list_filter = ('status', 'start_date')
    search_fields = ('room__number', 'client__user__username')