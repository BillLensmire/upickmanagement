from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView, FormView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.db.models import Sum, F, ExpressionWrapper, DecimalField
import datetime

from .models import (
    FoliarDrenchProduct, FoliarDrenchCropHousePlant, FoliarDrenchRecipeHousePlant,
    FoliarDrenchRecipeItemHousePlant, FoliarDrenchScheduleHousePlant, FoliarDrenchApplicator
)
from .forms import (
    FoliarDrenchCropHousePlantForm, FoliarDrenchRecipeHousePlantForm,
    FoliarDrenchRecipeItemHousePlantForm, FoliarDrenchScheduleHousePlantForm
)
from .views import GroupRequiredMixin

# FoliarDrenchCropHousePlant Views
class FoliarDrenchCropHousePlantListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = FoliarDrenchCropHousePlant
    template_name = 'foliars/house_plant/foliar_drench_crop_house_plant_list.html'
    context_object_name = 'foliar_drench_crops'
    
    def get_queryset(self):
        queryset = FoliarDrenchCropHousePlant.objects.filter(group=self.get_group())
        
        # Filter by year if provided
        selected_year = self.request.GET.get('year')
        if selected_year and selected_year.isdigit():
            queryset = queryset.filter(year=int(selected_year))
            
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = 'House Plant Foliar Crops'
        
        # Get all available years for the dropdown
        available_years = FoliarDrenchCropHousePlant.objects.filter(group=self.get_group()).values_list('year', flat=True).distinct().order_by('-year')
        context['available_years'] = available_years
        
        # Get the selected year (if any)
        selected_year = self.request.GET.get('year')
        if selected_year and selected_year.isdigit():
            context['selected_year'] = int(selected_year)
        else:
            # If no year is selected, default to the most recent year if available
            if available_years.exists():
                context['selected_year'] = available_years.first()
        
        # get the list of recipes associated with this crop via the schedule and year
        if 'selected_year' in context:
            context['recipes'] = FoliarDrenchScheduleHousePlant.objects.filter(
                foliar_drench_crop__in=context['foliar_drench_crops'], 
                year=context['selected_year']
            )
        return context

class FoliarDrenchCropHousePlantCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = FoliarDrenchCropHousePlant
    form_class = FoliarDrenchCropHousePlantForm
    template_name = 'foliars/house_plant/foliar_drench_crop_house_plant_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('House plant crop created successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        returnto = self.request.GET.get('returnto', 'None')
        if returnto != 'None':
            return reverse(f'foliars:foliar_drench_crop_house_plant_list?returnto={returnto}')
        return reverse('foliars:foliar_drench_crop_house_plant_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = 'Add House Plant Crop'
        context['action'] = 'Create'
        return context

class FoliarDrenchCropHousePlantUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = FoliarDrenchCropHousePlant
    form_class = FoliarDrenchCropHousePlantForm
    template_name = 'foliars/house_plant/foliar_drench_crop_house_plant_form.html'
    
    def get_queryset(self):
        return FoliarDrenchCropHousePlant.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('House plant crop updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        returnto = self.request.GET.get('returnto', 'None')            
        return reverse('foliars:foliar_drench_crop_house_plant_list') + '?returnto=' + returnto
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = 'Edit House Plant Crop'
        context['action'] = 'Update'
        return context

class FoliarDrenchCropHousePlantDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = FoliarDrenchCropHousePlant
    template_name = 'foliars/house_plant/foliar_drench_crop_house_plant_confirm_delete.html'
    
    def get_queryset(self):
        return FoliarDrenchCropHousePlant.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, _('House plant crop deleted successfully.'))
        return super().delete(request, *args, **kwargs)
    
    def get_success_url(self):
        returnto = self.request.GET.get('returnto', 'None')
        if returnto != 'None':
            return reverse(f'foliars:foliar_drench_crop_house_plant_list?returnto={returnto}')
        return reverse('foliars:foliar_drench_crop_house_plant_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Delete House Plant Crop'
        return context

class FoliarDrenchCropHousePlantDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = FoliarDrenchCropHousePlant
    template_name = 'foliars/house_plant/foliar_drench_crop_house_plant_detail.html'
    context_object_name = 'foliar_drench_crop'
    
    def get_queryset(self):
        return FoliarDrenchCropHousePlant.objects.filter(group=self.get_group())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = f"House Plant Crop: {self.object.crop_name}"
        
        # Get schedules related to this crop
        crops = FoliarDrenchScheduleHousePlant.objects.filter(
            foliar_drench_crop=self.object,
            year=self.object.year,
            actual_date__isnull=True
        ).select_related('foliar_drench_recipe')
        context['schedules'] = crops
        
        return context

class FoliarDrenchCropHousePlantDuplicateView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = FoliarDrenchCropHousePlant
    
    def get_queryset(self):
        return FoliarDrenchCropHousePlant.objects.filter(group=self.get_group())
    
    def get(self, request, *args, **kwargs):
        original_crop = self.get_object()
        
        # Create a new crop with the same attributes
        new_crop = FoliarDrenchCropHousePlant(
            group=self.get_group(),
            crop_name=f"Copy of {original_crop.crop_name}",
            description=original_crop.description,
            pot_diameter=original_crop.pot_diameter,
            pot_height=original_crop.pot_height,
            year=datetime.datetime.now().year
        )
        new_crop.save()
        
        messages.success(request, _(f'House plant crop duplicated successfully. You can now edit the copy.'))
        returnto = self.request.GET.get('returnto', 'None')
        if returnto != 'None':
            return redirect(f'foliars:foliar_drench_crop_house_plant_update?returnto={returnto}', pk=new_crop.pk)
        return redirect('foliars:foliar_drench_crop_house_plant_update', pk=new_crop.pk)


# FoliarDrenchRecipeHousePlant Views
class FoliarDrenchRecipeHousePlantListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = FoliarDrenchRecipeHousePlant
    template_name = 'foliars/house_plant/foliar_drench_recipe_house_plant_list.html'
    context_object_name = 'foliar_drench_recipes'
    
    def get_queryset(self):
        queryset = FoliarDrenchRecipeHousePlant.objects.filter(group=self.get_group())
        
        # Filter by year if provided
        selected_year = self.request.GET.get('year')
        if selected_year and selected_year.isdigit():
            queryset = queryset.filter(year=int(selected_year))
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = 'House Plant Foliar Recipes'
        
        # Get all available years for the dropdown
        available_years = FoliarDrenchRecipeHousePlant.objects.filter(
            group=self.get_group()
        ).values_list('year', flat=True).distinct().order_by('-year')
        context['available_years'] = available_years
        
        # Get the selected year (if any)
        selected_year = self.request.GET.get('year')
        if selected_year and selected_year.isdigit():
            context['selected_year'] = int(selected_year)
        else:
            # If no year is selected, default to the most recent year if available
            if available_years.exists():
                context['selected_year'] = available_years.first()
        
        return context

class FoliarDrenchRecipeHousePlantCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = FoliarDrenchRecipeHousePlant
    form_class = FoliarDrenchRecipeHousePlantForm
    template_name = 'foliars/house_plant/foliar_drench_recipe_house_plant_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('House plant recipe created successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('foliars:foliar_drench_recipe_house_plant_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = 'Add House Plant Recipe'
        context['action'] = 'Create'
        return context

class FoliarDrenchRecipeHousePlantUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = FoliarDrenchRecipeHousePlant
    form_class = FoliarDrenchRecipeHousePlantForm
    template_name = 'foliars/house_plant/foliar_drench_recipe_house_plant_form.html'
    
    def get_queryset(self):
        return FoliarDrenchRecipeHousePlant.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('House plant recipe updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('foliars:foliar_drench_recipe_house_plant_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = 'Edit House Plant Recipe'
        context['action'] = 'Update'
        return context

class FoliarDrenchRecipeHousePlantDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = FoliarDrenchRecipeHousePlant
    template_name = 'foliars/house_plant/foliar_drench_recipe_house_plant_confirm_delete.html'
    
    def get_queryset(self):
        return FoliarDrenchRecipeHousePlant.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, _('House plant recipe deleted successfully.'))
        return super().delete(request, *args, **kwargs)
    
    def get_success_url(self):
        returnto = self.request.GET.get('returnto', 'None')
        if returnto == 'reminders':
            return reverse('reminders:reminder_list')
        return reverse('foliars:foliar_drench_recipe_house_plant_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = 'Delete House Plant Recipe'
        context['foliar_drench_recipe'] = self.get_object()
        return context

class FoliarDrenchRecipeHousePlantDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = FoliarDrenchRecipeHousePlant
    template_name = 'foliars/house_plant/foliar_drench_recipe_house_plant_detail.html'
    context_object_name = 'foliar_drench_recipe'
    
    def get_queryset(self):
        return FoliarDrenchRecipeHousePlant.objects.filter(group=self.get_group())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = f"House Plant Recipe: {self.object.name}"
        
        # Get recipe items
        context['recipe_items'] = FoliarDrenchRecipeItemHousePlant.objects.filter(
            foliar_drench_recipe=self.object
        ).select_related('foliar_drench_product')
        
        # Get schedules that use this recipe
        context['schedules'] = FoliarDrenchScheduleHousePlant.objects.filter(
            foliar_drench_recipe=self.object,
            year=self.object.year,
            actual_date__isnull=True
        ).select_related('foliar_drench_crop')
        
        return context

class FoliarDrenchRecipeHousePlantDuplicateView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = FoliarDrenchRecipeHousePlant
    
    def get_queryset(self):
        return FoliarDrenchRecipeHousePlant.objects.filter(group=self.get_group())
    
    def get(self, request, *args, **kwargs):
        original_recipe = self.get_object()
        
        # Create a new recipe with the same attributes
        new_recipe = FoliarDrenchRecipeHousePlant(
            group=self.get_group(),
            name=f"Copy of {original_recipe.name}",
            description=original_recipe.description,
            year=datetime.datetime.now().year
        )
        new_recipe.save()
        
        # Copy recipe items
        original_items = FoliarDrenchRecipeItemHousePlant.objects.filter(foliar_drench_recipe=original_recipe)
        for item in original_items:
            new_item = FoliarDrenchRecipeItemHousePlant(
                foliar_drench_recipe=new_recipe,
                foliar_drench_product=item.foliar_drench_product,
                rate_per_gallon=item.rate_per_gallon,
                rate_unit=item.rate_unit
            )
            new_item.save()
        
        messages.success(request, _(f'House plant recipe duplicated successfully. You can now edit the copy.'))
        returnto = self.request.GET.get('returnto', 'None')
        if returnto == 'reminders':
            return redirect('reminders:reminder_list')
        return redirect('foliars:foliar_drench_recipe_house_plant_update', pk=new_recipe.pk)


# FoliarDrenchRecipeItemHousePlant Views
class FoliarDrenchRecipeItemHousePlantCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = FoliarDrenchRecipeItemHousePlant
    form_class = FoliarDrenchRecipeItemHousePlantForm
    template_name = 'foliars/house_plant/foliar_drench_recipe_item_house_plant_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def dispatch(self, request, *args, **kwargs):
        self.recipe = get_object_or_404(FoliarDrenchRecipeHousePlant, pk=kwargs['recipe_id'], group=self.get_group())
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        form.instance.foliar_drench_recipe = self.recipe
        messages.success(self.request, _('Recipe item added successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('foliars:foliar_drench_recipe_house_plant_detail', kwargs={'pk': self.recipe.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = f'Add Item to {self.recipe.name}'
        context['recipe'] = self.recipe
        context['action'] = 'Create'
        return context

class FoliarDrenchRecipeItemHousePlantUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = FoliarDrenchRecipeItemHousePlant
    form_class = FoliarDrenchRecipeItemHousePlantForm
    template_name = 'foliars/house_plant/foliar_drench_recipe_item_house_plant_form.html'
    
    def get_queryset(self):
        return FoliarDrenchRecipeItemHousePlant.objects.filter(
            foliar_drench_recipe__group=self.get_group()
        )
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Recipe item updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('foliars:foliar_drench_recipe_house_plant_detail', 
                      kwargs={'pk': self.object.foliar_drench_recipe.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = f'Edit Recipe Item'
        context['recipe'] = self.object.foliar_drench_recipe
        context['action'] = 'Update'
        return context

class FoliarDrenchRecipeItemHousePlantDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = FoliarDrenchRecipeItemHousePlant
    template_name = 'foliars/house_plant/foliar_drench_recipe_item_house_plant_confirm_delete.html'
    
    def get_queryset(self):
        return FoliarDrenchRecipeItemHousePlant.objects.filter(
            foliar_drench_recipe__group=self.get_group()
        )
    
    def get_success_url(self):
        returnto = self.request.GET.get('returnto', 'None')
        if returnto == 'reminders':
            return reverse('reminders:reminder_list')
        return reverse('foliars:foliar_drench_recipe_house_plant_detail', 
                      kwargs={'pk': self.object.foliar_drench_recipe.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = 'Delete Recipe Item'
        return context


# FoliarDrenchScheduleHousePlant Views
class FoliarDrenchScheduleHousePlantListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = FoliarDrenchScheduleHousePlant
    template_name = 'foliars/house_plant/foliar_drench_schedule_house_plant_list.html'
    context_object_name = 'foliar_drench_schedules'
    
    def get_queryset(self):
        show_completed = self.request.GET.get('show_completed', False) == 'true'
        queryset = FoliarDrenchScheduleHousePlant.objects.filter(group=self.get_group())
        year_filter = self.request.GET.get('year', None)
        
        if year_filter and year_filter.isdigit():
            queryset = queryset.filter(year=int(year_filter))
        
        if not show_completed:
            queryset = queryset.filter(actual_date__isnull=True)
            
        return queryset.order_by('scheduled_date')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = 'House Plant Foliar Schedules'
        
        # Get all available years for filtering
        available_years = FoliarDrenchScheduleHousePlant.objects.filter(
            group=self.get_group()
        ).values_list('year', flat=True).distinct().order_by('-year')
        context['available_years'] = available_years
        
        # Get selected year
        year_filter = self.request.GET.get('year', None)
        if year_filter and year_filter.isdigit():
            context['selected_year'] = int(year_filter)
        elif available_years.exists():
            context['selected_year'] = available_years.first()
        
        # Group recipes by name and sum acres
        recipe_areas = {}
        for schedule in context['foliar_drench_schedules']:
            recipe_name = schedule.foliar_drench_recipe.name
            if recipe_name not in recipe_areas:
                recipe_areas[recipe_name] = {
                    'recipe': schedule.foliar_drench_recipe,
                    'area': 0,
                    'count': 0
                }
            recipe_areas[recipe_name]['area'] += schedule.foliar_drench_crop.surface_area()
            recipe_areas[recipe_name]['count'] += 1
        
        # Convert the dictionary to a list for the template
        context['recipe_areas'] = [{
            'name': k,
            'recipe': v['recipe'],
            'area': v['area'],
            'count': v['count']
        } for k, v in recipe_areas.items()]
        
        # Add show_completed filter options
        context['show_completed'] = self.request.GET.get('show_completed', False) == 'true'
        
        return context

class FoliarDrenchScheduleHousePlantCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = FoliarDrenchScheduleHousePlant
    form_class = FoliarDrenchScheduleHousePlantForm
    template_name = 'foliars/house_plant/foliar_drench_schedule_house_plant_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('House plant foliar schedule created successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        returnto = self.request.GET.get('returnto', 'None')
        if returnto == 'reminders':
            return reverse('reminders:reminder_list')
        return reverse('foliars:foliar_drench_schedule_house_plant_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = 'Add House Plant Foliar Schedule'
        context['action'] = 'Create'
        return context

class FoliarDrenchScheduleHousePlantUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = FoliarDrenchScheduleHousePlant
    form_class = FoliarDrenchScheduleHousePlantForm
    template_name = 'foliars/house_plant/foliar_drench_schedule_house_plant_form.html'
    
    def get_queryset(self):
        return FoliarDrenchScheduleHousePlant.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('House plant foliar schedule updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        returnto = self.request.GET.get('returnto', 'None')
        if returnto == 'reminders':
            return reverse('reminders:reminder_list')
        return reverse('foliars:foliar_drench_schedule_house_plant_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = 'Edit House Plant Foliar Schedule'
        context['action'] = 'Update'
        return context

class FoliarDrenchScheduleHousePlantDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = FoliarDrenchScheduleHousePlant
    template_name = 'foliars/house_plant/foliar_drench_schedule_house_plant_confirm_delete.html'
    
    def get_queryset(self):
        return FoliarDrenchScheduleHousePlant.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, _('House plant foliar schedule deleted successfully.'))
        return super().delete(request, *args, **kwargs)
    
    def get_success_url(self):
        returnto = self.request.GET.get('returnto', 'None')
        if returnto == 'reminders':
            return reverse('reminders:reminder_list')
        return reverse('foliars:foliar_drench_schedule_house_plant_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Delete House Plant Foliar Schedule'
        context['returnto'] = self.request.GET.get('returnto', 'None')
        return context

class FoliarDrenchScheduleHousePlantDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = FoliarDrenchScheduleHousePlant
    template_name = 'foliars/house_plant/foliar_drench_schedule_house_plant_detail.html'
    context_object_name = 'foliar_drench_schedule'
    
    def get_queryset(self):
        return FoliarDrenchScheduleHousePlant.objects.filter(group=self.get_group())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = f"House Plant Foliar Schedule: {self.object.foliar_drench_crop.crop_name}"
        
        # Get recipe items
        context['recipe_items'] = FoliarDrenchRecipeItemHousePlant.objects.filter(
            foliar_drench_recipe=self.object.foliar_drench_recipe
        ).select_related('foliar_drench_product')
        
        return context

class FoliarDrenchScheduleHousePlantDuplicateView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = FoliarDrenchScheduleHousePlant
    
    def get_queryset(self):
        return FoliarDrenchScheduleHousePlant.objects.filter(group=self.get_group())
    
    def get(self, request, *args, **kwargs):
        original_schedule = self.get_object()
        
        # Create a new schedule with the same attributes
        new_schedule = FoliarDrenchScheduleHousePlant(
            group=self.get_group(),
            foliar_drench_crop=original_schedule.foliar_drench_crop,
            foliar_drench_recipe=original_schedule.foliar_drench_recipe,
            foliar_drench_applicator=original_schedule.foliar_drench_applicator,
            water_required_for_application=original_schedule.water_required_for_application,
            scheduled_date=original_schedule.scheduled_date,
            repeat=original_schedule.repeat,
            year=datetime.datetime.now().year
        )
        new_schedule.save()
        
        messages.success(request, _(f'House plant foliar schedule duplicated successfully. You can now edit the copy.'))
        return redirect('foliars:foliar_drench_schedule_house_plant_update', pk=new_schedule.pk)
