from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


class RegisterForm(UserCreationForm):
    """форма для регистрации нового пользователя с добавлением email"""
    
    # добавляем поле email (обязательное)
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    
    class Meta:
        # связываем форму с моделью User
        model = User
        # поля, которые будут отображаться в форме
        fields = ['username', 'email', 'password1', 'password2']
    
    def __init__(self, *args, **kwargs):
        """добавляем классы bootstrap ко всем полям формы"""
        super().__init__(*args, **kwargs)
        # добавляем css-класс form-control ко всем полям
        self.fields['username'].widget.attrs.update({'class': 'form-control'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})