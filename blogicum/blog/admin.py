from django.contrib import admin

from .models import Category, Comment, Location, Post


class PublishableAdmin(admin.ModelAdmin):
    actions = ('publish', 'unpublish')

    @admin.action(description='Опубликовать выбранные записи')
    def publish(self, request, queryset):
        queryset.update(is_published=True)

    @admin.action(description='Снять выбранные записи с публикации')
    def unpublish(self, request, queryset):
        queryset.update(is_published=False)


@admin.register(Category)
class CategoryAdmin(PublishableAdmin):
    list_display = ('title', 'is_published', 'created_at')
    prepopulated_fields = {'slug': ('title',)}


@admin.register(Location)
class LocationAdmin(PublishableAdmin):
    list_display = ('name', 'is_published', 'created_at')


@admin.register(Post)
class PostAdmin(PublishableAdmin):
    list_display = ('title', 'author', 'category', 'pub_date', 'is_published')
    list_filter = ('is_published', 'category')
    list_per_page = 10


admin.site.register(Comment)
