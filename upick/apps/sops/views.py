from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy, reverse
from django.contrib import messages
from django import forms

from .models import StandardGrowingProcedure, SGOPPhase, SGOPStep, SGOPMineralApplication
from apps.plants.models import Plant, Variety
from apps.perennialplants.models import PerennialPlant
from apps.cpoi.models import PlantType


def get_user_group(request):
    """Get the user's active group or return None if user has no groups."""
    if not request.user.groups.exists():
        messages.error(request, 'You must be a member of at least one group to perform this action.')
        return None
    return request.user.groups.first()


# SGOP Forms
class SGOPForm(forms.ModelForm):
    class Meta:
        model = StandardGrowingProcedure
        fields = [
            'title', 'description', 'plant_type', 'plant', 'variety',
            'perennial_plant', 'cpoi_plant_type', 'status', 'version',
            'growing_season_start', 'growing_season_end',
            'key_success_factors', 'common_problems'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'key_success_factors': forms.Textarea(attrs={'rows': 4}),
            'common_problems': forms.Textarea(attrs={'rows': 4}),
            'growing_season_start': forms.DateInput(attrs={'type': 'date'}),
            'growing_season_end': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
        
        if self.request and self.request.user.groups.exists():
            group = self.request.user.groups.first()
            self.fields['plant'].queryset = Plant.objects.filter(group=group).order_by('name')
            self.fields['variety'].queryset = Variety.objects.filter(group=group).order_by('variety_plant__name', 'variety_name')
            self.fields['perennial_plant'].queryset = PerennialPlant.objects.filter(group=group).order_by('name')
            self.fields['cpoi_plant_type'].queryset = PlantType.objects.filter(group=group).order_by('name')


class SGOPPhaseForm(forms.ModelForm):
    class Meta:
        model = SGOPPhase
        fields = [
            'name', 'phase_type', 'description', 'order',
            'days_from_start_low', 'days_from_start_high',
            'calendar_month_start', 'calendar_month_end',
            'cpoi_stage', 'growth_phase', 'key_actions', 'mineral_focus'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'key_actions': forms.Textarea(attrs={'rows': 4}),
            'mineral_focus': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'


class SGOPStepForm(forms.ModelForm):
    class Meta:
        model = SGOPStep
        fields = [
            'step_number', 'title', 'step_type', 'instruction',
            'timing_notes', 'temperature_notes', 'weather_notes',
            'success_indicators', 'warning_signs', 'linked_sop', 'is_critical'
        ]
        widgets = {
            'instruction': forms.Textarea(attrs={'rows': 4}),
            'success_indicators': forms.Textarea(attrs={'rows': 3}),
            'warning_signs': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name == 'is_critical':
                field.widget.attrs['class'] = 'form-check-input'
            else:
                field.widget.attrs['class'] = 'form-control'


# SGOP Views
class SGOPListView(LoginRequiredMixin, ListView):
    model = StandardGrowingProcedure
    template_name = 'sops/sgop_list.html'
    context_object_name = 'sgops'

    def get_queryset(self):
        return StandardGrowingProcedure.objects.filter(group__in=self.request.user.groups.all()).order_by('-updated_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'sops'
        context['page_name'] = 'sgop'
        context['page_action'] = 'list'
        return context


class SGOPDetailView(LoginRequiredMixin, DetailView):
    model = StandardGrowingProcedure
    template_name = 'sops/sgop_detail.html'
    context_object_name = 'sgop'

    def get_queryset(self):
        return StandardGrowingProcedure.objects.filter(group__in=self.request.user.groups.all())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sgop = self.get_object()
        context['phases'] = sgop.phases.all().order_by('order')
        context['page_app'] = 'sops'
        context['page_name'] = 'sgop'
        context['page_action'] = 'detail'
        return context


class SGOPCreateView(LoginRequiredMixin, CreateView):
    model = StandardGrowingProcedure
    form_class = SGOPForm
    template_name = 'sops/sgop_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['request'] = self.request
        return kwargs

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        form.instance.group = get_user_group(self.request)
        if not form.instance.group:
            return self.form_invalid(form)
        response = super().form_valid(form)
        messages.success(self.request, 'SGOP created successfully!')
        return response

    def get_success_url(self):
        return reverse('sops:sgop_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'sops'
        context['page_name'] = 'sgop'
        context['page_action'] = 'form'
        return context


class SGOPUpdateView(LoginRequiredMixin, UpdateView):
    model = StandardGrowingProcedure
    form_class = SGOPForm
    template_name = 'sops/sgop_form.html'

    def get_queryset(self):
        return StandardGrowingProcedure.objects.filter(group__in=self.request.user.groups.all())

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['request'] = self.request
        return kwargs

    def get_success_url(self):
        return reverse('sops:sgop_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'SGOP updated successfully!')
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'sops'
        context['page_name'] = 'sgop'
        context['page_action'] = 'form'
        return context


class SGOPDeleteView(LoginRequiredMixin, DeleteView):
    model = StandardGrowingProcedure
    template_name = 'sops/sgop_confirm_delete.html'
    success_url = reverse_lazy('sops:sgop_list')

    def get_queryset(self):
        return StandardGrowingProcedure.objects.filter(group__in=self.request.user.groups.all())

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'SGOP deleted successfully.')
        return super().delete(request, *args, **kwargs)


# SGOP Phase Views
class SGOPPhaseCreateView(LoginRequiredMixin, CreateView):
    model = SGOPPhase
    form_class = SGOPPhaseForm
    template_name = 'sops/phase_form.html'

    def form_valid(self, form):
        sgop = get_object_or_404(StandardGrowingProcedure, pk=self.kwargs.get('sgop_id'), group__in=self.request.user.groups.all())
        form.instance.sgop = sgop
        response = super().form_valid(form)
        messages.success(self.request, 'Phase created successfully!')
        return response

    def get_success_url(self):
        return reverse('sops:sgop_detail', kwargs={'pk': self.kwargs.get('sgop_id')})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['sgop'] = get_object_or_404(StandardGrowingProcedure, pk=self.kwargs.get('sgop_id'), group__in=self.request.user.groups.all())
        context['page_app'] = 'sops'
        context['page_name'] = 'phase'
        context['page_action'] = 'form'
        return context


class SGOPPhaseUpdateView(LoginRequiredMixin, UpdateView):
    model = SGOPPhase
    form_class = SGOPPhaseForm
    template_name = 'sops/phase_form.html'

    def get_queryset(self):
        return SGOPPhase.objects.filter(sgop__group__in=self.request.user.groups.all())

    def get_success_url(self):
        return reverse('sops:sgop_detail', kwargs={'pk': self.object.sgop.pk})

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Phase updated successfully!')
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['sgop'] = self.object.sgop
        context['page_app'] = 'sops'
        context['page_name'] = 'phase'
        context['page_action'] = 'form'
        return context


class SGOPPhaseDeleteView(LoginRequiredMixin, DeleteView):
    model = SGOPPhase
    template_name = 'sops/phase_confirm_delete.html'

    def get_queryset(self):
        return SGOPPhase.objects.filter(sgop__group__in=self.request.user.groups.all())

    def get_success_url(self):
        return reverse('sops:sgop_detail', kwargs={'pk': self.object.sgop.pk})

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Phase deleted successfully.')
        return super().delete(request, *args, **kwargs)


# SGOP Step Views
class SGOPStepCreateView(LoginRequiredMixin, CreateView):
    model = SGOPStep
    form_class = SGOPStepForm
    template_name = 'sops/step_form.html'

    def form_valid(self, form):
        phase = get_object_or_404(SGOPPhase, pk=self.kwargs.get('phase_id'), sgop__group__in=self.request.user.groups.all())
        form.instance.phase = phase
        response = super().form_valid(form)
        messages.success(self.request, 'Step created successfully!')
        return response

    def get_success_url(self):
        phase = get_object_or_404(SGOPPhase, pk=self.kwargs.get('phase_id'), sgop__group__in=self.request.user.groups.all())
        return reverse('sops:sgop_detail', kwargs={'pk': phase.sgop.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['phase'] = get_object_or_404(SGOPPhase, pk=self.kwargs.get('phase_id'), sgop__group__in=self.request.user.groups.all())
        context['page_app'] = 'sops'
        context['page_name'] = 'step'
        context['page_action'] = 'form'
        return context


class SGOPStepUpdateView(LoginRequiredMixin, UpdateView):
    model = SGOPStep
    form_class = SGOPStepForm
    template_name = 'sops/step_form.html'

    def get_queryset(self):
        return SGOPStep.objects.filter(phase__sgop__group__in=self.request.user.groups.all())

    def get_success_url(self):
        return reverse('sops:sgop_detail', kwargs={'pk': self.object.phase.sgop.pk})

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Step updated successfully!')
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['phase'] = self.object.phase
        context['page_app'] = 'sops'
        context['page_name'] = 'step'
        context['page_action'] = 'form'
        return context


class SGOPStepDeleteView(LoginRequiredMixin, DeleteView):
    model = SGOPStep
    template_name = 'sops/step_confirm_delete.html'

    def get_queryset(self):
        return SGOPStep.objects.filter(phase__sgop__group__in=self.request.user.groups.all())

    def get_success_url(self):
        return reverse('sops:sgop_detail', kwargs={'pk': self.object.phase.sgop.pk})

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Step deleted successfully.')
        return super().delete(request, *args, **kwargs)
