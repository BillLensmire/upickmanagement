from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.http import HttpResponseRedirect
from django.db.models import Sum, Count
from datetime import datetime

from .models import (
    SoilMixIngredient, SoilMixRecipe, SoilMixRecipeItem, SoilMixBatch,
    TrayType, TrayInventory, GrowRoomZone, GrowRoomEquipment,
    SeedingPlan, SeedingBatch, IngredientInventory, WateringSchedule
)
from .forms import (
    SoilMixIngredientForm, SoilMixRecipeForm, SoilMixRecipeItemForm, SoilMixBatchForm,
    TrayTypeForm, TrayInventoryForm, GrowRoomZoneForm, GrowRoomEquipmentForm,
    SeedingPlanForm, SeedingBatchForm, IngredientInventoryForm, WateringScheduleForm
)


class GroupRequiredMixin:
    """Mixin to ensure that the user is in the correct group"""
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('authentication:login')
        
        if not request.user.groups.exists():
            messages.error(request, _('You must be assigned to a group to access this page.'))
            return redirect('home')
        
        return super().dispatch(request, *args, **kwargs)
    
    def get_group(self):
        """Get the group of the current user"""
        return self.request.user.groups.first()


# Dashboard View
class GrowRoomDashboardView(LoginRequiredMixin, GroupRequiredMixin, TemplateView):
    template_name = 'growroom/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Grow Room Dashboard'
        group = self.get_group()
        
        # Active batches
        context['active_batches'] = SeedingBatch.objects.filter(
            group=group
        ).exclude(status__in=['TRANSPLANTED', 'FAILED']).order_by('seeding_date')[:10]
        
        # Upcoming seeding plans
        context['upcoming_plans'] = SeedingPlan.objects.filter(
            group=group,
            status='PLANNED'
        ).order_by('seeding_date')[:10]
        
        # Zone summary
        context['zones'] = GrowRoomZone.objects.filter(group=group, is_active=True)
        
        # Low inventory ingredients
        context['low_inventory'] = IngredientInventory.objects.filter(
            group=group
        ).select_related('ingredient')
        
        return context


# SoilMixIngredient Views
class IngredientListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = SoilMixIngredient
    template_name = 'growroom/ingredient_list.html'
    context_object_name = 'ingredients'
    
    def get_queryset(self):
        queryset = SoilMixIngredient.objects.filter(group=self.get_group())
        show_retired = self.request.GET.get('show_retired', False) == 'true'
        if not show_retired:
            queryset = queryset.filter(retired=False)
        return queryset.order_by('category', 'name')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Soil Mix Ingredients'
        context['show_retired'] = self.request.GET.get('show_retired', False) == 'true'
        return context


class IngredientCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = SoilMixIngredient
    form_class = SoilMixIngredientForm
    template_name = 'growroom/ingredient_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Ingredient created successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:ingredient_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Add Ingredient'
        context['submit_text'] = 'Create'
        return context


class IngredientUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = SoilMixIngredient
    form_class = SoilMixIngredientForm
    template_name = 'growroom/ingredient_form.html'
    
    def get_queryset(self):
        return SoilMixIngredient.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Ingredient updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:ingredient_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Update Ingredient: {self.object.name}'
        context['submit_text'] = 'Update'
        return context


class IngredientDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = SoilMixIngredient
    template_name = 'growroom/ingredient_confirm_delete.html'
    success_url = reverse_lazy('growroom:ingredient_list')
    
    def get_queryset(self):
        return SoilMixIngredient.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, _('Ingredient deleted successfully.'))
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Delete Ingredient: {self.object.name}'
        return context


class IngredientDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = SoilMixIngredient
    template_name = 'growroom/ingredient_detail.html'
    context_object_name = 'ingredient'
    
    def get_queryset(self):
        return SoilMixIngredient.objects.filter(group=self.get_group())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Ingredient: {self.object.name}'
        return context


# SoilMixRecipe Views
class RecipeListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = SoilMixRecipe
    template_name = 'growroom/recipe_list.html'
    context_object_name = 'recipes'
    
    def get_queryset(self):
        queryset = SoilMixRecipe.objects.filter(group=self.get_group())
        show_inactive = self.request.GET.get('show_inactive', False) == 'true'
        if not show_inactive:
            queryset = queryset.filter(is_active=True)
        return queryset.prefetch_related('items__ingredient').order_by('name')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Soil Mix Recipes'
        context['show_inactive'] = self.request.GET.get('show_inactive', False) == 'true'
        return context


class RecipeCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = SoilMixRecipe
    form_class = SoilMixRecipeForm
    template_name = 'growroom/recipe_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Recipe created successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:recipe_detail', kwargs={'pk': self.object.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Create Soil Mix Recipe'
        context['submit_text'] = 'Create'
        return context


class RecipeUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = SoilMixRecipe
    form_class = SoilMixRecipeForm
    template_name = 'growroom/recipe_form.html'
    
    def get_queryset(self):
        return SoilMixRecipe.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Recipe updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:recipe_detail', kwargs={'pk': self.object.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Update Recipe: {self.object.name}'
        context['submit_text'] = 'Update'
        return context


class RecipeDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = SoilMixRecipe
    template_name = 'growroom/recipe_confirm_delete.html'
    success_url = reverse_lazy('growroom:recipe_list')
    
    def get_queryset(self):
        return SoilMixRecipe.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, _('Recipe deleted successfully.'))
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Delete Recipe: {self.object.name}'
        return context


class RecipeDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = SoilMixRecipe
    template_name = 'growroom/recipe_detail.html'
    context_object_name = 'recipe'
    
    def get_queryset(self):
        return SoilMixRecipe.objects.filter(group=self.get_group())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Recipe: {self.object.name}'
        context['recipe_items'] = self.object.items.all().select_related('ingredient')
        return context


class RecipeDuplicateView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = SoilMixRecipe
    
    def get_queryset(self):
        return SoilMixRecipe.objects.filter(group=self.get_group())
    
    def get(self, request, *args, **kwargs):
        original = self.get_object()
        
        new_recipe = SoilMixRecipe(
            group=self.get_group(),
            name=f"Copy of {original.name}",
            description=original.description,
            batch_volume=original.batch_volume,
            batch_unit=original.batch_unit,
            notes=original.notes,
            is_active=True
        )
        new_recipe.save()
        
        for item in original.items.all():
            SoilMixRecipeItem.objects.create(
                recipe=new_recipe,
                ingredient=item.ingredient,
                quantity=item.quantity,
                quantity_unit=item.quantity_unit,
                notes=item.notes
            )
        
        messages.success(request, _('Recipe duplicated successfully.'))
        return redirect('growroom:recipe_update', pk=new_recipe.pk)


# Recipe Item Views
class RecipeItemCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = SoilMixRecipeItem
    form_class = SoilMixRecipeItemForm
    template_name = 'growroom/recipe_item_form.html'
    
    def dispatch(self, request, *args, **kwargs):
        self.recipe = get_object_or_404(SoilMixRecipe, pk=self.kwargs['recipe_id'], group=self.get_group())
        return super().dispatch(request, *args, **kwargs)
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        kwargs['recipe'] = self.recipe
        return kwargs
    
    def form_valid(self, form):
        form.instance.recipe = self.recipe
        messages.success(self.request, _('Ingredient added to recipe.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:recipe_detail', kwargs={'pk': self.recipe.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Add Ingredient to: {self.recipe.name}'
        context['recipe'] = self.recipe
        context['submit_text'] = 'Add'
        return context


class RecipeItemUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = SoilMixRecipeItem
    form_class = SoilMixRecipeItemForm
    template_name = 'growroom/recipe_item_form.html'
    
    def get_queryset(self):
        return SoilMixRecipeItem.objects.filter(recipe__group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        kwargs['recipe'] = self.object.recipe
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Recipe ingredient updated.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:recipe_detail', kwargs={'pk': self.object.recipe.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Update: {self.object.ingredient.name}'
        context['recipe'] = self.object.recipe
        context['submit_text'] = 'Update'
        return context


class RecipeItemDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = SoilMixRecipeItem
    template_name = 'growroom/recipe_item_confirm_delete.html'
    
    def get_queryset(self):
        return SoilMixRecipeItem.objects.filter(recipe__group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        recipe = self.object.recipe
        messages.success(self.request, _('Ingredient removed from recipe.'))
        self.object.delete()
        return HttpResponseRedirect(reverse_lazy('growroom:recipe_detail', kwargs={'pk': recipe.pk}))
    
    def get_success_url(self):
        return reverse_lazy('growroom:recipe_detail', kwargs={'pk': self.object.recipe.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Remove: {self.object.ingredient.name}'
        context['recipe'] = self.object.recipe
        return context


# TrayType Views
class TrayTypeListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = TrayType
    template_name = 'growroom/tray_type_list.html'
    context_object_name = 'tray_types'
    
    def get_queryset(self):
        queryset = TrayType.objects.filter(group=self.get_group())
        show_inactive = self.request.GET.get('show_inactive', False) == 'true'
        if not show_inactive:
            queryset = queryset.filter(is_active=True)
        return queryset.order_by('cell_count', 'name')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Tray Types'
        context['show_inactive'] = self.request.GET.get('show_inactive', False) == 'true'
        return context


class TrayTypeCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = TrayType
    form_class = TrayTypeForm
    template_name = 'growroom/tray_type_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Tray type created successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:tray_type_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Add Tray Type'
        context['submit_text'] = 'Create'
        return context


class TrayTypeUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = TrayType
    form_class = TrayTypeForm
    template_name = 'growroom/tray_type_form.html'
    
    def get_queryset(self):
        return TrayType.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Tray type updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:tray_type_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Update Tray Type: {self.object.name}'
        context['submit_text'] = 'Update'
        return context


class TrayTypeDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = TrayType
    template_name = 'growroom/tray_type_confirm_delete.html'
    success_url = reverse_lazy('growroom:tray_type_list')
    
    def get_queryset(self):
        return TrayType.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, _('Tray type deleted successfully.'))
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Delete Tray Type: {self.object.name}'
        return context


class TrayTypeDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = TrayType
    template_name = 'growroom/tray_type_detail.html'
    context_object_name = 'tray_type'
    
    def get_queryset(self):
        return TrayType.objects.filter(group=self.get_group())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Tray Type: {self.object.name}'
        return context


# GrowRoomZone Views
class ZoneListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = GrowRoomZone
    template_name = 'growroom/zone_list.html'
    context_object_name = 'zones'
    
    def get_queryset(self):
        queryset = GrowRoomZone.objects.filter(group=self.get_group())
        show_inactive = self.request.GET.get('show_inactive', False) == 'true'
        if not show_inactive:
            queryset = queryset.filter(is_active=True)
        return queryset.order_by('zone_type', 'name')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Grow Room Zones'
        context['show_inactive'] = self.request.GET.get('show_inactive', False) == 'true'
        return context


class ZoneCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = GrowRoomZone
    form_class = GrowRoomZoneForm
    template_name = 'growroom/zone_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Zone created successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:zone_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Add Grow Room Zone'
        context['submit_text'] = 'Create'
        return context


class ZoneUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = GrowRoomZone
    form_class = GrowRoomZoneForm
    template_name = 'growroom/zone_form.html'
    
    def get_queryset(self):
        return GrowRoomZone.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Zone updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:zone_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Update Zone: {self.object.name}'
        context['submit_text'] = 'Update'
        return context


class ZoneDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = GrowRoomZone
    template_name = 'growroom/zone_confirm_delete.html'
    success_url = reverse_lazy('growroom:zone_list')
    
    def get_queryset(self):
        return GrowRoomZone.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, _('Zone deleted successfully.'))
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Delete Zone: {self.object.name}'
        return context


class ZoneDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = GrowRoomZone
    template_name = 'growroom/zone_detail.html'
    context_object_name = 'zone'
    
    def get_queryset(self):
        return GrowRoomZone.objects.filter(group=self.get_group())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Zone: {self.object.name}'
        context['current_batches'] = self.object.current_batches.exclude(
            status__in=['TRANSPLANTED', 'FAILED']
        )
        context['equipment'] = self.object.equipment.filter(is_active=True)
        return context


# SeedingPlan Views
class SeedingPlanListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = SeedingPlan
    template_name = 'growroom/seeding_plan_list.html'
    context_object_name = 'seeding_plans'
    
    def get_queryset(self):
        queryset = SeedingPlan.objects.filter(group=self.get_group())
        
        year = self.request.GET.get('year')
        if year and year.isdigit():
            queryset = queryset.filter(year=int(year))
        else:
            queryset = queryset.filter(year=datetime.now().year)
        
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        return queryset.select_related('variety', 'tray_type').order_by('seeding_date')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Seeding Plans'
        
        available_years = SeedingPlan.objects.filter(
            group=self.get_group()
        ).values_list('year', flat=True).distinct().order_by('-year')
        context['available_years'] = available_years
        
        year = self.request.GET.get('year')
        if year and year.isdigit():
            context['selected_year'] = int(year)
        else:
            context['selected_year'] = datetime.now().year
        
        context['selected_status'] = self.request.GET.get('status', '')
        context['status_choices'] = SeedingPlan.STATUS_CHOICES
        
        return context


class SeedingPlanCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = SeedingPlan
    form_class = SeedingPlanForm
    template_name = 'growroom/seeding_plan_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Seeding plan created successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:seeding_plan_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Create Seeding Plan'
        context['submit_text'] = 'Create'
        return context


class SeedingPlanUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = SeedingPlan
    form_class = SeedingPlanForm
    template_name = 'growroom/seeding_plan_form.html'
    
    def get_queryset(self):
        return SeedingPlan.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Seeding plan updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:seeding_plan_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Update Seeding Plan: {self.object.variety.variety_name}'
        context['submit_text'] = 'Update'
        return context


class SeedingPlanDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = SeedingPlan
    template_name = 'growroom/seeding_plan_confirm_delete.html'
    success_url = reverse_lazy('growroom:seeding_plan_list')
    
    def get_queryset(self):
        return SeedingPlan.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, _('Seeding plan deleted successfully.'))
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Delete Seeding Plan: {self.object.variety.variety_name}'
        return context


class SeedingPlanDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = SeedingPlan
    template_name = 'growroom/seeding_plan_detail.html'
    context_object_name = 'plan'
    
    def get_queryset(self):
        return SeedingPlan.objects.filter(group=self.get_group())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Seeding Plan: {self.object.variety.variety_name}'
        context['batches'] = self.object.batches.all().order_by('-seeding_date')
        return context


# SeedingBatch Views
class BatchListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = SeedingBatch
    template_name = 'growroom/batch_list.html'
    context_object_name = 'batches'
    
    def get_queryset(self):
        queryset = SeedingBatch.objects.filter(group=self.get_group())
        
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        else:
            show_completed = self.request.GET.get('show_completed', False) == 'true'
            if not show_completed:
                queryset = queryset.exclude(status__in=['TRANSPLANTED', 'FAILED'])
        
        return queryset.select_related('variety', 'tray_type', 'current_zone').order_by('-seeding_date')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Seeding Batches'
        context['selected_status'] = self.request.GET.get('status', '')
        context['show_completed'] = self.request.GET.get('show_completed', False) == 'true'
        context['status_choices'] = SeedingBatch.STATUS_CHOICES
        return context


class BatchCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = SeedingBatch
    form_class = SeedingBatchForm
    template_name = 'growroom/batch_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Seeding batch created successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:batch_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Create Seeding Batch'
        context['submit_text'] = 'Create'
        return context


class BatchUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = SeedingBatch
    form_class = SeedingBatchForm
    template_name = 'growroom/batch_form.html'
    
    def get_queryset(self):
        return SeedingBatch.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Seeding batch updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:batch_detail', kwargs={'pk': self.object.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Update Batch: {self.object.batch_code}'
        context['submit_text'] = 'Update'
        return context


class BatchDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = SeedingBatch
    template_name = 'growroom/batch_confirm_delete.html'
    success_url = reverse_lazy('growroom:batch_list')
    
    def get_queryset(self):
        return SeedingBatch.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, _('Seeding batch deleted successfully.'))
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Delete Batch: {self.object.batch_code}'
        return context


class BatchDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = SeedingBatch
    template_name = 'growroom/batch_detail.html'
    context_object_name = 'batch'
    
    def get_queryset(self):
        return SeedingBatch.objects.filter(group=self.get_group())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Batch: {self.object.batch_code}'
        return context


# Equipment Views
class EquipmentListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = GrowRoomEquipment
    template_name = 'growroom/equipment_list.html'
    context_object_name = 'equipment_list'
    
    def get_queryset(self):
        queryset = GrowRoomEquipment.objects.filter(group=self.get_group())
        show_inactive = self.request.GET.get('show_inactive', False) == 'true'
        if not show_inactive:
            queryset = queryset.filter(is_active=True)
        return queryset.select_related('zone').order_by('equipment_type', 'name')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Grow Room Equipment'
        context['show_inactive'] = self.request.GET.get('show_inactive', False) == 'true'
        return context


class EquipmentCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = GrowRoomEquipment
    form_class = GrowRoomEquipmentForm
    template_name = 'growroom/equipment_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Equipment added successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:equipment_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Add Equipment'
        context['submit_text'] = 'Create'
        return context


class EquipmentUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = GrowRoomEquipment
    form_class = GrowRoomEquipmentForm
    template_name = 'growroom/equipment_form.html'
    
    def get_queryset(self):
        return GrowRoomEquipment.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Equipment updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:equipment_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Update Equipment: {self.object.name}'
        context['submit_text'] = 'Update'
        return context


class EquipmentDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = GrowRoomEquipment
    template_name = 'growroom/equipment_confirm_delete.html'
    success_url = reverse_lazy('growroom:equipment_list')
    
    def get_queryset(self):
        return GrowRoomEquipment.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, _('Equipment deleted successfully.'))
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Delete Equipment: {self.object.name}'
        return context


class EquipmentDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = GrowRoomEquipment
    template_name = 'growroom/equipment_detail.html'
    context_object_name = 'equipment'
    
    def get_queryset(self):
        return GrowRoomEquipment.objects.filter(group=self.get_group())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Equipment: {self.object.name}'
        return context


# Inventory Views
class IngredientInventoryListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = IngredientInventory
    template_name = 'growroom/ingredient_inventory_list.html'
    context_object_name = 'inventory_items'
    
    def get_queryset(self):
        return IngredientInventory.objects.filter(
            group=self.get_group()
        ).select_related('ingredient').order_by('ingredient__name')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Ingredient Inventory'
        return context


class IngredientInventoryCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = IngredientInventory
    form_class = IngredientInventoryForm
    template_name = 'growroom/ingredient_inventory_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Inventory item added.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:ingredient_inventory_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Add Inventory Item'
        context['submit_text'] = 'Add'
        return context


class IngredientInventoryUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = IngredientInventory
    form_class = IngredientInventoryForm
    template_name = 'growroom/ingredient_inventory_form.html'
    
    def get_queryset(self):
        return IngredientInventory.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Inventory updated.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:ingredient_inventory_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Update Inventory: {self.object.ingredient.name}'
        context['submit_text'] = 'Update'
        return context


class IngredientInventoryDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = IngredientInventory
    template_name = 'growroom/ingredient_inventory_confirm_delete.html'
    success_url = reverse_lazy('growroom:ingredient_inventory_list')
    
    def get_queryset(self):
        return IngredientInventory.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, _('Inventory item removed.'))
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Remove: {self.object.ingredient.name}'
        return context


# Tray Inventory Views
class TrayInventoryListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = TrayInventory
    template_name = 'growroom/tray_inventory_list.html'
    context_object_name = 'inventory_items'
    
    def get_queryset(self):
        return TrayInventory.objects.filter(
            group=self.get_group()
        ).select_related('tray_type').order_by('tray_type__name')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Tray Inventory'
        return context


class TrayInventoryCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = TrayInventory
    form_class = TrayInventoryForm
    template_name = 'growroom/tray_inventory_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Tray inventory added.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:tray_inventory_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Add Tray Inventory'
        context['submit_text'] = 'Add'
        return context


class TrayInventoryUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = TrayInventory
    form_class = TrayInventoryForm
    template_name = 'growroom/tray_inventory_form.html'
    
    def get_queryset(self):
        return TrayInventory.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Tray inventory updated.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:tray_inventory_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Update: {self.object.tray_type.name}'
        context['submit_text'] = 'Update'
        return context


class TrayInventoryDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = TrayInventory
    template_name = 'growroom/tray_inventory_confirm_delete.html'
    success_url = reverse_lazy('growroom:tray_inventory_list')
    
    def get_queryset(self):
        return TrayInventory.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, _('Tray inventory removed.'))
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Remove: {self.object.tray_type.name}'
        return context


# Soil Mix Batch Views
class SoilMixBatchListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = SoilMixBatch
    template_name = 'growroom/soil_mix_batch_list.html'
    context_object_name = 'batches'
    
    def get_queryset(self):
        return SoilMixBatch.objects.filter(
            group=self.get_group()
        ).select_related('recipe').order_by('-batch_date')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Soil Mix Batches'
        return context


class SoilMixBatchCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = SoilMixBatch
    form_class = SoilMixBatchForm
    template_name = 'growroom/soil_mix_batch_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Soil mix batch recorded.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('growroom:soil_mix_batch_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Record Soil Mix Batch'
        context['submit_text'] = 'Save'
        return context


class SoilMixBatchDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = SoilMixBatch
    template_name = 'growroom/soil_mix_batch_confirm_delete.html'
    success_url = reverse_lazy('growroom:soil_mix_batch_list')
    
    def get_queryset(self):
        return SoilMixBatch.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, _('Soil mix batch deleted.'))
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Delete Batch: {self.object}'
        return context
