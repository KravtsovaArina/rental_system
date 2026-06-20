"""
URL configuration for rental_system project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
# подключение стандартной админки django
from django.contrib import admin
# path — для определения маршрутов, include — для подключения чужих url-конфигов
from django.urls import path, include  
# импортируем все представления (views) из приложения core
from core import views
# настройки проекта (нужны для доступа к медиа-настройкам)
from django.conf import settings
# функция для добавления маршрутов для статических и медиа-файлов в режиме разработки
from django.conf.urls.static import static

# список всех маршрутов (urlpatterns) нашего проекта
urlpatterns = [
    # административная панель django по адресу /admin/
    path('admin/', admin.site.urls),
    
    # главная страница сайта — вызывается функция room_list из views
    path('', views.room_list, name='room_list'),
    
    # страница деталей одного помещения по его id (например, /room/1/)
    # int:room_id — динамическая часть адреса, передаётся в функцию как параметр
    path('room/<int:room_id>/', views.room_detail, name='room_detail'),
    
    # страница создания заявки на бронирование для помещения с id (например, /room/1/book/)
    path('room/<int:room_id>/book/', views.booking_create, name='booking_create'),
    
    # все стандартные маршруты для аутентификации (вход /accounts/login/, выход /accounts/logout/ и т.д.)
    # они предоставляются модулем django.contrib.auth и не требуют написания своих views
    path('accounts/', include('django.contrib.auth.urls')),
    
    # страница регистрации нового пользователя — вызывается функция register из views
    path('register/', views.register, name='register'),
]

# если проект запущен в режиме отладки (DEBUG=True), добавляем маршруты для медиафайлов
# это необходимо, чтобы загруженные фото отображались на сайте
if settings.DEBUG:
    # static() создаёт маршрут, который отдаёт файлы из папки media по url /media/
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)