from django.views.generic import TemplateView
from django.shortcuts import render


class AboutView(TemplateView):
    """Страница «О проекте» (CBV)."""
    template_name = 'pages/about.html'


class RulesView(TemplateView):
    """Страница «Правила» (CBV)."""
    template_name = 'pages/rules.html'


def csrf_failure(request, reason=''):
    """Обработчик ошибки 403 (CSRF)."""
    return render(request, 'pages/403csrf.html', status=403)


def page_404(request, exception):
    """Обработчик ошибки 404."""
    return render(request, 'pages/404.html', status=404)


def page_500(request):
    """Обработчик ошибки 500."""
    return render(request, 'pages/500.html', status=500)