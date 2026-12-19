import sys

from django.conf import settings
from django.contrib import admin
from django.contrib.staticfiles.views import serve as serve_static
from django.urls import include, path
from django.views.static import serve

from blog import views as blog_views

handler404 = 'pages.views.page_404'
handler500 = 'pages.views.page_500'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('auth/', include('django.contrib.auth.urls')),
    path('auth/registration/', blog_views.register, name='registration'),
    path('pages/', include('pages.urls')),
    path('', include('blog.urls')),
]

# Локальный runserver должен показывать изображения и при DEBUG=False.
if 'runserver' in sys.argv or settings.DEBUG:
    urlpatterns += [
        path('media/<path:path>', serve, {'document_root': settings.MEDIA_ROOT}),
        path('static/<path:path>', serve_static, {'insecure': True}),
    ]
