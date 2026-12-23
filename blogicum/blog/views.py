from functools import wraps
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import CommentForm, PostForm, ProfileEditForm
from .models import Category, Comment, Post

User = get_user_model()
POSTS_PER_PAGE = 10


def get_published_posts():
    return Post.objects.filter(
        is_published=True,
        pub_date__lte=timezone.now(),
        category__is_published=True,
    )


def with_comment_count(posts):
    return posts.annotate(comment_count=Count('comments'))


def paginate_posts(request, posts):
    posts = with_comment_count(posts).order_by('-pub_date', '-pk')
    paginator = Paginator(posts, POSTS_PER_PAGE)
    return paginator.get_page(request.GET.get('page'))


def index(request):
    posts = get_published_posts().select_related('category', 'author', 'location')
    page_obj = paginate_posts(request, posts)
    return render(request, 'blog/index.html', {'page_obj': page_obj})


def get_visible_post(user, post_id):
    posts = get_published_posts()
    if user.is_authenticated:
        posts = posts | Post.objects.filter(author=user)
    posts = posts.select_related('author', 'category', 'location')
    return get_object_or_404(posts, pk=post_id)


def render_post(request, post, form):
    return render(request, 'blog/detail.html', {
        'post': post,
        'comments': post.comments.select_related('author'),
        'form': form,
    })


def post_detail(request, post_id):
    post = get_visible_post(request.user, post_id)
    return render_post(request, post, CommentForm())


@login_required
@require_POST
def add_comment(request, post_id):
    post = get_visible_post(request.user, post_id)
    form = CommentForm(request.POST)
    if not form.is_valid():
        return render_post(request, post, form)
    comment = form.save(commit=False)
    comment.post = post
    comment.author = request.user
    comment.save()
    return redirect('blog:post_detail', post_id=post_id)


def category_posts(request, category_slug):
    """Страница категории: посты этой категории с пагинацией."""
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True
    )
    post_list = get_published_posts().filter(category=category).select_related(
        'category', 'author', 'location'
    )
    page_obj = paginate_posts(request, post_list)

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
    if request.user == user:
        posts = user.posts.all()
    else:
        posts = get_published_posts().filter(author=user)
    posts = posts.select_related('category', 'author', 'location')
    page_obj = paginate_posts(request, posts)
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


def redirect_guest_to_post(view):
    @wraps(view)
    def wrapper(request, post_id):
        if not request.user.is_authenticated:
            return redirect('blog:post_detail', post_id=post_id)
        return view(request, post_id)

    return wrapper


@redirect_guest_to_post
@login_required
def edit_post(request, post_id):
    """Редактирование поста (только для автора)."""
    post = get_object_or_404(Post, id=post_id)
    if request.user != post.author:
        return redirect('blog:post_detail', post_id=post_id)
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            return redirect('blog:post_detail', post_id=post_id)
    else:
        form = PostForm(instance=post)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    """Удаление поста (только для автора)."""
    post = get_object_or_404(Post, id=post_id)
    if request.user != post.author:
        return redirect('blog:post_detail', post_id=post_id)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'form': PostForm(instance=post)})


@login_required
def edit_comment(request, post_id, comment_id):
    """Редактирование комментария (только для автора)."""
    comment = get_object_or_404(Comment, id=comment_id, post_id=post_id)
    if request.user != comment.author:
        return redirect('blog:post_detail', post_id=post_id)

    if request.method == 'POST':
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            return redirect('blog:post_detail', post_id=post_id)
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
        return redirect('blog:post_detail', post_id=post_id)

    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)

    return render(request, 'blog/comment.html', {'comment': comment})
