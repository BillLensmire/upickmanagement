import os
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.conf import settings

from .models import LogEntryParent, LogEntry, LogEntryPhoto, LogEntryFile
from .forms import LogEntryParentForm, LogEntryForm, LogEntryPhotoForm, LogEntryFileForm
from django.urls import reverse_lazy
from apps.common.utils import user_audit_event
from apps.authentication.models import UserAuditLog
from apps.common.utils_image import resize_image

class GroupRequiredMixin:
    """Mixin to ensure that the user is in the correct group"""
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('authentication:login')
        
        if not request.user.groups.exists():
            messages.error(request, _("You must be assigned to a group to access this page."))
            return redirect('home')
        
        return super().dispatch(request, *args, **kwargs)
    
    def get_group(self):
        """Get the group of the current user"""
        return self.request.user.groups.first()


# Log Entry Parent Views
class LogEntryParentListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = LogEntryParent
    template_name = 'log/log_parent_list.html'
    context_object_name = 'log_entries'
    
    def get_queryset(self):
        return LogEntryParent.objects.filter(group=self.get_group()).order_by('-created_at')
        
    def dispatch(self, request, *args, **kwargs):
        base_audit_description = "Log entries list view accessed."
        if request.user.is_authenticated:
            user_audit_event(request.user, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG, request)
        else:
            user_audit_event(None, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG, request)
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Garden Log Entries'
        return context


class LogEntryParentDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = LogEntryParent
    template_name = 'log/log_parent_detail.html'
    context_object_name = 'log_parent'
    
    def dispatch(self, request, *args, **kwargs):
        base_audit_description = "Log entry detail view accessed."
        if request.user.is_authenticated:
            user_audit_event(request.user, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG_DETAIL, request)
        else:
            user_audit_event(None, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG_DETAIL, request)
        return super().dispatch(request, *args, **kwargs)
    
    def get_queryset(self):
        return LogEntryParent.objects.filter(group=self.get_group())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Log: {self.object.title}'
        context['log_entries'] = LogEntry.objects.filter(log_entry_parent=self.object).order_by('-log_date')
        return context


class LogEntryParentCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = LogEntryParent
    form_class = LogEntryParentForm
    template_name = 'log/log_parent_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _("Log entry created successfully."))
        return super().form_valid(form)
    
    def get_success_url(self):
        base_audit_description = "Log entry created successfully."
        if self.request.user.is_authenticated:
            user_audit_event(self.request.user, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG, self.request)
        else:
            user_audit_event(None, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG, self.request)
        return reverse_lazy('log:log_parent_detail', kwargs={'pk': self.object.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Create New Log Entry'
        context['submit_text'] = 'Create'
        return context


class LogEntryParentUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = LogEntryParent
    form_class = LogEntryParentForm
    template_name = 'log/log_parent_form.html'
    
    def get_queryset(self):
        return LogEntryParent.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _("Log entry updated successfully."))
        return super().form_valid(form)
    
    def get_success_url(self):
        base_audit_description = "Log entry updated successfully."
        if self.request.user.is_authenticated:
            user_audit_event(self.request.user, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG, self.request)
        else:
            user_audit_event(None, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG, self.request)
        return reverse_lazy('log:log_parent_detail', kwargs={'pk': self.object.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Update Log: {self.object.title}'
        context['submit_text'] = 'Update'
        return context


class LogEntryParentDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = LogEntryParent
    template_name = 'log/log_parent_confirm_delete.html'
    success_url = reverse_lazy('log:log_parent_list')
    
    def get_queryset(self):
        return LogEntryParent.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, _("Log entry deleted successfully."))
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Delete Log: {self.object.title}'
        return context


# Log Entry Views
class LogEntryCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = LogEntry
    form_class = LogEntryForm
    template_name = 'log/log_entry_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        parent_id = self.kwargs.get('parent_id')
        parent = get_object_or_404(LogEntryParent, pk=parent_id, group=self.get_group())
        kwargs['log_entry_parent'] = parent
        return kwargs
    
    def form_valid(self, form):
        parent_id = self.kwargs.get('parent_id')
        parent = get_object_or_404(LogEntryParent, pk=parent_id, group=self.get_group())
        form.instance.log_entry_parent = parent
        messages.success(self.request, _("Log entry detail added successfully."))
        return super().form_valid(form)
    
    def get_success_url(self):
        base_audit_description = "Log entry detail added successfully."
        if self.request.user.is_authenticated:
            user_audit_event(self.request.user, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG_DETAIL, self.request)
        else:
            user_audit_event(None, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG_DETAIL, self.request)
        return reverse_lazy('log:log_parent_detail', kwargs={'pk': self.kwargs.get('parent_id')})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        parent_id = self.kwargs.get('parent_id')
        parent = get_object_or_404(LogEntryParent, pk=parent_id, group=self.get_group())
        context['log_parent'] = parent
        context['title'] = f'Add Details to {parent.title}'
        context['submit_text'] = 'Add Details'
        return context


class LogEntryUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = LogEntry
    form_class = LogEntryForm
    template_name = 'log/log_entry_form.html'
    
    def get_queryset(self):
        return LogEntry.objects.filter(log_entry_parent__group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _("Log entry detail updated successfully."))
        return super().form_valid(form)
    
    def get_success_url(self):
        base_audit_description = "Log entry detail updated successfully."
        if self.request.user.is_authenticated:
            user_audit_event(self.request.user, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG_DETAIL, self.request)
        else:
            user_audit_event(None, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG_DETAIL, self.request)
        return reverse_lazy('log:log_parent_detail', kwargs={'pk': self.object.log_entry_parent.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['log_parent'] = self.object.log_entry_parent
        context['title'] = f'Update Details for {self.object.log_entry_parent.title}'
        context['submit_text'] = 'Update Details'
        return context


class LogEntryDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = LogEntry
    template_name = 'log/log_entry_confirm_delete.html'
    
    def get_queryset(self):
        return LogEntry.objects.filter(log_entry_parent__group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, _("Log entry detail deleted successfully."))
        return super().delete(request, *args, **kwargs)
    
    def get_success_url(self):
        base_audit_description = "Log entry detail deleted successfully."
        if self.request.user.is_authenticated:
            user_audit_event(self.request.user, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG_DETAIL, self.request)
        else:
            user_audit_event(None, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG_DETAIL, self.request)
        return reverse_lazy('log:log_parent_detail', kwargs={'pk': self.object.log_entry_parent.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['log_parent'] = self.object.log_entry_parent
        context['title'] = f'Delete Details from {self.object.log_entry_parent.title}'
        return context


# Log Entry Photo Views
class LogEntryPhotoCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = LogEntryPhoto
    form_class = LogEntryPhotoForm
    template_name = 'log/log_entry_photo_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        log_entry_id = self.kwargs.get('log_entry_id')
        log_entry = get_object_or_404(LogEntry, pk=log_entry_id, log_entry_parent__group=self.get_group())
        kwargs['log_entry'] = log_entry
        return kwargs
    
    def form_valid(self, form):
        if form.instance.photo:
            form.instance.photo = resize_image(form.instance.photo)
        log_entry_id = self.kwargs.get('log_entry_id')
        log_entry = get_object_or_404(LogEntry, pk=log_entry_id, log_entry_parent__group=self.get_group())
        form.instance.log_entry = log_entry
        messages.success(self.request, _("Photo added successfully."))
        return super().form_valid(form)
    
    def get_success_url(self):
        base_audit_description = "Photo [%s] added successfully." % self.object.photo.name
        if self.request.user.is_authenticated:
            user_audit_event(self.request.user, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG_PHOTO, self.request)
        else:
            user_audit_event(None, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG_PHOTO, self.request)

        log_entry_id = self.kwargs.get('log_entry_id')
        log_entry = get_object_or_404(LogEntry, pk=log_entry_id, log_entry_parent__group=self.get_group())
        return reverse_lazy('log:log_parent_detail', kwargs={'pk': log_entry.log_entry_parent.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        log_entry_id = self.kwargs.get('log_entry_id')
        log_entry = get_object_or_404(LogEntry, pk=log_entry_id, log_entry_parent__group=self.get_group())
        context['log_entry'] = log_entry
        context['log_parent'] = log_entry.log_entry_parent
        context['title'] = f'Add Photo to Log Entry'
        context['submit_text'] = 'Add Photo'
        return context


class LogEntryPhotoUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = LogEntryPhoto
    form_class = LogEntryPhotoForm
    template_name = 'log/log_entry_photo_form.html'
    
    def get_queryset(self):
        return LogEntryPhoto.objects.filter(log_entry__log_entry_parent__group=self.get_group())
    
    def form_valid(self, form):
        if form.instance.photo:
            form.instance.photo = resize_image(form.instance.photo)
        messages.success(self.request, _("Photo updated successfully."))
        return super().form_valid(form)
    
    def get_success_url(self):
        base_audit_description = "Photo [%s] updated successfully." % self.object.photo.name
        if self.request.user.is_authenticated:
            user_audit_event(self.request.user, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG_PHOTO, self.request)
        else:
            user_audit_event(None, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG_PHOTO, self.request)
        return reverse_lazy('log:log_parent_detail', kwargs={'pk': self.object.log_entry.log_entry_parent.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['log_entry'] = self.object.log_entry
        context['log_parent'] = self.object.log_entry.log_entry_parent
        context['title'] = f'Update Photo'
        context['submit_text'] = 'Update Photo'
        return context


class LogEntryPhotoDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = LogEntryPhoto
    template_name = 'log/log_entry_photo_confirm_delete.html'
    
    def get_queryset(self):
        return LogEntryPhoto.objects.filter(log_entry__log_entry_parent__group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        if self.object.photo:
            if os.path.isfile(self.object.photo.path):
                os.remove(self.object.photo.path)
        messages.success(request, _("Photo deleted successfully."))
        return super().delete(request, *args, **kwargs)
    
    def get_success_url(self):
        return reverse_lazy('log:log_parent_detail', kwargs={'pk': self.object.log_entry.log_entry_parent.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['log_entry'] = self.object.log_entry
        context['log_parent'] = self.object.log_entry.log_entry_parent
        context['title'] = f'Delete Photo'
        return context


# Log Entry File Views
class LogEntryFileCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = LogEntryFile
    form_class = LogEntryFileForm
    template_name = 'log/log_entry_file_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        log_entry_id = self.kwargs.get('log_entry_id')
        log_entry = get_object_or_404(LogEntry, pk=log_entry_id, log_entry_parent__group=self.get_group())
        kwargs['log_entry'] = log_entry
        return kwargs
    
    def form_valid(self, form):
        log_entry_id = self.kwargs.get('log_entry_id')
        log_entry = get_object_or_404(LogEntry, pk=log_entry_id, log_entry_parent__group=self.get_group())
        form.instance.log_entry = log_entry
        messages.success(self.request, _("File added successfully."))
        return super().form_valid(form)
    
    def get_success_url(self):
        base_audit_description = "File [%s] added successfully." % self.object.file.name
        if self.request.user.is_authenticated:
            user_audit_event(self.request.user, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG_FILE, self.request)
        else:
            user_audit_event(None, base_audit_description, UserAuditLog.UserAuditAction.NOTEBOOK_GARDEN_LOG_FILE, self.request)
        
        log_entry_id = self.kwargs.get('log_entry_id')
        log_entry = get_object_or_404(LogEntry, pk=log_entry_id, log_entry_parent__group=self.get_group())
        return reverse_lazy('log:log_parent_detail', kwargs={'pk': log_entry.log_entry_parent.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        log_entry_id = self.kwargs.get('log_entry_id')
        log_entry = get_object_or_404(LogEntry, pk=log_entry_id, log_entry_parent__group=self.get_group())
        context['log_entry'] = log_entry
        context['log_parent'] = log_entry.log_entry_parent
        context['title'] = f'Add File to Log Entry'
        context['submit_text'] = 'Add File'
        return context


class LogEntryFileUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = LogEntryFile
    form_class = LogEntryFileForm
    template_name = 'log/log_entry_file_form.html'
    
    def get_queryset(self):
        return LogEntryFile.objects.filter(log_entry__log_entry_parent__group=self.get_group())
    
    def form_valid(self, form):
        messages.success(self.request, _("File updated successfully."))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('log:log_parent_detail', kwargs={'pk': self.object.log_entry.log_entry_parent.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['log_entry'] = self.object.log_entry
        context['log_parent'] = self.object.log_entry.log_entry_parent
        context['title'] = f'Update File'
        context['submit_text'] = 'Update File'
        return context


class LogEntryFileDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = LogEntryFile
    template_name = 'log/log_entry_file_confirm_delete.html'
    
    def get_queryset(self):
        return LogEntryFile.objects.filter(log_entry__log_entry_parent__group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        if self.object.file:
            if os.path.isfile(self.object.file.path):
                os.remove(self.object.file.path)
        messages.success(request, _("File deleted successfully."))
        return super().delete(request, *args, **kwargs)
    
    def get_success_url(self):
        return reverse_lazy('log:log_parent_detail', kwargs={'pk': self.object.log_entry.log_entry_parent.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['log_entry'] = self.object.log_entry
        context['log_parent'] = self.object.log_entry.log_entry_parent
        context['title'] = f'Delete File'
        return context


VIDEO_EXTENSIONS = {'.mp4', '.webm', '.ogg', '.avi', '.mov', '.mkv'}


class LogEntryPDFView(LoginRequiredMixin, GroupRequiredMixin, View):
    def post(self, request, pk):
        from weasyprint import HTML
        from datetime import datetime

        log_parent = get_object_or_404(LogEntryParent, pk=pk, group=self.get_group())
        entry_ids = request.POST.getlist('entry_ids')
        if not entry_ids:
            messages.warning(request, _("No entries selected for PDF generation."))
            return redirect('log:log_parent_detail', pk=pk)

        entries = LogEntry.objects.filter(
            pk__in=entry_ids,
            log_entry_parent=log_parent
        ).order_by('log_date')

        entries_data = []
        for entry in entries:
            photos = entry.photos.all()
            photo_paths = []
            for photo in photos:
                abs_path = os.path.join(settings.MEDIA_ROOT, photo.photo.name)
                if os.path.isfile(abs_path):
                    photo_paths.append({
                        'path': 'file://' + abs_path,
                        'caption': photo.caption or '',
                    })

            files = entry.files.all()
            has_video = False
            for f in files:
                ext = os.path.splitext(f.file.name)[1].lower()
                if ext in VIDEO_EXTENSIONS:
                    has_video = True
                    break

            entries_data.append({
                'entry': entry,
                'photos': photo_paths,
                'has_video': has_video,
            })

        context = {
            'log_parent': log_parent,
            'entries_data': entries_data,
        }
        html_string = render_to_string('log/log_entries_pdf.html', context)
        html = HTML(string=html_string, base_url=request.build_absolute_uri())
        pdf = html.write_pdf()

        response = HttpResponse(pdf, content_type='application/pdf')
        safe_title = log_parent.title.replace(' ', '_')
        filename = f"garden_log_{safe_title}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response