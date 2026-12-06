from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static
from blog import views as blog_views

handler403 = 'pages.views.page_403'
handler404 = 'pages.views.page_404'
handler500 = 'pages.views.page_500'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('auth/', include('django.contrib.auth.urls')), 
    path('auth/registration/', blog_views.register, name='registration'),
    path('pages/', include('pages.urls')),
    path('', include('blog.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)