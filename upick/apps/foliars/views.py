from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView, FormView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.db.models.functions import Lower
from django.utils.translation import gettext_lazy as _
from django.http import HttpResponseRedirect
from django.db.models import Sum, F, ExpressionWrapper, DecimalField, Case, When, Value, CharField
from django.db.models.functions import Coalesce
from decimal import Decimal

from .models import FoliarDrenchProduct, FoliarDrenchCrop, FoliarDrenchRecipe, FoliarDrenchRecipeItem, FoliarDrenchInventory, FoliarDrenchSchedule, FoliarDrenchApplicator, WaterMode
from .forms import FoliarProductForm, FoliarDrenchCropForm, FoliarDrenchRecipeForm, FoliarDrenchRecipeItemForm, FoliarDrenchInventoryForm, FoliarDrenchScheduleForm, FoliarDrenchApplicatorForm, FoliarDrenchScheduleImportForm, FoliarDrenchRecipeImportForm
import json
import datetime
from django.http import HttpResponse
from django.views import View
from apps.planning.models import Supplier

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

# FoliarProduct Views
class FoliarProductListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = FoliarDrenchProduct
    template_name = 'foliars/foliar_product_list.html'
    context_object_name = 'foliar_products'
    
    def get_queryset(self):
        show_retired = self.request.GET.get('show_retired', False) == 'true'
        sort_by = self.request.GET.get('sort_by', 'product_name')
        sort_direction = self.request.GET.get('sort_direction', 'asc')
        
        # Validate sort_by parameter
        if sort_by not in ['product_name', 'supplier']:
            sort_by = 'product_name'  # Default to product_name if invalid
            
        queryset = FoliarDrenchProduct.objects.filter(group=self.get_group())
        
        if not show_retired:
            queryset = queryset.filter(retired=False)
        
        # Handle sorting by supplier which is a foreign key
        order_by_field = sort_by
        if sort_by == 'supplier':
            order_by_field = 'supplier__name'
            
        # Apply sort direction
        if sort_direction == 'desc':
            order_by_field = f'-{order_by_field}'
            
        queryset = queryset.order_by(order_by_field)
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Foliar Products'
        context['show_retired'] = self.request.GET.get('show_retired', False) == 'true'
        
        # Add sorting information to context for template usage
        context['sort_by'] = self.request.GET.get('sort_by', 'product_name')
        context['sort_direction'] = self.request.GET.get('sort_direction', 'asc')
        return context

class FoliarProductCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = FoliarDrenchProduct
    form_class = FoliarProductForm
    template_name = 'foliars/foliar_product_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Foliar component created successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('foliars:foliar_product_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Create Foliar Component'
        context['submit_text'] = 'Create'
        return context

class FoliarProductUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = FoliarDrenchProduct
    form_class = FoliarProductForm
    template_name = 'foliars/foliar_product_form.html'
    
    def get_queryset(self):
        return FoliarDrenchProduct.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Foliar component updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('foliars:foliar_product_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Update Foliar Component: {self.object.product_name}'
        context['submit_text'] = 'Update'
        return context

class FoliarProductDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = FoliarDrenchProduct
    template_name = 'foliars/foliar_product_confirm_delete.html'
    success_url = reverse_lazy('foliars:foliar_product_list')
    
    def get_queryset(self):
        return FoliarDrenchProduct.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, _('Foliar component deleted successfully.'))
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Delete Foliar Component: {self.object.product_name}'
        return context

class FoliarProductDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = FoliarDrenchProduct
    template_name = 'foliars/foliar_product_detail.html'
    context_object_name = 'foliar_product'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Foliar Component Details: {self.object.product_name}'
        return context

class FoliarProductDuplicateView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = FoliarDrenchProduct
    
    def get_queryset(self):
        return FoliarDrenchProduct.objects.filter(group=self.get_group())
    
    def get(self, request, *args, **kwargs):
        original_product = self.get_object()
        
        # Create a new product with the same attributes
        new_product = FoliarDrenchProduct(
            group=self.get_group(),
            supplier=original_product.supplier,
            product_name=f"Copy of {original_product.product_name}",
            product_size=original_product.product_size,
            product_unit=original_product.product_unit,
            application_mode=original_product.application_mode,
            price=original_product.price,
            url=original_product.url,
            description=original_product.description,
            application_rate_notes=original_product.application_rate_notes,
            retired=False,
            product_type=original_product.product_type,
        )
        new_product.save()
        
        messages.success(request, _(f'Foliar component duplicated successfully. You can now edit the copy.'))
        return redirect('foliars:foliar_product_update', pk=new_product.pk)

# FoliarDrenchCrop Views
class FoliarDrenchCropListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = FoliarDrenchCrop
    template_name = 'foliars/foliar_drench_crop_list.html'
    context_object_name = 'foliar_drench_crops'
    
    def get_queryset(self):
        queryset = FoliarDrenchCrop.objects.filter(group=self.get_group())
        
        # Filter by year if provided
        selected_year = self.request.GET.get('year')
        if selected_year and selected_year.isdigit():
            queryset = queryset.filter(year=int(selected_year))
            
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = 'Foliar Crops'
        
        # Get all available years for the dropdown
        available_years = FoliarDrenchCrop.objects.filter(group=self.get_group()).values_list('year', flat=True).distinct().order_by('-year')
        context['available_years'] = available_years
        
        # Get the selected year (if any)
        selected_year = self.request.GET.get('year')
        if selected_year and selected_year.isdigit():
            context['selected_year'] = int(selected_year)
        else:
            # If no year is selected, default to the most recent year if available
            if available_years.exists():
                context['selected_year'] = available_years.first()
            else:
                context['selected_year'] = None
        
        # get the list of recipes associated with this crop via the schedule and year
        if context['selected_year']:
            context['recipes'] = FoliarDrenchSchedule.objects.filter(foliar_drench_crop__in=context['foliar_drench_crops'], year=context['selected_year'])
        else:
            context['recipes'] = FoliarDrenchSchedule.objects.none()
        return context

class FoliarDrenchCropCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = FoliarDrenchCrop
    form_class = FoliarDrenchCropForm
    template_name = 'foliars/foliar_drench_crop_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Foliar crop created successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        returnto = self.request.GET.get('returnto', 'None')
        if returnto == 'reminders':
            return reverse_lazy('reminders:reminder_list')
        return reverse_lazy('foliars:foliar_drench_crop_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = 'Create Foliar Crop'
        context['submit_text'] = 'Create'
        return context

class FoliarDrenchCropUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = FoliarDrenchCrop
    form_class = FoliarDrenchCropForm
    template_name = 'foliars/foliar_drench_crop_form.html'
    
    def get_errors(self):
        return self.form.errors
    
    def get_queryset(self):
        return FoliarDrenchCrop.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form, *args, **kwargs):
        messages.success(self.request, _('Foliar crop updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        returnto = self.request.GET.get('returnto', 'None')
        if returnto == 'reminders':
            return reverse_lazy('reminders:reminder_list')
        return reverse_lazy('foliars:foliar_drench_crop_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = f'Update Foliar Crop: {self.object.crop_name}'
        context['submit_text'] = 'Update'
        return context

class FoliarDrenchCropDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = FoliarDrenchCrop
    template_name = 'foliars/foliar_drench_crop_confirm_delete.html'
    success_url = reverse_lazy('foliars:foliar_drench_crop_list')
    
    def get_queryset(self):
        return FoliarDrenchCrop.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, _('Foliar crop deleted successfully.'))
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = f'Delete Foliar Crop: {self.object.crop_name}'
        return context

class FoliarDrenchCropDuplicateView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = FoliarDrenchCrop
    
    def get_queryset(self):
        return FoliarDrenchCrop.objects.filter(group=self.get_group())
    
    def get(self, request, *args, **kwargs):
        original_crop = self.get_object()
        
        # Create a new crop with the same attributes
        new_crop = FoliarDrenchCrop(
            group=self.get_group(),
            year=original_crop.year,
            crop_name=f"Copy of {original_crop.crop_name}",
            description=original_crop.description,
            row_feet=original_crop.row_feet,
            row_width=original_crop.row_width
        )
        new_crop.save()
        
        messages.success(request, _(f'Foliar crop duplicated successfully. You can now edit the copy.'))
        returnto = self.request.GET.get('returnto', 'None')
        if returnto == 'reminders':
            return redirect('reminders:reminder_list')
        return redirect('foliars:foliar_drench_crop_update', pk=new_crop.pk)

class FoliarDrenchCropDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = FoliarDrenchCrop
    template_name = 'foliars/foliar_drench_crop_detail.html'
    context_object_name = 'foliar_drench_crop'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = f'Foliar Crop Details: {self.object.crop_name}'
        # get the list of recipes associated with this crop via the schedule and year
        context['recipes'] = FoliarDrenchSchedule.objects.filter(foliar_drench_crop=self.object, year=self.object.year)
        return context

# FoliarDrenchRecipe Views
class FoliarDrenchRecipeListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = FoliarDrenchRecipe
    template_name = 'foliars/foliar_drench_recipe_list.html'
    context_object_name = 'foliar_drench_recipes'
    
    def get_queryset(self):
        queryset = FoliarDrenchRecipe.objects.filter(group=self.get_group())
        
        # Filter by year if provided
        selected_year = self.request.GET.get('year')
        if selected_year and selected_year.isdigit():
            queryset = queryset.filter(year=int(selected_year))
        elif selected_year == '':
            # If no year is selected, show 'All Years'
            queryset = queryset.filter()
        else:
            queryset = queryset.filter(year=datetime.datetime.now().year) 
        
        # Prefetch related items to avoid N+1 queries
        queryset = queryset.prefetch_related('items__foliar_drench_product')
        
        # Sort by name (case-insensitive)
        queryset = queryset.order_by(Lower('name'))
            
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = 'Foliar Recipes'
        
        # Get all available years for the dropdown
        available_years = FoliarDrenchRecipe.objects.filter(group=self.get_group()).values_list('year', flat=True).distinct().order_by('-year')
        context['available_years'] = available_years
        
        # Get the selected year (if any)
        selected_year = self.request.GET.get('year')
        if selected_year and selected_year.isdigit():
            context['selected_year'] = int(selected_year)
        elif selected_year == '':
            # If no year is selected, show 'All Years'
            context['selected_year'] = None
        else:
            context['selected_year'] = datetime.datetime.now().year
        
        # Get recipe counts per year
        from django.db.models import Count
        recipes_per_year = FoliarDrenchRecipe.objects.filter(group=self.get_group()).values('year').annotate(count=Count('id')).order_by('-year')
        context['recipes_per_year'] = recipes_per_year
        
        return context

class FoliarDrenchRecipeCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = FoliarDrenchRecipe
    form_class = FoliarDrenchRecipeForm
    template_name = 'foliars/foliar_drench_recipe_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def get_errors(self):
        return self.form.errors
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Foliar recipe created successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        returnto = self.request.GET.get('returnto', 'None')
        if returnto == 'reminders':
            return reverse_lazy('reminders:reminder_list')
        return reverse_lazy('foliars:foliar_drench_recipe_detail', kwargs={'pk': self.object.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = 'Create Foliar Recipe'
        context['submit_text'] = 'Create'
        return context

class FoliarDrenchRecipeUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = FoliarDrenchRecipe
    form_class = FoliarDrenchRecipeForm
    template_name = 'foliars/foliar_drench_recipe_form.html'
    
    def get_queryset(self):
        return FoliarDrenchRecipe.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Foliar recipe updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        returnto = self.request.GET.get('returnto', 'None')
        if returnto == 'reminders':
            return reverse_lazy('reminders:reminder_list')
        return reverse_lazy('foliars:foliar_drench_recipe_detail', kwargs={'pk': self.object.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = f'Update Foliar Recipe: {self.object.name}'
        context['submit_text'] = 'Update'
        return context

class FoliarDrenchRecipeDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = FoliarDrenchRecipe
    template_name = 'foliars/foliar_drench_recipe_confirm_delete.html'
    success_url = reverse_lazy('foliars:foliar_drench_recipe_list')
    
    def get_queryset(self):
        return FoliarDrenchRecipe.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, _('Foliar recipe deleted successfully.'))
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = f'Delete Foliar Recipe: {self.object.name}'
        return context

class FoliarDrenchRecipeDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = FoliarDrenchRecipe
    template_name = 'foliars/foliar_drench_recipe_detail.html'
    context_object_name = 'foliar_drench_recipe'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = f'Foliar Recipe: {self.object.name}'
        context['recipe_items'] = self.object.items.all().order_by('foliar_drench_product__product_name')
        # add year to query
        crops = FoliarDrenchSchedule.objects.filter(foliar_drench_recipe=self.object, year=self.object.year).distinct()
        context['crops'] = crops
        return context


class FoliarDrenchRecipeDuplicateView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = FoliarDrenchRecipe
    
    def get_queryset(self):
        return FoliarDrenchRecipe.objects.filter(group=self.get_group())
    
    def get(self, request, *args, **kwargs):
        original_recipe = self.get_object()
        
        # Create a new recipe with the same attributes
        new_recipe = FoliarDrenchRecipe(
            group=self.get_group(),
            year=original_recipe.year,
            name=f"Copy of {original_recipe.name}",
            description=original_recipe.description
        )
        new_recipe.save()
        
        # Duplicate all recipe items
        for item in original_recipe.items.all():
            new_item = FoliarDrenchRecipeItem(
                foliar_drench_recipe=new_recipe,
                foliar_drench_product=item.foliar_drench_product,
                rate_per_acre=item.rate_per_acre,
                rate_unit=item.rate_unit,
                ml_per_gallon=item.ml_per_gallon
            )
            new_item.save()
        
        messages.success(request, _(f'Foliar recipe duplicated successfully. You can now edit the copy.'))
        return redirect('foliars:foliar_drench_recipe_update', pk=new_recipe.pk)


# FoliarDrenchRecipeItem Views
class FoliarDrenchRecipeItemCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = FoliarDrenchRecipeItem
    form_class = FoliarDrenchRecipeItemForm
    template_name = 'foliars/foliar_drench_recipe_item_form.html'
    
    def dispatch(self, request, *args, **kwargs):
        self.recipe = get_object_or_404(FoliarDrenchRecipe, pk=self.kwargs['recipe_id'], group=self.get_group())
        return super().dispatch(request, *args, **kwargs)
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        kwargs['recipe'] = self.recipe
        return kwargs
    
    def form_valid(self, form):
        form.instance.foliar_drench_recipe = self.recipe
        messages.success(self.request, _('Recipe item added successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('foliars:foliar_drench_recipe_detail', kwargs={'pk': self.recipe.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Add Item to Recipe: {self.recipe.name}'
        context['recipe'] = self.recipe
        context['submit_text'] = 'Add Item'
        return context

class FoliarDrenchRecipeItemUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = FoliarDrenchRecipeItem
    form_class = FoliarDrenchRecipeItemForm
    template_name = 'foliars/foliar_drench_recipe_item_form.html'
    
    def get_queryset(self):
        return FoliarDrenchRecipeItem.objects.filter(foliar_drench_recipe__group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        kwargs['recipe'] = self.object.foliar_drench_recipe
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Recipe item updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('foliars:foliar_drench_recipe_detail', kwargs={'pk': self.object.foliar_drench_recipe.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Update Recipe Item: {self.object.foliar_drench_product.product_name}'
        context['recipe'] = self.object.foliar_drench_recipe
        context['submit_text'] = 'Update Item'
        return context

class FoliarDrenchRecipeItemDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = FoliarDrenchRecipeItem
    template_name = 'foliars/foliar_drench_recipe_item_confirm_delete.html'
    
    def get_queryset(self):
        return FoliarDrenchRecipeItem.objects.filter(foliar_drench_recipe__group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        recipe = self.object.foliar_drench_recipe
        messages.success(self.request, _('Recipe item deleted successfully.'))
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())
    
    def get_success_url(self):
        return reverse_lazy('foliars:foliar_drench_recipe_detail', kwargs={'pk': self.object.foliar_drench_recipe.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Delete Recipe Item: {self.object.foliar_drench_product.product_name}'
        context['recipe'] = self.object.foliar_drench_recipe
        return context


# FoliarDrenchInventory Views
class FoliarDrenchInventoryListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = FoliarDrenchInventory
    template_name = 'foliars/foliar_drench_inventory_list.html'
    context_object_name = 'inventory_items'
    
    def get_queryset(self):
        queryset = FoliarDrenchInventory.objects.filter(group=self.get_group())
        return queryset.select_related('foliar_drench_product')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Foliar Drench Inventory'
        return context

class FoliarDrenchInventoryCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = FoliarDrenchInventory
    form_class = FoliarDrenchInventoryForm
    template_name = 'foliars/foliar_drench_inventory_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Inventory item added successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('foliars:foliar_drench_inventory_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Add Product to Inventory'
        context['submit_text'] = 'Add'
        return context

class FoliarDrenchInventoryUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = FoliarDrenchInventory
    form_class = FoliarDrenchInventoryForm
    template_name = 'foliars/foliar_drench_inventory_form.html'
    
    def get_queryset(self):
        return FoliarDrenchInventory.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Inventory item updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('foliars:foliar_drench_inventory_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Update Inventory: {self.object.foliar_drench_product.product_name}'
        context['submit_text'] = 'Update'
        return context

class FoliarDrenchInventoryDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = FoliarDrenchInventory
    template_name = 'foliars/foliar_drench_inventory_confirm_delete.html'
    success_url = reverse_lazy('foliars:foliar_drench_inventory_list')
    
    def get_queryset(self):
        return FoliarDrenchInventory.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, _('Inventory item removed successfully.'))
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Remove from Inventory: {self.object.foliar_drench_product.product_name}'
        return context


# Product Summary View
class ProductSummaryView(LoginRequiredMixin, GroupRequiredMixin, TemplateView):
    template_name = 'foliars/product_summary.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Product Summary'
        
        # Get all recipe items for the user's group
        group = self.get_group()

        # Calculate summary of products needed across all recipes
        # First define the rate_unit as a case expression
        rate_unit_expression = Case(
            When(rate_unit__isnull=False, then=F('rate_unit')),
            default=F('foliar_drench_product__product_unit'),
            output_field=CharField()
        )
        
        # Now group by product and unit to avoid duplicates
        # only use FoliarDrenchRecipeItem objects from FoliarDrenchSchedule objects that are not completed
        product_summary = FoliarDrenchRecipeItem.objects.filter(
            foliar_drench_recipe__group=group,
            foliar_drench_recipe__schedule__isnull=False,
            foliar_drench_recipe__schedule__actual_date__isnull=True
        ).annotate(
            effective_unit=rate_unit_expression
        ).values(
            'foliar_drench_product__id',
            'foliar_drench_product__product_name',
            'effective_unit'
        ).annotate(
            total_quantity=Coalesce(Sum(ExpressionWrapper(
                F('rate_per_acre') * 
                Coalesce(F('foliar_drench_recipe__schedule__foliar_drench_crop__row_feet'), Decimal('0')) * 
                Coalesce(F('foliar_drench_recipe__schedule__foliar_drench_crop__row_width'), Decimal('0')) / 43560.0,
                output_field=DecimalField(max_digits=10, decimal_places=2)
            )), Decimal('0')),
            product_name=F('foliar_drench_product__product_name'),
            product_unit=F('effective_unit')
        ).order_by('product_name', 'product_unit')
        
        # Get inventory data
        inventory_data = {}
        inventories = FoliarDrenchInventory.objects.filter(group=group).select_related('foliar_drench_product')
        for inv in inventories:
            inventory_data[inv.foliar_drench_product.id] = {
                'quantity_on_hand': inv.quantity_on_hand,
                'unit': inv.foliar_drench_product.product_unit
            }
        
        # Helper function to convert between units
        def convert_quantity(quantity, from_unit, to_unit):
            """Convert quantity from one unit to another"""
            if from_unit == to_unit:
                return quantity
            
            # Weight conversions - convert to grams first, then to target
            weight_to_grams = {
                'GRAM': Decimal('1'), 'G': Decimal('1'), 'g': Decimal('1'), 'gram': Decimal('1'), 'grams': Decimal('1'),
                'KG': Decimal('1000'), 'kg': Decimal('1000'), 'kilogram': Decimal('1000'), 'kilograms': Decimal('1000'),
                'OZ': Decimal('28.3495'), 'oz': Decimal('28.3495'), 'ounce': Decimal('28.3495'), 'ounces': Decimal('28.3495'),
                'POUND': Decimal('453.592'), 'pound': Decimal('453.592'), 'LB': Decimal('453.592'), 'lb': Decimal('453.592')
            }
            
            # Volume conversions - convert to ml first, then to target
            volume_to_ml = {
                'ML': Decimal('1'), 'ml': Decimal('1'), 'milliliter': Decimal('1'), 'milliliters': Decimal('1'),
                'L': Decimal('1000'), 'l': Decimal('1000'), 'liter': Decimal('1000'), 'liters': Decimal('1000'),
                'FL_OZ': Decimal('29.5735'), 'fl_oz': Decimal('29.5735'), 'fluid ounce': Decimal('29.5735'), 'fluid ounces': Decimal('29.5735'),
                'QT': Decimal('946.353'), 'qt': Decimal('946.353'), 'quart': Decimal('946.353'), 'quarts': Decimal('946.353'),
                'QUART': Decimal('946.353'), 'QUARTS': Decimal('946.353'),
                'GALLON': Decimal('3785.41'), 'gallon': Decimal('3785.41'), 'gallons': Decimal('3785.41')
            }
            
            # Try weight conversion
            if from_unit in weight_to_grams and to_unit in weight_to_grams:
                grams = quantity * weight_to_grams[from_unit]
                return grams / weight_to_grams[to_unit]
            
            # Try volume conversion
            if from_unit in volume_to_ml and to_unit in volume_to_ml:
                ml = quantity * volume_to_ml[from_unit]
                return ml / volume_to_ml[to_unit]
            
            # If no conversion possible, return original quantity
            return quantity
        
        # Add conversion to pounds or gallons and inventory information
        for item in product_summary:
            unit = item['product_unit']  # Recipe's effective unit
            quantity = item['total_quantity'] if item['total_quantity'] is not None else Decimal('0.00')
            product_id = item['foliar_drench_product__id']
            
            # Set inventory quantity on hand
            if product_id in inventory_data:
                item['quantity_on_hand'] = inventory_data[product_id]['quantity_on_hand']
                item['inventory_unit'] = inventory_data[product_id]['unit']
            else:
                item['quantity_on_hand'] = Decimal('0.00')
                item['inventory_unit'] = unit
            
            # Ensure total_quantity is not None
            item['total_quantity'] = quantity
            
            # Convert needed quantity to inventory unit for proper comparison
            inventory_unit = item['inventory_unit']
            quantity_in_inventory_unit = convert_quantity(quantity, unit, inventory_unit)
            
            # Calculate quantity to order in inventory unit
            quantity_to_order_inventory_unit = max(Decimal('0.00'), quantity_in_inventory_unit - item['quantity_on_hand'])
            item['quantity_to_order_inventory_unit'] = quantity_to_order_inventory_unit
            
            # For backward compatibility, keep quantity_to_order in recipe unit
            item['quantity_to_order'] = max(Decimal('0.00'), quantity - item['quantity_on_hand'])
            
            # Get quantity to order in original units
            quantity_to_order = item['quantity_to_order']
            
            # Convert to pounds for weight units
            if unit in ['GRAM', 'G', 'g', 'gram', 'grams', 'KG', 'kg', 'kilogram', 'kilograms', 'OZ', 'oz', 'ounce', 'ounces', 'POUND', 'pound']:
                if unit in ['GRAM', 'G', 'g', 'gram', 'grams']:
                    item['standard_quantity'] = quantity / Decimal('453.592')  # grams to pounds
                    item['standard_quantity_to_order'] = quantity_to_order / Decimal('453.592')  # grams to pounds
                elif unit in ['KG', 'kg', 'kilogram', 'kilograms']:
                    item['standard_quantity'] = quantity * Decimal('2.20462')  # kg to pounds
                    item['standard_quantity_to_order'] = quantity_to_order * Decimal('2.20462')  # kg to pounds
                elif unit in ['OZ', 'oz', 'ounce', 'ounces']:
                    item['standard_quantity'] = quantity / Decimal('16')  # oz to pounds
                    item['standard_quantity_to_order'] = quantity_to_order / Decimal('16')  # oz to pounds
                else:
                    item['standard_quantity'] = quantity  # already in pounds
                    item['standard_quantity_to_order'] = quantity_to_order  # already in pounds
                item['standard_unit'] = 'pounds'
            
            # Convert to gallons for volume units
            elif unit in ['ML', 'ml', 'milliliter', 'milliliters', 'L', 'l', 'liter', 'liters', 'FL_OZ', 'fl_oz', 'fluid ounce', 'fluid ounces', 'QT', 'qt', 'quart', 'quarts', 'QUART', 'QUARTS']:
                if unit in ['ML', 'ml', 'milliliter', 'milliliters']:
                    item['standard_quantity'] = quantity / Decimal('3785.41')  # ml to gallons
                    item['standard_quantity_to_order'] = quantity_to_order / Decimal('3785.41')  # ml to gallons
                elif unit in ['L', 'l', 'liter', 'liters']:
                    item['standard_quantity'] = quantity / Decimal('3.78541')  # liters to gallons
                    item['standard_quantity_to_order'] = quantity_to_order / Decimal('3.78541')  # liters to gallons
                elif unit in ['FL_OZ', 'fl_oz', 'fluid ounce', 'fluid ounces']:
                    item['standard_quantity'] = quantity / Decimal('128')  # fl oz to gallons
                    item['standard_quantity_to_order'] = quantity_to_order / Decimal('128')  # fl oz to gallons
                elif unit in ['QT', 'qt', 'quart', 'quarts', 'QUART', 'QUARTS']:
                    item['standard_quantity'] = quantity / Decimal('4')  # quarts to gallons
                    item['standard_quantity_to_order'] = quantity_to_order / Decimal('4')  # quarts to gallons
                else:
                    item['standard_quantity'] = quantity  # already in gallons
                    item['standard_quantity_to_order'] = quantity_to_order  # already in gallons
                item['standard_unit'] = 'gallons'
            
            # Default for any other units
            else:
                item['standard_quantity'] = quantity
                item['standard_quantity_to_order'] = quantity_to_order
                item['standard_unit'] = unit
        
        context['product_summary'] = product_summary
        
        # Get all schedules that have recipes (used in calculations)
        schedules = FoliarDrenchSchedule.objects.filter(
            group=group,
            foliar_drench_recipe__isnull=False
        ).select_related('foliar_drench_crop').distinct().order_by('year', 'foliar_drench_crop__crop_name')
        
        # Calculate acres for each schedule
        schedules_with_acres = []
        for schedule in schedules:
            if schedule.completed():
                continue
            row_feet = schedule.foliar_drench_crop.row_feet or Decimal('0')
            row_width = schedule.foliar_drench_crop.row_width or Decimal('0')
            acres = (row_feet * row_width) / Decimal('43560.0')
            # Each schedule has exactly one recipe (ForeignKey relationship)
            recipe_name = schedule.foliar_drench_recipe.name if schedule.foliar_drench_recipe else 'N/A'
            schedules_with_acres.append({
                'schedule': schedule,
                'acres': acres,
                'recipe_name': recipe_name
            })
        
        context['schedules'] = schedules_with_acres
        
        return context


# FoliarDrenchSchedule Views
class FoliarDrenchScheduleListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = FoliarDrenchSchedule
    template_name = 'foliars/foliar_drench_schedule_list.html'
    context_object_name = 'foliar_drench_schedules'
    
    def get_queryset(self):
        show_completed = self.request.GET.get('show_completed', False) == 'true'
        queryset = FoliarDrenchSchedule.objects.filter(group=self.get_group())
        year_filter = self.request.GET.get('year', None)
        
        # Apply year filter if provided
        if year_filter:
            queryset = queryset.filter(year=year_filter)
        elif year_filter == '':
            # If no year is selected, show 'All Years'
            queryset = queryset.filter()
        else:
            queryset = queryset.filter(year=datetime.datetime.now().year)
            
        # Apply crop filter if provided
        crop_filter = self.request.GET.get('crop', None)
        if crop_filter:
            queryset = queryset.filter(foliar_drench_crop_id=crop_filter)
        
        # Apply completed filter if provided
        if not show_completed:
            queryset = queryset.filter(actual_date__isnull=True)
        
        return queryset.select_related('foliar_drench_crop', 'foliar_drench_recipe')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = 'Foliar Schedules'
        
        # Get all available years for the dropdown
        available_years = FoliarDrenchSchedule.objects.filter(
            group=self.get_group()
        ).values_list('year', flat=True).distinct().order_by('-year')
        context['available_years'] = available_years
        
        # Get the selected year (if any)
        selected_year = self.request.GET.get('year')
        if selected_year and selected_year.isdigit():
            context['selected_year'] = int(selected_year)
        elif selected_year == '':
            # If no year is selected, show 'All Years'
            context['selected_year'] = None
        else:
            context['selected_year'] = datetime.datetime.now().year
        
        # Add crop filter options
        crops = FoliarDrenchCrop.objects.filter(
            group=self.get_group()
        ).values('id', 'crop_name').order_by('crop_name')
        context['crops'] = crops
        context['selected_crop'] = self.request.GET.get('crop', None)
        
        # Calculate total acres per recipe
        recipe_acres = {}
        # Apply the same filters as the main queryset
        queryset = self.get_queryset()
        
        # Group the schedules by recipe and calculate total acres
        for schedule in queryset:
            recipe = schedule.foliar_drench_recipe
            recipe_name = recipe.name
            if recipe_name in recipe_acres:
                recipe_acres[recipe_name]['acres'] += schedule.acre_coverage()
                recipe_acres[recipe_name]['count'] += 1
            else:
                recipe_acres[recipe_name] = {
                    'recipe': recipe,
                    'acres': schedule.acre_coverage(),
                    'count': 1
                }
        
        # Convert the dictionary to a list for the template
        context['recipe_acres'] = [{
            'name': k,
            'recipe': v['recipe'],
            'acres': v['acres'],
            'count': v['count']
        } for k, v in recipe_acres.items()]
        
        # Add show_completed filter options
        context['show_completed'] = self.request.GET.get('show_completed', False) == 'true'
        
        return context


class FoliarDrenchScheduleCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = FoliarDrenchSchedule
    form_class = FoliarDrenchScheduleForm
    template_name = 'foliars/foliar_drench_schedule_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Foliar schedule created successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('foliars:foliar_drench_schedule_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Create Foliar Schedule'
        context['submit_text'] = 'Create'
        return context


class FoliarDrenchScheduleUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = FoliarDrenchSchedule
    form_class = FoliarDrenchScheduleForm
    template_name = 'foliars/foliar_drench_schedule_form.html'
    
    def get_queryset(self):
        return FoliarDrenchSchedule.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Foliar schedule updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        returnto = self.request.GET.get('returnto', 'None')
        if returnto == 'reminders':
            return reverse_lazy('reminders:reminder_list')
        return reverse_lazy('foliars:foliar_drench_schedule_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = f'Update Foliar Schedule: {self.object.foliar_drench_crop.crop_name} - {self.object.scheduled_date}'
        context['submit_text'] = 'Update'
        return context


class FoliarDrenchScheduleDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = FoliarDrenchSchedule
    template_name = 'foliars/foliar_drench_schedule_confirm_delete.html'
    success_url = reverse_lazy('foliars:foliar_drench_schedule_list')
    
    def get_queryset(self):
        return FoliarDrenchSchedule.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, _('Foliar schedule deleted successfully.'))
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = 'Delete Foliar Schedule'
        return context


class FoliarDrenchScheduleDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = FoliarDrenchSchedule
    template_name = 'foliars/foliar_drench_schedule_detail.html'
    context_object_name = 'foliar_drench_schedule'
    
    def get_queryset(self):
        return FoliarDrenchSchedule.objects.filter(group=self.get_group()).select_related(
            'foliar_drench_crop', 'foliar_drench_recipe'
        )
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['returnto'] = self.request.GET.get('returnto', 'None')
        context['title'] = f'Foliar Schedule: {self.object.foliar_drench_crop.crop_name} - {self.object.scheduled_date}'
        context['recipe_items'] = FoliarDrenchRecipeItem.objects.filter(
            foliar_drench_recipe=self.object.foliar_drench_recipe
        ).select_related('foliar_drench_product')
        return context


class FoliarDrenchScheduleDuplicateView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = FoliarDrenchSchedule
    
    def get_queryset(self):
        return FoliarDrenchSchedule.objects.filter(group=self.get_group())
    
    def get(self, request, *args, **kwargs):
        original_schedule = self.get_object()
        
        # Create a new schedule with the same attributes
        new_schedule = FoliarDrenchSchedule(
            group=self.get_group(),
            foliar_drench_recipe=original_schedule.foliar_drench_recipe,
            foliar_drench_crop=original_schedule.foliar_drench_crop,
            scheduled_date=original_schedule.scheduled_date,
            year=original_schedule.year
        )
        new_schedule.save()
        
        messages.success(request, _(f'Foliar schedule duplicated successfully. You can now edit the copy.'))
        returnto = self.request.GET.get('returnto', 'None')
        if returnto == 'reminders':
            return redirect('reminders:reminder_list')
        return redirect('foliars:foliar_drench_schedule_update', pk=new_schedule.pk)


# FoliarDrenchSchedule JSON export/import views
class FoliarDrenchScheduleExportView(LoginRequiredMixin, GroupRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        schedule_ids = request.GET.get('schedule_ids', '')
        if not schedule_ids:
            messages.error(request, _('No schedules selected for export.'))
            return redirect('foliars:foliar_drench_schedule_list')
        id_list = [int(pk) for pk in schedule_ids.split(',') if pk.isdigit()]
        schedules = FoliarDrenchSchedule.objects.filter(group=self.get_group(), id__in=id_list).select_related(
            'foliar_drench_crop', 'foliar_drench_recipe', 'foliar_drench_applicator'
        )
        export_data = {'schedules': []}
        for sched in schedules:
            export_data['schedules'].append({
                'crop': {
                    'crop_name': sched.foliar_drench_crop.crop_name,
                    'description': sched.foliar_drench_crop.description,
                    'row_feet': float(sched.foliar_drench_crop.row_feet),
                    'row_width': float(sched.foliar_drench_crop.row_width),
                    'year': sched.foliar_drench_crop.year,
                },
                'recipe': {
                    'name': sched.foliar_drench_recipe.name,
                    'description': sched.foliar_drench_recipe.description,
                    'year': sched.foliar_drench_recipe.year,
                    'items': [
                        {
                            'product': {
                                'supplier': {
                                    'name': ri.foliar_drench_product.supplier.name,
                                    'category': ri.foliar_drench_product.supplier.category,
                                    'website': ri.foliar_drench_product.supplier.website,
                                    'contact_name': ri.foliar_drench_product.supplier.contact_name,
                                    'contact_email': ri.foliar_drench_product.supplier.contact_email,
                                    'contact_phone': ri.foliar_drench_product.supplier.contact_phone,
                                    'shipping_notes': ri.foliar_drench_product.supplier.shipping_notes,
                                    'account_number': ri.foliar_drench_product.supplier.account_number,
                                    'notes': ri.foliar_drench_product.supplier.notes,
                                },
                                'product_name': ri.foliar_drench_product.product_name,
                                'product_size': float(ri.foliar_drench_product.product_size),
                                'product_unit': ri.foliar_drench_product.product_unit,
                                'application_mode': ri.foliar_drench_product.application_mode,
                                'price': float(ri.foliar_drench_product.price),
                                'url': ri.foliar_drench_product.url,
                                'description': ri.foliar_drench_product.description,
                                'application_rate_notes': ri.foliar_drench_product.application_rate_notes,
                                'retired': ri.foliar_drench_product.retired,
                                'product_type': ri.foliar_drench_product.product_type,
                            },
                            'rate_per_acre': float(ri.rate_per_acre),
                            'rate_unit': ri.rate_unit,
                            'ml_per_gallon': float(ri.ml_per_gallon) if ri.ml_per_gallon is not None else None,
                        } for ri in sched.foliar_drench_recipe.items.all()
                    ],
                },
                'applicator': {
                    'name': sched.foliar_drench_applicator.name,
                    'description': sched.foliar_drench_applicator.description,
                    'tank_size': float(sched.foliar_drench_applicator.tank_size),
                    'backpack': sched.foliar_drench_applicator.backpack,
                    'agitation': sched.foliar_drench_applicator.agitation,
                } if sched.foliar_drench_applicator else None,
                'water_mode': sched.water_mode,
                'water_required_for_application': sched.water_required_for_application,
                'scheduled_date': sched.scheduled_date.strftime('%m/%d/%Y'),
                'actual_date': sched.actual_date.strftime('%m/%d/%Y') if sched.actual_date else None,
                'year': sched.year,
                'repeat': sched.repeat,
            })
        # Create a filename with recipe and crop names if available
        if schedules.exists():
            first_schedule = schedules.first()
            recipe_name = first_schedule.foliar_drench_recipe.name.replace(' ', '_')
            crop_name = first_schedule.foliar_drench_crop.crop_name.replace(' ', '_')
            date_str = first_schedule.scheduled_date.strftime('%Y%m%d')
            filename = f'foliar_drench_schedule_{recipe_name}_{crop_name}_{date_str}.json'
        else:
            filename = 'foliar_drench_schedules_export.json'
        
        response = HttpResponse(json.dumps(export_data, indent=2), content_type='application/json')
        response['Content-Disposition'] = f'attachment; filename={filename}'
        return response
    
class FoliarDrenchScheduleImportView(LoginRequiredMixin, GroupRequiredMixin, FormView):
    template_name = 'foliars/foliar_drench_schedule_import.html'
    form_class = FoliarDrenchScheduleImportForm
    success_url = reverse_lazy('foliars:foliar_drench_schedule_list')
    
    def form_valid(self, form):
        file = form.cleaned_data['file']
        try:
            data = json.load(file)
        except ValueError:
            messages.error(self.request, _('Invalid JSON file.'))
            return super().form_invalid(form)
            
        schedules_data = data.get('schedules', [])
        created_count = 0
        
        for schedule_data in schedules_data:
            try:
                # Get or create the crop
                crop, created = FoliarDrenchCrop.objects.get_or_create(
                    group=self.get_group(),
                    crop_name=schedule_data.get('crop', {}).get('crop_name'),
                    defaults={
                        'description': schedule_data.get('crop', {}).get('description', ''),
                        'row_feet': schedule_data.get('crop', {}).get('row_feet', 0),
                        'row_width': schedule_data.get('crop', {}).get('row_width', 0),
                        'year': schedule_data.get('crop', {}).get('year', datetime.datetime.now().year),
                    }
                )
                
                if not created:
                    crop.description = schedule_data.get('crop', {}).get('description', crop.description)
                    crop.row_feet = schedule_data.get('crop', {}).get('row_feet', crop.row_feet)
                    crop.row_width = schedule_data.get('crop', {}).get('row_width', crop.row_width)
                    crop.year = schedule_data.get('crop', {}).get('year', crop.year)
                    crop.save()
                
                # Get or create the recipe
                recipe, created = FoliarDrenchRecipe.objects.get_or_create(
                    group=self.get_group(),
                    name=schedule_data.get('recipe', {}).get('name'),
                    defaults={
                        'description': schedule_data.get('recipe', {}).get('description', ''),
                        'year': schedule_data.get('recipe', {}).get('year', datetime.datetime.now().year),
                    }
                )
                
                if not created:
                    recipe.description = schedule_data.get('recipe', {}).get('description', recipe.description)
                    recipe.year = schedule_data.get('recipe', {}).get('year', recipe.year)
                    recipe.save()
                
                # Get or create the applicator
                applicator_data = schedule_data.get('applicator', {})
                if applicator_data:
                    applicator, created = FoliarDrenchApplicator.objects.get_or_create(
                        group=self.get_group(),
                        name=applicator_data.get('name'),
                        defaults={
                            'description': applicator_data.get('description', ''),
                            'tank_size': applicator_data.get('tank_size', 0),
                            'backpack': applicator_data.get('backpack', False),
                            'agitation': applicator_data.get('agitation', ''),
                        }
                    )
                    
                    if not created:
                        applicator.description = applicator_data.get('description', applicator.description)
                        applicator.tank_size = applicator_data.get('tank_size', applicator.tank_size)
                        applicator.backpack = applicator_data.get('backpack', applicator.backpack)
                        applicator.agitation = applicator_data.get('agitation', applicator.agitation)
                        applicator.save()
                else:
                    # If no applicator data, use a default applicator
                    applicator = FoliarDrenchApplicator.objects.filter(group=self.get_group()).first()
                
                # Parse dates
                from datetime import datetime
                try:
                    scheduled_date = datetime.strptime(schedule_data.get('scheduled_date'), '%m/%d/%Y').date()
                    actual_date = datetime.strptime(schedule_data.get('actual_date'), '%m/%d/%Y').date() if schedule_data.get('actual_date') else None
                except (ValueError, TypeError) as e:
                    messages.error(self.request, f'Error parsing date: {str(e)}')
                    continue

                # Create or update schedule
                FoliarDrenchSchedule.objects.update_or_create(
                    group=self.get_group(),
                    foliar_drench_crop=crop,
                    foliar_drench_recipe=recipe,
                    scheduled_date=scheduled_date,
                    defaults={
                        'foliar_drench_applicator': applicator,
                        'water_mode': schedule_data.get('water_mode', WaterMode.PER_ACRE),
                        'water_required_for_application': schedule_data.get('water_required_for_application', 0),
                        'actual_date': actual_date,
                        'year': schedule_data.get('year', datetime.datetime.now().year),
                        'repeat': schedule_data.get('repeat', 'NONE'),
                    }
                )
                
                created_count += 1
            except Exception as e:
                messages.error(self.request, _('Error importing schedule: ') + str(e))
        
        messages.success(self.request, _('%(count)d schedules imported successfully.') % {'count': created_count})
        return super().form_valid(form)


# FoliarDrenchRecipe JSON export view
class FoliarDrenchRecipeExportView(LoginRequiredMixin, GroupRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        recipe_ids = request.GET.get('recipe_ids', '')
        if not recipe_ids:
            messages.error(request, _('No recipes selected for export.'))
            return redirect('foliars:foliar_drench_recipe_list')
        id_list = [int(pk) for pk in recipe_ids.split(',') if pk.isdigit()]
        recipes = FoliarDrenchRecipe.objects.filter(group=self.get_group(), id__in=id_list)
        
        export_data = {'recipes': []}
        for recipe in recipes:
            recipe_data = {
                'id': recipe.id,
                'name': recipe.name,
                'description': recipe.description,
                'year': recipe.year,
                'items': []
            }
            
            # Get all recipe items
            recipe_items = recipe.items.all().select_related('foliar_drench_product', 'foliar_drench_product__supplier')
            
            for item in recipe_items:
                product = item.foliar_drench_product
                supplier = product.supplier
                
                item_data = {
                    'rate_per_acre': float(item.rate_per_acre),
                    'rate_unit': item.rate_unit,
                    'ml_per_gallon': float(item.ml_per_gallon) if item.ml_per_gallon is not None else None,
                    'product': {
                        'product_name': product.product_name,
                        'product_size': float(product.product_size),
                        'product_unit': product.product_unit,
                        'application_mode': product.application_mode,
                        'price': float(product.price),
                        'url': product.url,
                        'description': product.description,
                        'application_rate_notes': product.application_rate_notes,
                        'retired': product.retired,
                        'product_type': product.product_type,
                        'supplier': {
                            'name': supplier.name,
                            'category': supplier.category,
                            'website': supplier.website,
                            'contact_name': supplier.contact_name,
                            'contact_email': supplier.contact_email,
                            'contact_phone': supplier.contact_phone,
                            'shipping_notes': supplier.shipping_notes,
                            'account_number': supplier.account_number,
                            'notes': supplier.notes,
                        }
                    }
                }
                recipe_data['items'].append(item_data)
            
            export_data['recipes'].append(recipe_data)
        
        # Generate filename with format: export_foliar_drench_recipe_<recipe name>_<yyyymmdd>.json
        from datetime import datetime
        current_date = datetime.now().strftime('%Y%m%d')
        
        if len(recipes) == 1:
            # Use the recipe name if only one recipe is being exported
            recipe_name = recipes[0].name.replace(' ', '_').lower()
            filename = f'export_foliar_drench_recipe_{recipe_name}_{current_date}.json'
        else:
            # Use a generic name if multiple recipes are being exported
            filename = f'export_foliar_drench_recipes_multiple_{current_date}.json'
        
        response = HttpResponse(json.dumps(export_data, indent=2), content_type='application/json')
        response['Content-Disposition'] = f'attachment; filename={filename}'
        return response


class FoliarDrenchRecipeImportView(LoginRequiredMixin, GroupRequiredMixin, FormView):
    template_name = 'foliars/foliar_drench_recipe_import.html'
    form_class = FoliarDrenchRecipeImportForm
    success_url = reverse_lazy('foliars:foliar_drench_recipe_list')
    
    def form_valid(self, form):
        file = form.cleaned_data['file']
        try:
            data = json.load(file)
        except ValueError:
            messages.error(self.request, _('Invalid JSON file.'))
            return super().form_invalid(form)
            
        recipes_data = data.get('recipes', [])
        created_count = 0
        
        for recipe_data in recipes_data:
            try:
                # Get or create the recipe
                recipe, created = FoliarDrenchRecipe.objects.get_or_create(
                    group=self.get_group(),
                    name=recipe_data.get('name'),
                    defaults={
                        'description': recipe_data.get('description', ''),
                        'year': recipe_data.get('year', datetime.datetime.now().year),
                    }
                )
                
                if not created:
                    recipe.description = recipe_data.get('description', recipe.description)
                    recipe.year = recipe_data.get('year', recipe.year)
                    recipe.save()
                
                # Handle recipe items
                recipe_items_data = recipe_data.get('items', [])
                for ri_data in recipe_items_data:
                    # Upsert nested supplier first
                    prod_data = ri_data.get('product', {})
                    supplier_data = prod_data.get('supplier', {})
                    
                    if supplier_data:
                        supplier, created = Supplier.objects.get_or_create(
                            group=self.get_group(),
                            name=supplier_data.get('name'),
                            defaults={
                                'category': supplier_data.get('category', ''),
                                'website': supplier_data.get('website', ''),
                                'contact_name': supplier_data.get('contact_name', ''),
                                'contact_email': supplier_data.get('contact_email', ''),
                                'contact_phone': supplier_data.get('contact_phone', ''),
                                'shipping_notes': supplier_data.get('shipping_notes', ''),
                                'account_number': supplier_data.get('account_number', ''),
                                'notes': supplier_data.get('notes', ''),
                            }
                        )
                        if not created:
                            supplier.category = supplier_data.get('category', supplier.category)
                            supplier.website = supplier_data.get('website', supplier.website)
                            supplier.contact_name = supplier_data.get('contact_name', supplier.contact_name)
                            supplier.contact_email = supplier_data.get('contact_email', supplier.contact_email)
                            supplier.contact_phone = supplier_data.get('contact_phone', supplier.contact_phone)
                            supplier.shipping_notes = supplier_data.get('shipping_notes', supplier.shipping_notes)
                            supplier.account_number = supplier_data.get('account_number', supplier.account_number)
                            supplier.notes = supplier_data.get('notes', supplier.notes)
                            supplier.save()
                    else:
                        # If no supplier data, use a default supplier
                        supplier = Supplier.objects.filter(group=self.get_group()).first()
                    
                    # Upsert product details
                    if prod_data:
                        product, created = FoliarDrenchProduct.objects.get_or_create(
                            group=self.get_group(),
                            product_name=prod_data.get('product_name'),
                            defaults={
                                'supplier': supplier,
                                'product_size': prod_data.get('product_size', 0),
                                'product_unit': prod_data.get('product_unit', ''),
                                'application_mode': prod_data.get('application_mode', ''),
                                'price': prod_data.get('price', 0),
                                'url': prod_data.get('url', ''),
                                'description': prod_data.get('description', ''),
                                'application_rate_notes': prod_data.get('application_rate_notes', ''),
                                'retired': prod_data.get('retired', False),
                                'product_type': prod_data.get('product_type', 'LIQUID'),
                            }
                        )
                        if not created:
                            product.supplier = supplier
                            product.product_size = prod_data.get('product_size', product.product_size)
                            product.product_unit = prod_data.get('product_unit', product.product_unit)
                            product.application_mode = prod_data.get('application_mode', product.application_mode)
                            product.price = prod_data.get('price', product.price)
                            product.url = prod_data.get('url', product.url)
                            product.description = prod_data.get('description', product.description)
                            product.application_rate_notes = prod_data.get('application_rate_notes', product.application_rate_notes)
                            product.retired = prod_data.get('retired', product.retired)
                            product.product_type = prod_data.get('product_type', product.product_type)
                            product.save()
                        
                        # Create or update recipe item
                        ml_per_gallon_val = ri_data.get('ml_per_gallon')
                        FoliarDrenchRecipeItem.objects.update_or_create(
                            foliar_drench_recipe=recipe,
                            foliar_drench_product=product,
                            defaults={
                                'rate_per_acre': ri_data.get('rate_per_acre', 0),
                                'rate_unit': ri_data.get('rate_unit', ''),
                                'ml_per_gallon': ml_per_gallon_val if ml_per_gallon_val else None,
                            }
                        )
                
                created_count += 1
            except Exception as e:
                messages.error(self.request, _('Error importing recipe: ') + str(e))
        
        messages.success(self.request, _('%(count)d recipes imported successfully.') % {'count': created_count})
        return super().form_valid(form)


class FoliarDrenchScheduleImportView(LoginRequiredMixin, GroupRequiredMixin, FormView):
    template_name = 'foliars/foliar_drench_schedule_import.html'
    form_class = FoliarDrenchScheduleImportForm
    success_url = reverse_lazy('foliars:foliar_drench_schedule_list')
    
    def form_valid(self, form):
        file = form.cleaned_data['file']
        try:
            data = json.load(file)
        except ValueError:
            messages.error(self.request, _('Invalid JSON file.'))
            return super().form_invalid(form)
        schedules_data = data.get('schedules', [])
        created_count = 0
        for item in schedules_data:
            try:
                # Handle nested crop data
                crop_data = item.get('crop', {})
                crop, created = FoliarDrenchCrop.objects.get_or_create(
                    group=self.get_group(),
                    crop_name=crop_data.get('crop_name'),
                    defaults={
                        'description': crop_data.get('description', ''),
                        'row_feet': crop_data.get('row_feet', 0),
                        'row_width': crop_data.get('row_width', 0),
                        'year': crop_data.get('year', datetime.datetime.now().year),
                    }
                )
                if not created:
                    crop.description = crop_data.get('description', crop.description)
                    crop.row_feet = crop_data.get('row_feet', crop.row_feet)
                    crop.row_width = crop_data.get('row_width', crop.row_width)
                    crop.year = crop_data.get('year', crop.year)
                    crop.save()
                # Handle nested recipe data
                recipe_data = item.get('recipe', {})
                recipe, created = FoliarDrenchRecipe.objects.get_or_create(
                    group=self.get_group(),
                    name=recipe_data.get('name'),
                    defaults={
                        'description': recipe_data.get('description', ''),
                        'year': recipe_data.get('year', datetime.datetime.now().year),
                    }
                )
                if not created:
                    recipe.description = recipe_data.get('description', recipe.description)
                    recipe.year = recipe_data.get('year', recipe.year)
                    recipe.save()
                # Handle nested recipe items
                recipe_items_data = recipe_data.get('items', [])
                for ri_data in recipe_items_data:
                    # Upsert nested supplier first
                    prod_data = ri_data.get('product', {})
                    supplier_data = prod_data.get('supplier', {})
                    supplier, created = Supplier.objects.get_or_create(
                        group=self.get_group(),
                        name=supplier_data.get('name'),
                        defaults={
                            'category': supplier_data.get('category', ''),
                            'website': supplier_data.get('website', ''),
                            'contact_name': supplier_data.get('contact_name', ''),
                            'contact_email': supplier_data.get('contact_email', ''),
                            'contact_phone': supplier_data.get('contact_phone', ''),
                            'shipping_notes': supplier_data.get('shipping_notes', ''),
                            'account_number': supplier_data.get('account_number', ''),
                            'notes': supplier_data.get('notes', ''),
                        }
                    )
                    if not created:
                        supplier.category = supplier_data.get('category', supplier.category)
                        supplier.website = supplier_data.get('website', supplier.website)
                        supplier.contact_name = supplier_data.get('contact_name', supplier.contact_name)
                        supplier.contact_email = supplier_data.get('contact_email', supplier.contact_email)
                        supplier.contact_phone = supplier_data.get('contact_phone', supplier.contact_phone)
                        supplier.shipping_notes = supplier_data.get('shipping_notes', supplier.shipping_notes)
                        supplier.account_number = supplier_data.get('account_number', supplier.account_number)
                        supplier.notes = supplier_data.get('notes', supplier.notes)
                        supplier.save()
                    # Upsert product details
                    product, created = FoliarDrenchProduct.objects.get_or_create(
                        group=self.get_group(),
                        product_name=prod_data.get('product_name'),
                        defaults={
                            'supplier': supplier,
                            'product_size': prod_data.get('product_size', 0),
                            'product_unit': prod_data.get('product_unit', ''),
                            'application_mode': prod_data.get('application_mode', ''),
                            'price': prod_data.get('price', 0),
                            'url': prod_data.get('url', ''),
                            'description': prod_data.get('description', ''),
                            'application_rate_notes': prod_data.get('application_rate_notes', ''),
                            'retired': prod_data.get('retired', False),
                            'product_type': prod_data.get('product_type', 'LIQUID'),
                        }
                    )
                    if not created:
                        product.supplier = supplier
                        product.product_size = prod_data.get('product_size', product.product_size)
                        product.product_unit = prod_data.get('product_unit', product.product_unit)
                        product.application_mode = prod_data.get('application_mode', product.application_mode)
                        product.price = prod_data.get('price', product.price)
                        product.url = prod_data.get('url', product.url)
                        product.description = prod_data.get('description', product.description)
                        product.application_rate_notes = prod_data.get('application_rate_notes', product.application_rate_notes)
                        product.retired = prod_data.get('retired', product.retired)
                        product.product_type = prod_data.get('product_type', product.product_type)
                        product.save()
                    # Create or update recipe item
                    ml_per_gallon_val = ri_data.get('ml_per_gallon')
                    FoliarDrenchRecipeItem.objects.update_or_create(
                        foliar_drench_recipe=recipe,
                        foliar_drench_product=product,
                        defaults={
                            'rate_per_acre': ri_data.get('rate_per_acre', 0),
                            'rate_unit': ri_data.get('rate_unit', ''),
                            'ml_per_gallon': ml_per_gallon_val if ml_per_gallon_val else None,
                        }
                    )
                # Handle nested applicator data
                applicator_data = item.get('applicator')
                applicator = None
                if applicator_data:
                    applicator, created = FoliarDrenchApplicator.objects.get_or_create(
                        group=self.get_group(),
                        name=applicator_data.get('name'),
                        defaults={
                            'description': applicator_data.get('description', ''),
                            'tank_size': applicator_data.get('tank_size', 0),
                            'backpack': applicator_data.get('backpack', False),
                            'agitation': applicator_data.get('agitation', False),
                        }
                    )
                    if not created:
                        applicator.description = applicator_data.get('description', applicator.description)
                        applicator.tank_size = applicator_data.get('tank_size', applicator.tank_size)
                        applicator.backpack = applicator_data.get('backpack', applicator.backpack)
                        applicator.agitation = applicator_data.get('agitation', applicator.agitation)
                        applicator.save()
                scheduled_date = datetime.datetime.strptime(item.get('scheduled_date'), '%m/%d/%Y').date()
                actual_date = datetime.datetime.strptime(item.get('actual_date'), '%m/%d/%Y').date() if item.get('actual_date') else None
                FoliarDrenchSchedule.objects.create(
                    group=self.get_group(),
                    foliar_drench_crop=crop,
                    foliar_drench_recipe=recipe,
                    foliar_drench_applicator=applicator,
                    water_mode=item.get('water_mode', WaterMode.PER_ACRE),
                    water_required_for_application=item.get('water_required_for_application', 0),
                    scheduled_date=scheduled_date,
                    actual_date=actual_date,
                    year=item.get('year', datetime.datetime.now().year)
                )
                created_count += 1
            except Exception as e:
                messages.error(self.request, _('Error importing schedule: ') + str(e))
        messages.success(self.request, _('%(count)d schedules imported successfully.') % {'count': created_count})
        return super().form_valid(form)

# FoliarDrenchApplicator Views
class FoliarDrenchApplicatorListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = FoliarDrenchApplicator
    template_name = 'foliars/foliar_drench_applicator_list.html'
    context_object_name = 'foliar_drench_applicators'
    
    def get_queryset(self):
        return FoliarDrenchApplicator.objects.filter(group=self.get_group())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Foliar Applicators'
        return context


class FoliarDrenchApplicatorCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = FoliarDrenchApplicator
    form_class = FoliarDrenchApplicatorForm
    template_name = 'foliars/foliar_drench_applicator_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Foliar applicator created successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('foliars:foliar_drench_applicator_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Create Foliar Applicator'
        context['submit_text'] = 'Create'
        return context


class FoliarDrenchApplicatorUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = FoliarDrenchApplicator
    form_class = FoliarDrenchApplicatorForm
    template_name = 'foliars/foliar_drench_applicator_form.html'
    
    def get_queryset(self):
        return FoliarDrenchApplicator.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Foliar applicator updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('foliars:foliar_drench_applicator_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Update Foliar Applicator: {self.object.name}'
        context['submit_text'] = 'Update'
        return context


class FoliarDrenchApplicatorDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = FoliarDrenchApplicator
    template_name = 'foliars/foliar_drench_applicator_confirm_delete.html'
    success_url = reverse_lazy('foliars:foliar_drench_applicator_list')
    
    def get_queryset(self):
        return FoliarDrenchApplicator.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, _('Foliar applicator deleted successfully.'))
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Delete Foliar Applicator'
        return context


class FoliarDrenchApplicatorDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = FoliarDrenchApplicator
    template_name = 'foliars/foliar_drench_applicator_detail.html'
    context_object_name = 'foliar_drench_applicator'
    
    def get_queryset(self):
        return FoliarDrenchApplicator.objects.filter(group=self.get_group())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Foliar Applicator: {self.object.name}'
        return context


class FoliarDrenchApplicatorDuplicateView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = FoliarDrenchApplicator
    
    def get_queryset(self):
        return FoliarDrenchApplicator.objects.filter(group=self.get_group())
    
    def get(self, request, *args, **kwargs):
        original_applicator = self.get_object()
        
        # Create a new applicator with the same attributes
        new_applicator = FoliarDrenchApplicator(
            group=self.get_group(),
            name=f"Copy of {original_applicator.name}",
            description=original_applicator.description,
            tank_size=original_applicator.tank_size,
            backpack=original_applicator.backpack,
            agitation=original_applicator.agitation
        )
        new_applicator.save()
        
        messages.success(request, _(f'Foliar applicator duplicated successfully. You can now edit the copy.'))
        return redirect('foliars:foliar_drench_applicator_update', pk=new_applicator.pk)


class FoliarDrenchApplicationSummaryView(LoginRequiredMixin, GroupRequiredMixin, TemplateView):
    # Default template
    template_name = 'foliars/foliar_drench_application_summary.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Application Summary'
        
        # Get schedule IDs and type from query parameters
        schedule_ids_param = self.request.GET.get('schedule_ids', '')
        
        if not schedule_ids_param:
            messages.error(self.request, _('No schedules selected.'))
            return context
        
        # Parse schedule IDs
        try:
            schedule_ids = [int(id) for id in schedule_ids_param.split(',') if id.isdigit()]
        except ValueError:
            messages.error(self.request, _('Invalid schedule selection.'))
            return context
        
        # Get selected schedules (regular foliars only)
        schedules = FoliarDrenchSchedule.objects.filter(
            id__in=schedule_ids,
            group=self.get_group()
        ).select_related(
            'foliar_drench_recipe',
            'foliar_drench_crop',
            'foliar_drench_applicator'
        )
        
        if not schedules:
            messages.error(self.request, _('No schedules found with the selected IDs.'))
            return context
        
        # Prepare data for display
        application_data = []
        for schedule in schedules:
            # Skip schedules without applicator
            if not schedule.foliar_drench_applicator:
                continue
                
            acres_coverage = schedule.acre_coverage()
            tank_size = schedule.foliar_drench_applicator.tank_size
            if schedule.water_mode == WaterMode.USE_APPLICATOR:
                total_water = Decimal(str(tank_size))
                water_needed_per_acre = total_water / Decimal(str(acres_coverage)) if acres_coverage else Decimal('0')
                tanks_needed_val = 1
            else:
                water_needed_per_acre = Decimal(str(schedule.water_required_for_application))
                total_water = water_needed_per_acre * Decimal(str(acres_coverage))
                tanks_needed_val = schedule.number_of_tanks()

            schedule_data = {
                'id': schedule.id,
                'scheduled_date': schedule.scheduled_date,
                'recipe_title': schedule.foliar_drench_recipe.name,
                'crop_name': schedule.foliar_drench_crop.crop_name,
                'crop_description': schedule.foliar_drench_crop.description,
                'applicator_name': schedule.foliar_drench_applicator,
                'water_mode': schedule.water_mode,
                'water_needed_per_acre': water_needed_per_acre,
                'total_water_needed': total_water,
                'acres': acres_coverage,
                'tank_size': tank_size,
                'tanks_needed': tanks_needed_val,
                'products': []
            }
            
            # Get recipe items
            recipe_items = FoliarDrenchRecipeItem.objects.filter(
                foliar_drench_recipe=schedule.foliar_drench_recipe
            ).select_related('foliar_drench_product')
            
            for item in recipe_items:
                acres_to_apply = schedule.acre_coverage()
                tanks_needed = schedule.number_of_tanks()

                if item.ml_per_gallon:
                    # ml per gallon mode: quantity = ml_per_gallon * gallons of water
                    quantity_needed = item.ml_per_gallon * total_water
                    new_quantity_per_full_tank = item.ml_per_gallon * tank_size
                    if tanks_needed >= 1:
                        remainder_water = total_water - (tank_size * int(tanks_needed))
                        new_quantity_per_partial_tank = item.ml_per_gallon * remainder_water if remainder_water > 0 else Decimal('0')
                    else:
                        new_quantity_per_partial_tank = quantity_needed
                    tank_product_full_unit = 'ml'
                    tank_product_partial_unit = 'ml'
                    product_data = {
                        'product_name': item.foliar_drench_product.product_name,
                        'rate_mode': 'ml_per_gallon',
                        'ml_per_gallon': item.ml_per_gallon,
                        'acres_to_apply': acres_to_apply,
                        'quantity_needed': quantity_needed,
                        'unit': 'ml',
                        'tanks_needed': tanks_needed,
                        'quantity_per_full_tank': new_quantity_per_full_tank,
                        'tank_full_unit': tank_product_full_unit,
                        'tank_partial_unit': tank_product_partial_unit,
                        'quantity_per_partial_tank': new_quantity_per_partial_tank,
                    }
                else:
                    # Rate per acre mode
                    base_rate_per_acre = item.rate_per_acre
                    quantity_needed = base_rate_per_acre * Decimal(str(acres_to_apply))

                    tank_product_partial_unit = item.rate_unit # for small units, this may not change...like grams
                    tank_product_full_unit = item.rate_unit # for small units, this may not change...like grams

                    if tanks_needed < 1:
                        quantity_per_tank = quantity_needed
                        new_quantity_per_full_tank = 0
                        new_quantity_per_partial_tank = quantity_needed
                    else:
                        quantity_per_tank = quantity_needed / tanks_needed if tanks_needed > 0 else 0
                        new_quantity_per_full_tank = quantity_per_tank

                        amount_remainder = quantity_needed - (quantity_per_tank * int(tanks_needed))
                        new_quantity_per_partial_tank = amount_remainder

                    # Convert gallons to cups if quantity_per_tank is less than 1
                    if new_quantity_per_full_tank > 0 and item.rate_unit.lower() == 'gallon' and quantity_per_tank < Decimal('1'):
                        tank_product_full_unit = 'Cups'
                        new_quantity_per_full_tank = quantity_per_tank * Decimal('16')

                    # Convert gallons to cups if quantity_per_tank is less than 1
                    if new_quantity_per_partial_tank > 0 and item.rate_unit.lower() == 'gallon' and new_quantity_per_partial_tank < Decimal('1'):
                        tank_product_partial_unit = 'Cups'
                        new_quantity_per_partial_tank = new_quantity_per_partial_tank * Decimal('16')

                    # Convert pounds to ounces if quantity_per_tank is less than 1
                    if new_quantity_per_partial_tank > 0 and item.rate_unit.lower() == 'pound' and new_quantity_per_partial_tank < Decimal('1'):
                        tank_product_partial_unit = 'Ounces'
                        new_quantity_per_partial_tank = new_quantity_per_partial_tank * Decimal('16')

                    # Convert pounds to ounces if quantity_per_tank is less than 1
                    if new_quantity_per_full_tank > 0 and item.rate_unit.lower() == 'pound' and new_quantity_per_full_tank < Decimal('1'):
                        tank_product_full_unit = 'Ounces'
                        new_quantity_per_full_tank = new_quantity_per_full_tank * Decimal('16')

                    if new_quantity_per_full_tank > 0 and new_quantity_per_full_tank < 1 and item.foliar_drench_product.product_type.lower() == 'liquid':
                        # convert oz to ml
                        new_quantity_per_full_tank = new_quantity_per_full_tank * Decimal('29.5735')
                        tank_product_full_unit = 'ml'

                    if new_quantity_per_partial_tank > 0 and new_quantity_per_partial_tank < 1 and item.foliar_drench_product.product_type.lower() == 'liquid':
                        # convert oz to ml
                        new_quantity_per_partial_tank = new_quantity_per_partial_tank * Decimal('29.5735')
                        tank_product_partial_unit = 'ml'

                    if new_quantity_per_full_tank > 0 and new_quantity_per_full_tank < 1 and item.foliar_drench_product.product_type.lower() == 'dry':
                        # convert oz to g
                        new_quantity_per_full_tank = new_quantity_per_full_tank * Decimal('453.592')
                        tank_product_full_unit = 'g'

                    if new_quantity_per_partial_tank > 0 and new_quantity_per_partial_tank < 1 and item.foliar_drench_product.product_type.lower() == 'dry':
                        # convert oz to g
                        new_quantity_per_partial_tank = new_quantity_per_partial_tank * Decimal('453.592')
                        tank_product_partial_unit = 'g'

                    product_data = {
                        'product_name': item.foliar_drench_product.product_name,
                        'rate_mode': 'rate_per_acre',
                        'base_rate_per_acre': base_rate_per_acre,
                        'acres_to_apply': acres_to_apply,
                        'quantity_needed': quantity_needed,
                        'unit': item.rate_unit,
                        'tanks_needed': tanks_needed,
                        'quantity_per_full_tank': new_quantity_per_full_tank,
                        'tank_full_unit': tank_product_full_unit,
                        'tank_partial_unit': tank_product_partial_unit,
                        'quantity_per_partial_tank': new_quantity_per_partial_tank,
                    }
                
                schedule_data['products'].append(product_data)
            
            application_data.append(schedule_data)
        
        context['application_data'] = application_data
        return context

    def __gallons_to_gallons_and_cups(gallons: float):
        whole_gallons = int(gallons)
        cups = round((gallons - whole_gallons) * 16)  # 1 gallon = 16 cups
        return whole_gallons, cups
