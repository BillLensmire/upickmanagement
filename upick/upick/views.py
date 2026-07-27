from django.views.generic import TemplateView
from django.http import HttpResponse
from django.conf import settings
from django.contrib.staticfiles import finders
from apps.authentication.models import UserAuditLog
from apps.common.utils import send_audit_email_telegram

class HomeView(TemplateView):
    template_name = 'home.html'

    def dispatch(self, request, *args, **kwargs):
        base_audit_description = "User: %s loaded the Home Page" % request.user.username
        send_audit_email_telegram(request, request.user, base_audit_description, UserAuditLog.UserAuditAction.VIEWED_HOME_PAGE)
        self.page_app = 'produce_planner'
        self.page_name = 'home'
        self.page_action = 'view'
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = self.page_app
        context['page_name'] = self.page_name
        context['page_action'] = self.page_action
        return context


class ServiceWorkerView(TemplateView):
    """Serve the service worker JS file from root scope with correct headers."""

    def get(self, request, *args, **kwargs):
        sw_path = finders.find('js/sw.js')
        if sw_path:
            with open(sw_path, 'r') as f:
                content = f.read()
        else:
            content = ''
        response = HttpResponse(content, content_type='application/javascript')
        response['Service-Worker-Allowed'] = '/'
        response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        return response


class OfflineView(TemplateView):
    """Offline fallback page served when user has no network."""
    template_name = 'offline.html'
