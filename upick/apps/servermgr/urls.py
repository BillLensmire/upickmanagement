from django.urls import path
from . import views

app_name = 'servermgr'

urlpatterns = [
    #path('blockips/', views.BlockIPsManagementView.as_view(), name='manage_blockips'),
    #path('restart-nginx/', views.restart_nginx, name='restart_nginx'),
    #path('ip-logs/', views.IpAddressLoggingListView.as_view(), name='ip_logs'),
]
