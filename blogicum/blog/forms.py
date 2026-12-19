from django import forms
from .models import Post, Comment
from django.contrib.auth.forms import UserChangeForm
from django.contrib.auth import get_user_model

User = get_user_model()


class PostForm(forms.ModelForm):
    """Форма для создания и редактирования поста."""
    class Meta:
        model = Post
        fields = ['title', 'text', 'pub_date', 'location', 'category', 'is_published', 'image']
        widgets = {
            'pub_date': forms.DateTimeInput(format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local'}), # Виджет datetime-local — календарь в браузере.
        }


class CommentForm(forms.ModelForm):
    """Форма для добавления и редактирования комментария."""
    class Meta:
        model = Comment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Ваш комментарий...'}),
        }


class ProfileEditForm(UserChangeForm):
    """Форма для редактирования профиля."""
    password = None # Убираем поле пароля из формы
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'username']