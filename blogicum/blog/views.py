from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.db.models import Count
from .models import Post, Category, Comment
from .forms import PostForm, CommentForm, ProfileEditForm
from django.http import Http404

User = get_user_model()


def get_published_posts():
    """Возвращает QuerySet только опубликованных и актуальных постов."""
    return Post.objects.filter(
        is_published=True, # Опубликовано
        pub_date__lte=timezone.now(), # Дата не в будущем
        category__is_published=True # Категория опубликована
    ).select_related(
        'category', 'author', 'location' # JOIN, чтобы не делать лишние запросы
    ).annotate(
        comment_count=Count('comments') # Добавляем поле comment_count
    ).order_by('-pub_date') # Сортировка: новые сверху


def index(request):
    """Главная страница: все опубликованные посты с пагинацией."""
    post_list = get_published_posts()
    paginator = Paginator(post_list, 10) # 10 постов на страницу
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'blog/index.html', {'page_obj': page_obj})


def post_detail(request, id):
    """Страница поста + форма комментария."""
    post = get_object_or_404(
        Post.objects.select_related('author', 'category', 'location'), id=id
    )
    if request.user != post.author and not (
        post.is_published and post.pub_date <= timezone.now()
        and post.category and post.category.is_published
    ):
        raise Http404

    comments = post.comments.select_related('author')
    if request.method == 'POST':
        if request.user.is_authenticated: # Добавление комментария.
            form = CommentForm(request.POST)
            if form.is_valid():
                comment = form.save(commit=False)
                comment.post = post
                comment.author = request.user
                comment.save()
                return redirect('blog:post_detail', id=post.id)
        else:
            return redirect('login')
    else:
        form = CommentForm()

    context = {
        'post': post,
        'comments': comments,
        'form': form,
    }
    return render(request, 'blog/detail.html', context)


def category_posts(request, category_slug):
    """Страница категории: посты этой категории с пагинацией."""
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True
    )
    post_list = get_published_posts().filter(category=category)
    paginator = Paginator(post_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'blog/category.html', {
        'category': category,
        'page_obj': page_obj,
    })


def register(request):
    """Регистрация нового пользователя."""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'registration/registration_form.html', {'form': form})


@login_required
def create_post(request):
    """Создание поста (только для авторизованных)."""
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)  # FILES для картинок
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user # Автор — текущий пользователь
            post.save()
            return redirect('blog:profile', username=request.user.username)
    else:
        form = PostForm()
    return render(request, 'blog/create.html', {'form': form})


def profile(request, username):
    """Страница профиля пользователя."""
    user = get_object_or_404(User, username=username)
    if request.user == user: # Если смотрит сам автор — все посты; иначе — только опубликованные.
        posts = Post.objects.filter(author=user).order_by('-pub_date')
    else:
        posts = Post.objects.filter(
            author=user,
            is_published=True,
            pub_date__lte=timezone.now(),
            category__is_published=True
        ).order_by('-pub_date')

    posts = posts.annotate(comment_count=Count('comments'))
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {
        'profile': user,
        'page_obj': page_obj,
    }
    return render(request, 'blog/profile.html', context)


@login_required
def edit_profile(request):
    """Редактирование профиля (только для владельца)."""
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('blog:profile', username=request.user.username)
    else:
        form = ProfileEditForm(instance=request.user)
    return render(request, 'blog/edit_profile.html', {'form': form})


def edit_post(request, post_id):
    """Редактирование поста (только для автора)."""
    post = get_object_or_404(Post, id=post_id)
    if request.user != post.author:
        return redirect('blog:post_detail', id=post.id)
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            return redirect('blog:post_detail', id=post.id)
    else:
        form = PostForm(instance=post)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    """Удаление поста (только для автора)."""
    post = get_object_or_404(Post, id=post_id)
    if request.user != post.author:
        return redirect('blog:post_detail', id=post.id)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'form': PostForm(instance=post)})


@login_required
def edit_comment(request, post_id, comment_id):
    """Редактирование комментария (только для автора)."""
    comment = get_object_or_404(Comment, id=comment_id, post_id=post_id)
    if request.user != comment.author:
        return redirect('blog:post_detail', id=post_id)

    if request.method == 'POST':
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            return redirect('blog:post_detail', id=post_id)
    else:
        form = CommentForm(instance=comment)
    return render(request, 'blog/comment.html', {
        'form': form, 'comment': comment,
    })


@login_required
def delete_comment(request, post_id, comment_id):
    """Удаление комментария (только для автора)."""
    comment = get_object_or_404(Comment, id=comment_id, post_id=post_id)
    if request.user != comment.author:
        return redirect('blog:post_detail', id=post_id)

    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', id=post_id)

    return render(request, 'blog/comment.html', {'comment': comment})
