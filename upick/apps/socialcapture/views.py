from __future__ import annotations

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import ListView, DetailView, FormView, RedirectView

from .forms import DailyNoteForm, MediaUploadForm
from .models import DailyNote, MediaItem


class DailyNoteListView(LoginRequiredMixin, ListView):
    model = DailyNote
    template_name = "socialcapture/dailynote_list.html"
    context_object_name = "days"
    paginate_by = 20

    def get_queryset(self):
        qs = (
            DailyNote.objects.filter(user=self.request.user)
            .prefetch_related("media_items")
            .order_by("-date")
        )
        if self.request.GET.get("filter") == "gratitude":
            qs = qs.filter(is_gratitude=True)
        return qs


class TodayRedirectView(LoginRequiredMixin, RedirectView):
    pattern_name = "socialcapture:dailynote_detail"

    def get_redirect_url(self, *args, **kwargs):
        today = timezone.localdate()
        day, _created = DailyNote.objects.get_or_create(user=self.request.user, date=today)
        return reverse("socialcapture:dailynote_detail", kwargs={"pk": day.pk})


class DailyNoteDetailView(LoginRequiredMixin, DetailView, FormView):
    model = DailyNote
    template_name = "socialcapture/dailynote_detail.html"
    form_class = DailyNoteForm

    def get_queryset(self):
        return DailyNote.objects.filter(user=self.request.user).prefetch_related("media_items")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["instance"] = self.get_object()
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["upload_form"] = MediaUploadForm()
        context["page_app"] = "socialcapture"
        context["page_name"] = "dailynote"
        context["page_action"] = "detail"
        return context

    def form_valid(self, form):
        form.save()
        messages.success(self.request, "Notes saved for the day.")
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("socialcapture:dailynote_detail", kwargs={"pk": self.get_object().pk})


class MediaUploadView(LoginRequiredMixin, FormView):
    form_class = MediaUploadForm

    def dispatch(self, request: HttpRequest, *args, **kwargs) -> HttpResponse:
        self.day = get_object_or_404(DailyNote, pk=kwargs["pk"], user=request.user)
        return super().dispatch(request, *args, **kwargs)

    def get(self, request: HttpRequest, *args, **kwargs) -> HttpResponse:
        # Do not render a template on GET; always go back to the day's detail page
        return redirect("socialcapture:dailynote_detail", pk=self.day.pk)

    def post(self, request: HttpRequest, *args, **kwargs) -> HttpResponse:
        """Process file uploads even if the form flags non-critical invalidation.
        We read files directly from request.FILES to avoid any rendering/prefix edge cases.
        """
        form = self.get_form()
        # Try common keys
        files = request.FILES.getlist("files") or request.FILES.getlist("files[]")
        caption = request.POST.get("caption", "")

        if files:
            created = 0
            for f in files:
                MediaItem.objects.create(
                    daily=self.day,
                    uploaded_by=request.user,
                    file=f,
                    caption=caption,
                )
                created += 1
            messages.success(request, f"Uploaded {created} item(s).")
            return redirect(self.get_success_url())

        # No files received; surface minimal diagnostics to help debugging
        if request.FILES:
            messages.error(request, f"Upload error. Received FILES keys: {list(request.FILES.keys())}")
        return self.form_invalid(form)

    def form_valid(self, form):
        files = self.request.FILES.getlist("files")
        caption = form.cleaned_data.get("caption", "")
        created = 0
        for f in files:
            MediaItem.objects.create(
                daily=self.day,
                uploaded_by=self.request.user,
                file=f,
                caption=caption,
            )
            created += 1
        if created:
            messages.success(self.request, f"Uploaded {created} item(s).")
        else:
            messages.info(self.request, "No files selected.")
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("socialcapture:dailynote_detail", kwargs={"pk": self.day.pk})

    def form_invalid(self, form):
        messages.error(self.request, "Please select at least one photo or video to upload.")
        return redirect(self.get_success_url())


class ToggleGratitudeView(LoginRequiredMixin, View):
    """AJAX POST to flip is_gratitude on a DailyNote."""

    def post(self, request: HttpRequest, pk: int) -> JsonResponse:
        day = get_object_or_404(DailyNote, pk=pk, user=request.user)
        day.is_gratitude = not day.is_gratitude
        day.save(update_fields=["is_gratitude", "updated_at"])
        return JsonResponse({"is_gratitude": day.is_gratitude})
