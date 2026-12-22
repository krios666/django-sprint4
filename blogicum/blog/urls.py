from django.urls import path
from . import views

app_name = 'blog' # Пространство имён: в шаблонах используется 'blog:index', 'blog:post_detail' и т.д.

urlpatterns = [
    path('', views.index, name='index'), # Главная
    path('posts/create/', views.create_post, name='create_post'), # Создание поста
    path('posts/<int:post_id>/comment/', views.add_comment, name='add_comment'),
    path('posts/<int:post_id>/', views.post_detail, name='post_detail'), # Страница поста
    path('category/<slug:category_slug>/', views.category_posts, name='category_posts'), # Категория
    path('profile/edit/', views.edit_profile, name='edit_profile'), # Редактирование профиля
    path('profile/<str:username>/', views.profile, name='profile'), # Профиль
    path(
        'posts/<int:post_id>/edit_comment/<int:comment_id>/',
        views.edit_comment,
        name='edit_comment'
    ),  # Редактирование комментария
    path(
        'posts/<int:post_id>/delete_comment/<int:comment_id>/',
        views.delete_comment,
        name='delete_comment'
    ),  # Удаление комментария
    path('posts/<int:post_id>/edit/', views.edit_post, name='edit_post'), # Редактирование поста
    path('posts/<int:post_id>/delete/', views.delete_post, name='delete_post'), # Удаление поста
]