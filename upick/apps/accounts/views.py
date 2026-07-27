from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy, reverse
from django.contrib import messages
from django.db.models import Q, Sum

from .models import CustomWorkClient, CustomWorkLog, CustomWorkLogPhoto
from .forms import CustomWorkClientForm, CustomWorkLogForm, CustomWorkLogPhotoForm


# Helper function to get user's group
def get_user_group(request):
    """Get the user's active group or return None if user has no groups."""
    if not request.user.groups.exists():
        messages.error(request, 'You must be a member of at least one group to perform this action.')
        return None
    return request.user.groups.first()


# CustomWorkClient Views
class CustomWorkClientListView(LoginRequiredMixin, ListView):
    model = CustomWorkClient
    template_name = 'accounts/customworkclient_list.html'
    context_object_name = 'clients'
    
    def get_queryset(self):
        queryset = CustomWorkClient.objects.filter(
            group__in=self.request.user.groups.all()
        ).order_by('name')
        
        # Filter by active status if specified
        status = self.request.GET.get('status', 'active')
        if status == 'active':
            queryset = queryset.filter(is_active=True)
        elif status == 'inactive':
            queryset = queryset.filter(is_active=False)
        
        # Search functionality
        search_query = self.request.GET.get('q', '')
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query) |
                Q(street_address__icontains=search_query) |
                Q(city__icontains=search_query) |
                Q(state_province__icontains=search_query) |
                Q(postal_code__icontains=search_query) |
                Q(phone__icontains=search_query)
            )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'accounts'
        context['page_name'] = 'customworkclient'
        context['page_action'] = 'list'
        context['status_filter'] = self.request.GET.get('status', 'active')
        context['search_query'] = self.request.GET.get('q', '')
        return context


class CustomWorkClientDetailView(LoginRequiredMixin, DetailView):
    model = CustomWorkClient
    template_name = 'accounts/customworkclient_detail.html'
    context_object_name = 'client'

    def get_queryset(self):
        return CustomWorkClient.objects.filter(group__in=self.request.user.groups.all())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        client = self.get_object()
        
        # Get work logs for this client
        work_logs = CustomWorkLog.objects.filter(client=client).order_by('-work_date')
        
        # Calculate totals
        totals = work_logs.aggregate(
            total_hours=Sum('hours_worked'),
            total_cost=Sum('cost')
        )
        
        context['work_logs'] = work_logs
        context['total_hours'] = totals['total_hours'] or 0
        context['total_cost'] = totals['total_cost'] or 0
        context['page_app'] = 'accounts'
        context['page_name'] = 'customworkclient'
        context['page_action'] = 'detail'
        return context


class CustomWorkClientCreateView(LoginRequiredMixin, CreateView):
    model = CustomWorkClient
    form_class = CustomWorkClientForm
    template_name = 'accounts/customworkclient_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = get_user_group(self.request)
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, 'Client created successfully!')
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('accounts:client_detail', kwargs={'pk': self.object.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'accounts'
        context['page_name'] = 'customworkclient'
        context['page_action'] = 'create'
        return context


class CustomWorkClientUpdateView(LoginRequiredMixin, UpdateView):
    model = CustomWorkClient
    form_class = CustomWorkClientForm
    template_name = 'accounts/customworkclient_form.html'

    def get_queryset(self):
        return CustomWorkClient.objects.filter(group__in=self.request.user.groups.all())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = get_user_group(self.request)
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, 'Client updated successfully!')
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('accounts:client_detail', kwargs={'pk': self.object.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'accounts'
        context['page_name'] = 'customworkclient'
        context['page_action'] = 'edit'
        return context


class CustomWorkClientDeleteView(LoginRequiredMixin, DeleteView):
    model = CustomWorkClient
    template_name = 'accounts/customworkclient_confirm_delete.html'
    success_url = reverse_lazy('accounts:client_list')

    def get_queryset(self):
        return CustomWorkClient.objects.filter(group__in=self.request.user.groups.all())
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Client deleted successfully!')
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'accounts'
        context['page_name'] = 'customworkclient'
        context['page_action'] = 'delete'
        return context


# CustomWorkLog Views
class CustomWorkLogListView(LoginRequiredMixin, ListView):
    model = CustomWorkLog
    template_name = 'accounts/customworklog_list.html'
    context_object_name = 'work_logs'
    paginate_by = 50
    
    def get_queryset(self):
        queryset = CustomWorkLog.objects.filter(
            group__in=self.request.user.groups.all()
        ).select_related('client').order_by('-work_date')
        
        # Filter by client if specified
        client_id = self.request.GET.get('client')
        if client_id:
            queryset = queryset.filter(client_id=client_id)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Calculate totals
        queryset = self.get_queryset()
        totals = queryset.aggregate(
            total_hours=Sum('hours_worked'),
            total_cost=Sum('cost')
        )
        
        context['total_hours'] = totals['total_hours'] or 0
        context['total_cost'] = totals['total_cost'] or 0
        context['page_app'] = 'accounts'
        context['page_name'] = 'customworklog'
        context['page_action'] = 'list'
        return context


class CustomWorkLogDetailView(LoginRequiredMixin, DetailView):
    model = CustomWorkLog
    template_name = 'accounts/customworklog_detail.html'
    context_object_name = 'work_log'

    def get_queryset(self):
        return CustomWorkLog.objects.filter(group__in=self.request.user.groups.all())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'accounts'
        context['page_name'] = 'customworklog'
        context['page_action'] = 'detail'
        return context


class CustomWorkLogCreateView(LoginRequiredMixin, CreateView):
    model = CustomWorkLog
    form_class = CustomWorkLogForm
    template_name = 'accounts/customworklog_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = get_user_group(self.request)
        
        # If client_id is in URL, pass it to form
        client_id = self.kwargs.get('client_id')
        if client_id:
            client = get_object_or_404(CustomWorkClient, pk=client_id, group__in=self.request.user.groups.all())
            kwargs['client'] = client
        
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, 'Work log created successfully!')
        return super().form_valid(form)
    
    def get_success_url(self):
        # If created from client detail page, return to client detail
        if 'client_id' in self.kwargs:
            return reverse('accounts:client_detail', kwargs={'pk': self.kwargs['client_id']})
        return reverse('accounts:worklog_detail', kwargs={'pk': self.object.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'accounts'
        context['page_name'] = 'customworklog'
        context['page_action'] = 'create'
        
        # Add client to context if creating from client detail page
        if 'client_id' in self.kwargs:
            context['client'] = get_object_or_404(CustomWorkClient, pk=self.kwargs['client_id'], group__in=self.request.user.groups.all())
        
        return context


class CustomWorkLogUpdateView(LoginRequiredMixin, UpdateView):
    model = CustomWorkLog
    form_class = CustomWorkLogForm
    template_name = 'accounts/customworklog_form.html'

    def get_queryset(self):
        return CustomWorkLog.objects.filter(group__in=self.request.user.groups.all())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = get_user_group(self.request)
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, 'Work log updated successfully!')
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('accounts:worklog_detail', kwargs={'pk': self.object.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'accounts'
        context['page_name'] = 'customworklog'
        context['page_action'] = 'edit'
        return context


class CustomWorkLogDeleteView(LoginRequiredMixin, DeleteView):
    model = CustomWorkLog
    template_name = 'accounts/customworklog_confirm_delete.html'

    def get_queryset(self):
        return CustomWorkLog.objects.filter(group__in=self.request.user.groups.all())
    
    def get_success_url(self):
        # Return to client detail page
        return reverse('accounts:client_detail', kwargs={'pk': self.object.client.pk})
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Work log deleted successfully!')
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'accounts'
        context['page_name'] = 'customworklog'
        context['page_action'] = 'delete'
        return context


# CustomWorkLogPhoto Views
class CustomWorkLogPhotoCreateView(LoginRequiredMixin, CreateView):
    model = CustomWorkLogPhoto
    form_class = CustomWorkLogPhotoForm
    template_name = 'accounts/customworklog_photo_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        return kwargs
    
    def dispatch(self, request, *args, **kwargs):
        # Get the work log and verify user has access
        self.work_log = get_object_or_404(
            CustomWorkLog,
            pk=self.kwargs['worklog_id'],
            group__in=request.user.groups.all()
        )
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        form.instance.work_log = self.work_log
        messages.success(self.request, 'Photo added successfully!')
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('accounts:worklog_detail', kwargs={'pk': self.work_log.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['work_log'] = self.work_log
        context['page_app'] = 'accounts'
        context['page_name'] = 'customworklog'
        context['page_action'] = 'photo_create'
        return context


class CustomWorkLogPhotoUpdateView(LoginRequiredMixin, UpdateView):
    model = CustomWorkLogPhoto
    form_class = CustomWorkLogPhotoForm
    template_name = 'accounts/customworklog_photo_form.html'
    
    def get_queryset(self):
        return CustomWorkLogPhoto.objects.filter(work_log__group__in=self.request.user.groups.all())
    
    def form_valid(self, form):
        messages.success(self.request, 'Photo updated successfully!')
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('accounts:worklog_detail', kwargs={'pk': self.object.work_log.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['work_log'] = self.object.work_log
        context['page_app'] = 'accounts'
        context['page_name'] = 'customworklog'
        context['page_action'] = 'photo_edit'
        return context


class CustomWorkLogPhotoDeleteView(LoginRequiredMixin, DeleteView):
    model = CustomWorkLogPhoto
    template_name = 'accounts/customworklog_photo_confirm_delete.html'
    
    def get_queryset(self):
        return CustomWorkLogPhoto.objects.filter(work_log__group__in=self.request.user.groups.all())
    
    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        work_log_pk = self.object.work_log.pk
        messages.success(request, 'Photo deleted successfully!')
        result = super().delete(request, *args, **kwargs)
        return result
    
    def get_success_url(self):
        return reverse('accounts:worklog_detail', kwargs={'pk': self.object.work_log.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'accounts'
        context['page_name'] = 'customworklog'
        context['page_action'] = 'photo_delete'
        return context
