from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required

from .models import (
    PlantCategory, PlantType, CriticalPointInfluence,
    GrowthPhase, PlantHealthLevel, MineralInteraction, ApplicationMethod
)
from .forms import (
    PlantCategoryForm, PlantTypeForm, CriticalPointInfluenceForm,
    GrowthPhaseForm, PlantHealthLevelForm, MineralInteractionForm, ApplicationMethodForm
)
from .utils import import_annual_cpoi_data, import_perennial_cpoi_data


def get_user_group(request):
    """Get the user's active group or return None if user has no groups."""
    if not request.user.groups.exists():
        messages.error(request, 'You must be a member of at least one group to perform this action.')
        return None
    return request.user.groups.first()


class PlantCategoryListView(LoginRequiredMixin, ListView):
    model = PlantCategory
    template_name = 'cpoi/category_list.html'
    context_object_name = 'categories'

    def get_queryset(self):
        return PlantCategory.objects.filter(group__in=self.request.user.groups.all()).order_by('name')


class PlantCategoryDetailView(LoginRequiredMixin, DetailView):
    model = PlantCategory
    template_name = 'cpoi/category_detail.html'
    context_object_name = 'category'

    def get_queryset(self):
        return PlantCategory.objects.filter(group__in=self.request.user.groups.all())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['plant_types'] = self.object.plant_types.filter(group__in=self.request.user.groups.all())
        return context


class PlantCategoryCreateView(LoginRequiredMixin, CreateView):
    model = PlantCategory
    form_class = PlantCategoryForm
    template_name = 'cpoi/category_form.html'
    success_url = reverse_lazy('cpoi:category_list')
    
    def form_valid(self, form):
        form.instance.group = self.request.user.groups.first()
        messages.success(self.request, 'Plant category created successfully!')
        return super().form_valid(form)


class PlantCategoryUpdateView(LoginRequiredMixin, UpdateView):
    model = PlantCategory
    form_class = PlantCategoryForm
    template_name = 'cpoi/category_form.html'

    def get_queryset(self):
        return PlantCategory.objects.filter(group__in=self.request.user.groups.all())
    
    def get_success_url(self):
        return reverse_lazy('cpoi:category_detail', kwargs={'pk': self.object.pk})
    
    def form_valid(self, form):
        messages.success(self.request, 'Plant category updated successfully!')
        return super().form_valid(form)


class PlantCategoryDeleteView(LoginRequiredMixin, DeleteView):
    model = PlantCategory
    template_name = 'cpoi/category_confirm_delete.html'
    success_url = reverse_lazy('cpoi:category_list')

    def get_queryset(self):
        return PlantCategory.objects.filter(group__in=self.request.user.groups.all())
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Plant category deleted successfully!')
        return super().delete(request, *args, **kwargs)


class PlantTypeListView(LoginRequiredMixin, ListView):
    model = PlantType
    template_name = 'cpoi/plant_type_list.html'
    context_object_name = 'plant_types'
    
    def get_queryset(self):
        queryset = PlantType.objects.filter(group__in=self.request.user.groups.all()).order_by('category', 'name')
        plant_type_filter = self.request.GET.get('plant_type', 'all')
        
        if plant_type_filter == 'annual':
            queryset = queryset.filter(is_annual=True)
        elif plant_type_filter == 'perennial':
            queryset = queryset.filter(is_annual=False)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['plant_type_filter'] = self.request.GET.get('plant_type', 'all')
        return context


class PlantTypeDetailView(LoginRequiredMixin, DetailView):
    model = PlantType
    template_name = 'cpoi/plant_type_detail.html'
    context_object_name = 'plant_type'

    def get_queryset(self):
        return PlantType.objects.filter(group__in=self.request.user.groups.all())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['critical_points'] = self.object.critical_points.filter(group__in=self.request.user.groups.all())
        return context


class PlantTypeCreateView(LoginRequiredMixin, CreateView):
    model = PlantType
    form_class = PlantTypeForm
    template_name = 'cpoi/plant_type_form.html'
    success_url = reverse_lazy('cpoi:plant_type_list')
    
    def form_valid(self, form):
        form.instance.group = self.request.user.groups.first()
        messages.success(self.request, 'Plant type created successfully!')
        return super().form_valid(form)


class PlantTypeUpdateView(LoginRequiredMixin, UpdateView):
    model = PlantType
    form_class = PlantTypeForm
    template_name = 'cpoi/plant_type_form.html'

    def get_queryset(self):
        return PlantType.objects.filter(group__in=self.request.user.groups.all())
    
    def get_success_url(self):
        return reverse_lazy('cpoi:plant_type_detail', kwargs={'pk': self.object.pk})
    
    def form_valid(self, form):
        messages.success(self.request, 'Plant type updated successfully!')
        return super().form_valid(form)


class PlantTypeDeleteView(LoginRequiredMixin, DeleteView):
    model = PlantType
    template_name = 'cpoi/plant_type_confirm_delete.html'
    success_url = reverse_lazy('cpoi:plant_type_list')

    def get_queryset(self):
        return PlantType.objects.filter(group__in=self.request.user.groups.all())
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Plant type deleted successfully!')
        return super().delete(request, *args, **kwargs)


class CriticalPointInfluenceListView(LoginRequiredMixin, ListView):
    model = CriticalPointInfluence
    template_name = 'cpoi/cpoi_list.html'
    context_object_name = 'cpois'
    
    def get_queryset(self):
        queryset = CriticalPointInfluence.objects.filter(group__in=self.request.user.groups.all()).order_by('plant_type__name', 'order')
        plant_type_filter = self.request.GET.get('plant_type', 'all')
        
        if plant_type_filter == 'annual':
            queryset = queryset.filter(plant_type__is_annual=True)
        elif plant_type_filter == 'perennial':
            queryset = queryset.filter(plant_type__is_annual=False)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['plant_type_filter'] = self.request.GET.get('plant_type', 'all')
        
        # Group CPOIs by plant type
        cpois_by_plant_type = {}
        for cpoi in context['cpois']:
            plant_type = cpoi.plant_type
            if plant_type not in cpois_by_plant_type:
                cpois_by_plant_type[plant_type] = []
            cpois_by_plant_type[plant_type].append(cpoi)
        
        context['cpois_by_plant_type'] = cpois_by_plant_type
        return context


class CriticalPointInfluenceDetailView(LoginRequiredMixin, DetailView):
    model = CriticalPointInfluence
    template_name = 'cpoi/cpoi_detail.html'
    context_object_name = 'cpoi'

    def get_queryset(self):
        return CriticalPointInfluence.objects.filter(group__in=self.request.user.groups.all())


class CriticalPointInfluenceCreateView(LoginRequiredMixin, CreateView):
    model = CriticalPointInfluence
    form_class = CriticalPointInfluenceForm
    template_name = 'cpoi/cpoi_form.html'
    success_url = reverse_lazy('cpoi:cpoi_list')
    
    def form_valid(self, form):
        form.instance.group = self.request.user.groups.first()
        messages.success(self.request, 'Critical Point of Influence created successfully!')
        return super().form_valid(form)


class CriticalPointInfluenceUpdateView(LoginRequiredMixin, UpdateView):
    model = CriticalPointInfluence
    form_class = CriticalPointInfluenceForm
    template_name = 'cpoi/cpoi_form.html'

    def get_queryset(self):
        return CriticalPointInfluence.objects.filter(group__in=self.request.user.groups.all())
    
    def get_success_url(self):
        return reverse_lazy('cpoi:cpoi_detail', kwargs={'pk': self.object.pk})
    
    def form_valid(self, form):
        messages.success(self.request, 'Critical Point of Influence updated successfully!')
        return super().form_valid(form)


class CriticalPointInfluenceDeleteView(LoginRequiredMixin, DeleteView):
    model = CriticalPointInfluence
    template_name = 'cpoi/cpoi_confirm_delete.html'
    success_url = reverse_lazy('cpoi:cpoi_list')

    def get_queryset(self):
        return CriticalPointInfluence.objects.filter(group__in=self.request.user.groups.all())
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Critical Point of Influence deleted successfully!')
        return super().delete(request, *args, **kwargs)


class GrowthPhaseListView(LoginRequiredMixin, ListView):
    model = GrowthPhase
    template_name = 'cpoi/growth_phase_list.html'
    context_object_name = 'growth_phases'

    def get_queryset(self):
        return GrowthPhase.objects.filter(group__in=self.request.user.groups.all()).order_by('name')


class GrowthPhaseDetailView(LoginRequiredMixin, DetailView):
    model = GrowthPhase
    template_name = 'cpoi/growth_phase_detail.html'
    context_object_name = 'growth_phase'

    def get_queryset(self):
        return GrowthPhase.objects.filter(group__in=self.request.user.groups.all())


class GrowthPhaseCreateView(LoginRequiredMixin, CreateView):
    model = GrowthPhase
    form_class = GrowthPhaseForm
    template_name = 'cpoi/growth_phase_form.html'
    success_url = reverse_lazy('cpoi:growth_phase_list')
    
    def form_valid(self, form):
        form.instance.group = get_user_group(self.request)
        if not form.instance.group:
            return self.form_invalid(form)
        messages.success(self.request, 'Growth phase created successfully!')
        return super().form_valid(form)


class GrowthPhaseUpdateView(LoginRequiredMixin, UpdateView):
    model = GrowthPhase
    form_class = GrowthPhaseForm
    template_name = 'cpoi/growth_phase_form.html'

    def get_queryset(self):
        return GrowthPhase.objects.filter(group__in=self.request.user.groups.all())
    
    def get_success_url(self):
        return reverse_lazy('cpoi:growth_phase_detail', kwargs={'pk': self.object.pk})
    
    def form_valid(self, form):
        messages.success(self.request, 'Growth phase updated successfully!')
        return super().form_valid(form)


class GrowthPhaseDeleteView(LoginRequiredMixin, DeleteView):
    model = GrowthPhase
    template_name = 'cpoi/growth_phase_confirm_delete.html'
    success_url = reverse_lazy('cpoi:growth_phase_list')

    def get_queryset(self):
        return GrowthPhase.objects.filter(group__in=self.request.user.groups.all())
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Growth phase deleted successfully!')
        return super().delete(request, *args, **kwargs)


class PlantHealthLevelListView(LoginRequiredMixin, ListView):
    model = PlantHealthLevel
    template_name = 'cpoi/health_level_list.html'
    context_object_name = 'health_levels'

    def get_queryset(self):
        return PlantHealthLevel.objects.filter(group__in=self.request.user.groups.all()).order_by('level')


class PlantHealthLevelDetailView(LoginRequiredMixin, DetailView):
    model = PlantHealthLevel
    template_name = 'cpoi/health_level_detail.html'
    context_object_name = 'health_level'

    def get_queryset(self):
        return PlantHealthLevel.objects.filter(group__in=self.request.user.groups.all())


class PlantHealthLevelCreateView(LoginRequiredMixin, CreateView):
    model = PlantHealthLevel
    form_class = PlantHealthLevelForm
    template_name = 'cpoi/health_level_form.html'
    success_url = reverse_lazy('cpoi:health_level_list')
    
    def form_valid(self, form):
        form.instance.group = get_user_group(self.request)
        if not form.instance.group:
            return self.form_invalid(form)
        messages.success(self.request, 'Plant health level created successfully!')
        return super().form_valid(form)


class PlantHealthLevelUpdateView(LoginRequiredMixin, UpdateView):
    model = PlantHealthLevel
    form_class = PlantHealthLevelForm
    template_name = 'cpoi/health_level_form.html'

    def get_queryset(self):
        return PlantHealthLevel.objects.filter(group__in=self.request.user.groups.all())
    
    def get_success_url(self):
        return reverse_lazy('cpoi:health_level_detail', kwargs={'pk': self.object.pk})
    
    def form_valid(self, form):
        messages.success(self.request, 'Plant health level updated successfully!')
        return super().form_valid(form)


class PlantHealthLevelDeleteView(LoginRequiredMixin, DeleteView):
    model = PlantHealthLevel
    template_name = 'cpoi/health_level_confirm_delete.html'
    success_url = reverse_lazy('cpoi:health_level_list')

    def get_queryset(self):
        return PlantHealthLevel.objects.filter(group__in=self.request.user.groups.all())
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Plant health level deleted successfully!')
        return super().delete(request, *args, **kwargs)


class MineralInteractionListView(LoginRequiredMixin, ListView):
    model = MineralInteraction
    template_name = 'cpoi/interaction_list.html'
    context_object_name = 'interactions'

    def get_queryset(self):
        return MineralInteraction.objects.filter(group__in=self.request.user.groups.all()).order_by('interaction_type', 'name')


class MineralInteractionDetailView(LoginRequiredMixin, DetailView):
    model = MineralInteraction
    template_name = 'cpoi/interaction_detail.html'
    context_object_name = 'interaction'

    def get_queryset(self):
        return MineralInteraction.objects.filter(group__in=self.request.user.groups.all())


class MineralInteractionCreateView(LoginRequiredMixin, CreateView):
    model = MineralInteraction
    form_class = MineralInteractionForm
    template_name = 'cpoi/interaction_form.html'
    success_url = reverse_lazy('cpoi:interaction_list')
    
    def form_valid(self, form):
        form.instance.group = get_user_group(self.request)
        if not form.instance.group:
            return self.form_invalid(form)
        messages.success(self.request, 'Mineral interaction created successfully!')
        return super().form_valid(form)


class MineralInteractionUpdateView(LoginRequiredMixin, UpdateView):
    model = MineralInteraction
    form_class = MineralInteractionForm
    template_name = 'cpoi/interaction_form.html'

    def get_queryset(self):
        return MineralInteraction.objects.filter(group__in=self.request.user.groups.all())
    
    def get_success_url(self):
        return reverse_lazy('cpoi:interaction_detail', kwargs={'pk': self.object.pk})
    
    def form_valid(self, form):
        messages.success(self.request, 'Mineral interaction updated successfully!')
        return super().form_valid(form)


class MineralInteractionDeleteView(LoginRequiredMixin, DeleteView):
    model = MineralInteraction
    template_name = 'cpoi/interaction_confirm_delete.html'
    success_url = reverse_lazy('cpoi:interaction_list')

    def get_queryset(self):
        return MineralInteraction.objects.filter(group__in=self.request.user.groups.all())
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Mineral interaction deleted successfully!')
        return super().delete(request, *args, **kwargs)


class ApplicationMethodListView(LoginRequiredMixin, ListView):
    model = ApplicationMethod
    template_name = 'cpoi/application_method_list.html'
    context_object_name = 'application_methods'

    def get_queryset(self):
        return ApplicationMethod.objects.filter(group__in=self.request.user.groups.all()).order_by('priority', 'name')


class ApplicationMethodDetailView(LoginRequiredMixin, DetailView):
    model = ApplicationMethod
    template_name = 'cpoi/application_method_detail.html'
    context_object_name = 'application_method'

    def get_queryset(self):
        return ApplicationMethod.objects.filter(group__in=self.request.user.groups.all())


class ApplicationMethodCreateView(LoginRequiredMixin, CreateView):
    model = ApplicationMethod
    form_class = ApplicationMethodForm
    template_name = 'cpoi/application_method_form.html'
    success_url = reverse_lazy('cpoi:application_method_list')
    
    def form_valid(self, form):
        form.instance.group = get_user_group(self.request)
        if not form.instance.group:
            return self.form_invalid(form)
        messages.success(self.request, 'Application method created successfully!')
        return super().form_valid(form)


class ApplicationMethodUpdateView(LoginRequiredMixin, UpdateView):
    model = ApplicationMethod
    form_class = ApplicationMethodForm
    template_name = 'cpoi/application_method_form.html'

    def get_queryset(self):
        return ApplicationMethod.objects.filter(group__in=self.request.user.groups.all())
    
    def get_success_url(self):
        return reverse_lazy('cpoi:application_method_detail', kwargs={'pk': self.object.pk})
    
    def form_valid(self, form):
        messages.success(self.request, 'Application method updated successfully!')
        return super().form_valid(form)


class ApplicationMethodDeleteView(LoginRequiredMixin, DeleteView):
    model = ApplicationMethod
    template_name = 'cpoi/application_method_confirm_delete.html'
    success_url = reverse_lazy('cpoi:application_method_list')

    def get_queryset(self):
        return ApplicationMethod.objects.filter(group__in=self.request.user.groups.all())
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Application method deleted successfully!')
        return super().delete(request, *args, **kwargs)


@login_required
@require_POST
def import_annual_data_view(request):
    """View to handle annual CPOI data import via UI button."""
    created_count, updated_count, error_message = import_annual_cpoi_data(request.user)
    
    if error_message:
        messages.error(request, f'Error importing annual CPOI data: {error_message}')
    else:
        messages.success(request, f'Successfully imported annual CPOI data! Created {created_count} items.')
    
    return redirect('cpoi:cpoi_list')


@login_required
@require_POST
def import_perennial_data_view(request):
    """View to handle perennial CPOI data import via UI button."""
    created_count, updated_count, error_message = import_perennial_cpoi_data(request.user)
    
    if error_message:
        messages.error(request, f'Error importing perennial CPOI data: {error_message}')
    else:
        messages.success(request, f'Successfully imported perennial CPOI data! Created {created_count} items.')
    
    return redirect('cpoi:cpoi_list')


@login_required
@require_POST
def duplicate_plant_type_view(request, pk):
    """View to handle plant type duplication including all CPOIs."""
    plant_type = get_object_or_404(PlantType, pk=pk, group__in=request.user.groups.all())
    
    try:
        # Create new plant type with "Copy of" prefix
        new_name = f"Copy of {plant_type.name}"
        
        # Ensure unique name
        counter = 1
        original_new_name = new_name
        while PlantType.objects.filter(name=new_name).exists():
            new_name = f"{original_new_name} ({counter})"
            counter += 1
        
        # Create the duplicate
        new_plant_type = PlantType.objects.create(
            name=new_name,
            category=plant_type.category,
            description=plant_type.description,
            is_annual=plant_type.is_annual,
            cpoi_notes=plant_type.cpoi_notes,
            group=request.user.groups.first()
        )
        
        # Duplicate all CPOIs
        cpoi_count = 0
        for cpoi in plant_type.criticalpointinfluence_set.all():
            CriticalPointInfluence.objects.create(
                plant_type=new_plant_type,
                name=cpoi.name,
                timing_type=cpoi.timing_type,
                timing_days_low=cpoi.timing_days_low,
                timing_days_high=cpoi.timing_days_high,
                timing_month_start=cpoi.timing_month_start,
                timing_month_end=cpoi.timing_month_end,
                timing_reference=cpoi.timing_reference,
                critical_minerals=cpoi.critical_minerals,
                purpose=cpoi.purpose,
                notes=cpoi.notes,
                order=cpoi.order,
                group=request.user.groups.first()
            )
            cpoi_count += 1
        
        messages.success(request, f'Successfully duplicated "{plant_type.name}" as "{new_plant_type.name}" with {cpoi_count} CPOIs.')
        
    except Exception as e:
        messages.error(request, f'Error duplicating plant type: {str(e)}')
    
    return redirect('cpoi:plant_type_edit', pk=new_plant_type.pk)
