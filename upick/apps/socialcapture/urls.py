from django.urls import path

from . import views

app_name = "socialcapture"

urlpatterns = [
    path("", views.DailyNoteListView.as_view(), name="dailynote_list"),
    path("today/", views.TodayRedirectView.as_view(), name="today"),
    path("<int:pk>/", views.DailyNoteDetailView.as_view(), name="dailynote_detail"),
    path("<int:pk>/upload/", views.MediaUploadView.as_view(), name="media_upload"),
    path("<int:pk>/toggle-gratitude/", views.ToggleGratitudeView.as_view(), name="toggle_gratitude"),
]
