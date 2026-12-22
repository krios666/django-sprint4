from django.db import models
from django.contrib.auth import get_user_model
from core.models import PublishedCreatedModel

User = get_user_model() # Получаем модель пользователя (стандартную или кастомную).


class Category(PublishedCreatedModel):
    """Категория публикаций. Наследует is_published и created_at."""
    title = models.CharField(max_length=256, verbose_name='Заголовок')
    description = models.TextField(verbose_name='Описание')
    slug = models.SlugField(
        unique=True,
        verbose_name='Идентификатор',
        help_text='Идентификатор страницы для URL; '
                  'разрешены символы латиницы, цифры, дефис и подчёркивание.'
    )

    class Meta:
        verbose_name = 'категория'
        verbose_name_plural = 'Категории'
        ordering = ('title',)

    def __str__(self):
        return self.title # Как объект отображается в админке и консоли.


class Location(PublishedCreatedModel):
    """Географическая метка."""
    name = models.CharField(max_length=256, verbose_name='Название места')

    class Meta:
        verbose_name = 'местоположение'
        verbose_name_plural = 'Местоположения'
        ordering = ('name',)

    def __str__(self):
        return self.name


class Post(PublishedCreatedModel):
    """Публикация (пост)."""
    title = models.CharField(max_length=256, verbose_name='Заголовок')
    text = models.TextField(verbose_name='Текст')
    pub_date = models.DateTimeField(
        verbose_name='Дата и время публикации',
        help_text=(
            'Если установить дату и время в будущем — '
            'можно делать отложенные публикации.'
        )
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE, # При удалении пользователя удаляются его посты
        verbose_name='Автор публикации',
        related_name='posts' # user.posts.all() — все посты пользователя
    )
    location = models.ForeignKey(
        Location,
        on_delete=models.SET_NULL, # При удалении локации — NULL
        null=True,
        blank=True,
        verbose_name='Местоположение',
        related_name='posts'
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL, # При удалении категории — NULL
        null=True,
        verbose_name='Категория',
        related_name='posts' # category.posts.all() — посты категории
    )
    image = models.ImageField(
        upload_to='posts/', # Файлы сохраняются в media/posts/
        blank=True,
        null=True,
        verbose_name='Изображение'
    )

    class Meta:
        verbose_name = 'публикация'
        verbose_name_plural = 'Публикации'
        ordering = ('-pub_date',) # Сортировка: новые сверху

    def __str__(self):
        return self.title


class Comment(models.Model):
    """Комментарий к публикации."""
    id = models.BigAutoField(primary_key=True, verbose_name='Идентификатор')
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE, # При удалении поста удаляются комментарии
        related_name='comments', # post.comments.all() — комментарии поста
        verbose_name='Публикация'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='comments', # user.comments.all() — комментарии пользователя
        verbose_name='Автор'
    )
    text = models.TextField(verbose_name='Текст комментария')
    created_at = models.DateTimeField(
        auto_now_add=True, # Автоматически при создании
        verbose_name='Добавлено'
    )

    class Meta:
        verbose_name = 'комментарий'
        verbose_name_plural = 'Комментарии'
        ordering = ('created_at',) # Сортировка: от старых к новым

    def __str__(self):
        return self.text[:50]