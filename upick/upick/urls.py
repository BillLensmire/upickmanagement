"""
URL configuration for upick project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.conf.urls.static import static
from .views import HomeView, ServiceWorkerView, OfflineView
from apps.authentication import views as authentication_views
from django.views.generic import TemplateView

urlpatterns = [
    path('', authentication_views.login_view, name='login'),
    path('home/', login_required(HomeView.as_view()), name='home'),
    path('sw.js', ServiceWorkerView.as_view(), name='service_worker'),
    path('offline/', OfflineView.as_view(), name='offline'),
    path('pwa/', include(('apps.pwa.urls', 'pwa'), namespace='pwa')),
    path('admin/', admin.site.urls),
    path('auth/', include(('apps.authentication.urls', 'authentication'), namespace='authentication')),
    path('schedule/', include(('apps.schedule.urls', 'schedule'), namespace='schedule')),
    path('plants/', include(('apps.plants.urls', 'plants'), namespace='plants')),
    path('produce/', include(('apps.produceplanner.urls', 'produceplanner'), namespace='produceplanner')),
    path('planning/', include(('apps.planning.urls', 'planning'), namespace='planning')),
    path('log/',include(('apps.log.urls','log'),namespace='log')),
    path('reminders/', include(('apps.reminders.urls', 'reminders'), namespace='reminders')),
    path('help/', include(('apps.help.urls', 'help'), namespace='help')),
    path('perennialplants/', include(('apps.perennialplants.urls', 'perennialplants'), namespace='perennialplants')),
    path('foliars/', include(('apps.foliars.urls', 'foliars'), namespace='foliars')),
    path('servermgr/', include(('apps.servermgr.urls', 'servermgr'), namespace='servermgr')),
    path('soiltests/', include(('apps.soiltests.urls', 'soiltests'), namespace='soiltests')),
    path('app-about', TemplateView.as_view(template_name='app_about.html'), name='app_about'),
    path('socialcapture/', include(('apps.socialcapture.urls', 'socialcapture'), namespace='socialcapture')),
    path('seedmgr/', include(('apps.seedmgr.urls', 'seedmgr'), namespace='seedmgr')),
    path('accounts/', include(('apps.accounts.urls', 'accounts'), namespace='accounts')),
    path('cpoi/', include(('apps.cpoi.urls', 'cpoi'), namespace='cpoi')),
    path('calculators/', include(('apps.calculators.urls', 'calculators'), namespace='calculators')),
    path('research/', include(('apps.research.urls', 'research'), namespace='research')),
    path('sops/', include(('apps.sops.urls', 'sops'), namespace='sops')),
    path('growroom/', include(('apps.growroom.urls', 'growroom'), namespace='growroom')),
    path('chemistry/', include(('apps.chemistry.urls', 'chemistry'), namespace='chemistry')),
    path('weather/', include(('apps.weather.urls', 'weather'), namespace='weather')),
    path('gratitude/', include(('apps.gratitude.urls', 'gratitude'), namespace='gratitude')),
]

# Serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    import debug_toolbar
    urlpatterns += [
        path("__debug__/", include(debug_toolbar.urls))
    ]