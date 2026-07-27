from django.urls import path
from . import views

app_name = 'reminders'

urlpatterns = [
    path('', views.ReminderListView.as_view(), name='reminder_list'),
    path('today/', views.TodayRemindersView.as_view(), name='today_reminders'),
    path('scheduled/', views.ScheduledRemindersView.as_view(), name='scheduled_reminders'),
    path('group/<int:group_id>/', views.RemindersByGroupView.as_view(), name='reminders_by_group'),
    path('<int:pk>/', views.ReminderDetailView.as_view(), name='reminder_detail'),
    path('create/', views.ReminderCreateView.as_view(), name='reminder_create'),
    path('<int:pk>/update/', views.ReminderUpdateView.as_view(), name='reminder_update'),
    path('<int:pk>/delete/', views.ReminderDeleteView.as_view(), name='reminder_delete'),
    path('<int:pk>/toggle/', views.toggle_reminder_completion, name='toggle_reminder'),
    path('<int:pk>/move/', views.move_reminder, name='move_reminder'),
    path('quick-add/', views.quick_add_reminder, name='quick_add_reminder'),
    path('import-calendar/', views.import_calendar_view, name='import_calendar'),
]
