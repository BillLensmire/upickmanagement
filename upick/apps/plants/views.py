from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, View
from django.views.generic.base import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy, reverse
from django.contrib import messages
from django.db.models import Q
from .models import Plant, Variety
from datetime import datetime
import requests
from bs4 import BeautifulSoup
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from .forms import PlantForm

# Create your views here.

def get_user_group(request):
    """Get the user's active group or return None if user has no groups.
    Also adds an error message if the user has no groups.
    """
    if not request.user.groups.exists():
        messages.error(request, 'You must be a member of at least one group to perform this action. Please contact your administrator.')
        return None
    return request.user.groups.first()

class PlantListView(LoginRequiredMixin, ListView):
    model = Plant
    template_name = 'plants/plant_list.html'
    context_object_name = 'plants'

    def get_queryset(self):
        return Plant.objects.filter(group__in=self.request.user.groups.all()).order_by('seed_type', 'name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['seed_types'] = dict(Plant._meta.get_field('seed_type').choices)
        context['page_app'] = 'plants'
        context['page_name'] = 'plant'
        context['page_action'] = 'list'
        return context

class PlantDetailView(LoginRequiredMixin, DetailView):
    model = Plant
    template_name = 'plants/plant_detail.html'
    context_object_name = 'plant'

    def get_queryset(self):
        return Plant.objects.filter(group__in=self.request.user.groups.all())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        plant = self.get_object()
        context['estimated_yield_per_season'] = (plant.estimated_yield_per_season_low + plant.estimated_yield_per_season_high) / 2
        context['estimated_yield_per_week'] = (plant.estimated_yield_per_week_low + plant.estimated_yield_per_week_high) / 2
        context['companion_plants'] = plant.companion_plants.filter(group__in=self.request.user.groups.all())
        context['varieties'] = Variety.objects.filter(variety_plant=plant, group__in=self.request.user.groups.all())
        context['page_app'] = 'plants'
        context['page_name'] = 'plant'
        context['page_action'] = 'detail'
        next_plant = Plant.objects.filter(name__gt=plant.name, group__in=self.request.user.groups.all()).order_by('name').first()
        context['next_plant'] = next_plant if next_plant else Plant.objects.filter(group__in=self.request.user.groups.all()).order_by('name').first()
        return context

class PlantSearchView(LoginRequiredMixin, ListView):
    model = Plant
    template_name = 'plants/plant_list.html'
    context_object_name = 'plants'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['seed_types'] = dict(Plant._meta.get_field('seed_type').choices)
        context['page_app'] = 'plants'
        context['page_name'] = 'plant'
        context['page_action'] = 'list'
        return context

    def get_queryset(self):
        queryset = Plant.objects.filter(group__in=self.request.user.groups.all())
        q = self.request.GET.get('q')
        season = self.request.GET.get('season')
        sun = self.request.GET.get('sun')
        plant_type = self.request.GET.get('type')
        
        if q:
            queryset = queryset.filter(
                Q(name__icontains=q) |
                Q(variety_name__icontains=q) |
                Q(description__icontains=q)
            )
        
        if season:
            queryset = queryset.filter(planting_season=season)
                
        if plant_type:
            queryset = queryset.filter(seed_type=plant_type)
            
        return queryset


class PlantCreateView(LoginRequiredMixin, CreateView):
    model = Plant
    template_name = 'plants/plant_form.html'
    form_class = PlantForm

    def form_valid(self, form):
        instance = form.save(commit=False)
        instance.group = get_user_group(self.request)
        if not instance.group:
            messages.error(self.request, 'You must be a member of at least one group to create a plant.')
            return self.form_invalid(form)
        instance.save()
        messages.success(self.request, 'Plant created successfully!')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('plants:detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'plants'
        context['page_name'] = 'plant'
        context['page_action'] = 'form'
        context['groups'] = get_user_group(self.request)
        return context


class PlantUpdateView(LoginRequiredMixin, UpdateView):
    model = Plant
    template_name = 'plants/plant_form.html'
    form_class = PlantForm

    def get_queryset(self):
        return Plant.objects.filter(group__in=self.request.user.groups.all())

    def get_success_url(self):
        return reverse_lazy('plants:detail', kwargs={'pk': self.object.pk})

    def get_cancel_url(self):
        return reverse_lazy('plants:detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        instance = form.save(commit=False)
        instance.group = get_user_group(self.request)
        if not instance.group:
            messages.error(self.request, 'You must be a member of at least one group to update a plant.')
            return self.form_invalid(form)
        instance.save()
        response = super().form_valid(form)
        messages.success(self.request, 'Plant updated successfully!')
        
        if 'save_and_next' in self.request.POST:
            next_url = self.get_next_url()
            if next_url:
                return redirect(next_url)
        
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        plant = self.object if self.object else None
        if plant:
            user_group = get_user_group(self.request)
            if user_group:
                next_plant = Plant.objects.filter(
                    group=user_group,
                    name__gt=plant.name
                ).order_by('name').first()
                if not next_plant:
                    next_plant = Plant.objects.filter(
                        group=user_group
                    ).order_by('name').first()
                context['next_plant'] = next_plant
        context['seed_types'] = dict(Plant._meta.get_field('seed_type').choices)
        context['search_query'] = self.request.GET.get('q', '')
        context['selected_type'] = self.request.GET.get('type', '')
        return context

    def get_next_url(self):
        next_plant = None
        if self.object:
            user_group = get_user_group(self.request)
            if user_group:
                next_plant = Plant.objects.filter(
                    group=user_group,
                    name__gt=self.object.name
                ).order_by('name').first()
                if not next_plant:
                    next_plant = Plant.objects.filter(
                        group=user_group
                    ).order_by('name').first()
        return reverse_lazy('plants:edit', kwargs={'pk': next_plant.pk}) if next_plant else None


class PlantDeleteView(LoginRequiredMixin, DeleteView):
    model = Plant
    success_url = reverse_lazy('plants:list')

    def get_queryset(self):
        return Plant.objects.filter(group__in=self.request.user.groups.all())
    
    def delete(self, request, *args, **kwargs):
        plant = self.get_object()
        messages.success(request, f'Plant "{plant.name}" was deleted successfully!')
        return super().delete(request, *args, **kwargs)


class VarietyListView(LoginRequiredMixin, ListView):
    model = Variety
    template_name = 'plants/variety_list.html'
    context_object_name = 'varieties'

    def get_queryset(self):
        return Variety.objects.filter(group=get_user_group(self.request))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['plant_list'] = Plant.objects.filter(group=get_user_group(self.request))
        context['page_app'] = 'plants'
        context['page_name'] = 'variety'
        context['page_action'] = 'list'
        return context

class VarietyDetailView(LoginRequiredMixin, DetailView):
    model = Variety
    template_name = 'plants/variety_detail.html'
    context_object_name = 'variety'

    def get_queryset(self):
        return Variety.objects.filter(group__in=self.request.user.groups.all())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        variety = self.get_object()
        next_variety = Variety.objects.filter(variety_name__gt=variety.variety_name, group__in=self.request.user.groups.all()).order_by('variety_name').first()
        context['next_variety'] = next_variety if next_variety else Variety.objects.filter(group__in=self.request.user.groups.all()).order_by('variety_name').first()
        context['page_app'] = 'plants'
        context['page_name'] = 'variety'
        context['page_action'] = 'detail'
        return context

class VarietySearchView(LoginRequiredMixin, ListView):
    model = Variety
    template_name = 'plants/variety_list.html'
    context_object_name = 'varieties'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'plants'
        context['page_name'] = 'variety'
        context['page_action'] = 'list'
        return context

    def get_queryset(self):
        queryset = Variety.objects.filter(group__in=self.request.user.groups.all())
        q = self.request.GET.get('q')
        plant = self.request.GET.get('plant')
        
        if q:
            queryset = queryset.filter(
                Q(variety_name__icontains=q) |
                Q(variety_description__icontains=q)
            )
        
        if plant:
            queryset = queryset.filter(variety_plant_id=plant)
            
        return queryset

class VarietyCreateView(LoginRequiredMixin, CreateView):
    model = Variety
    template_name = 'plants/variety_form.html'
    fields = [
        'variety_plant', 'variety_name', 'variety_description',
        'variety_planting_method', 'variety_spacing_between_plants', 'variety_spacing_between_rows',
        'variety_days_to_maturity', 'variety_days_from_seed_to_transplant',
        'variety_days_from_frost_to_transplant', 'variety_planting_season',
        'variety_open_pollinated', 'variety_plan_to_save_seed'
    ]
    success_url = reverse_lazy('plants:variety_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'plants'
        context['page_name'] = 'variety'
        context['page_action'] = 'create' if not self.object else 'update'
        return context

    def form_valid(self, form):
        group = get_user_group(self.request)
        if not group:
            messages.error(self.request, 'You must be a member of at least one group to create a variety.')
            return redirect('plants:variety_list')
        instance = form.save(commit=False)
        instance.group = group
        instance.plant = self.get_object().variety_plant
        instance.save()
        messages.success(self.request, 'Variety created successfully!')
        return super().form_valid(form)

class VarietyUpdateView(LoginRequiredMixin, UpdateView):
    model = Variety
    template_name = 'plants/variety_form.html'
    fields = [
        'variety_plant', 'variety_name', 'variety_description',
        'variety_planting_method', 'variety_spacing_between_plants', 'variety_spacing_between_rows',
        'variety_days_to_maturity', 'variety_days_from_seed_to_transplant',
        'variety_days_from_frost_to_transplant', 'variety_planting_season',
        'variety_open_pollinated', 'variety_plan_to_save_seed'
    ]

    def get_queryset(self):
        return Variety.objects.filter(group__in=self.request.user.groups.all())

    def get_success_url(self):
        return reverse('plants:variety_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        group = get_user_group(self.request)
        if not group:
            messages.error(self.request, 'You must be a member of at least one group to update a variety.')
            return redirect('plants:variety_list')
        instance = form.save(commit=False)
        instance.group = group
        instance.plant = self.get_object().variety_plant
        instance.save()
        messages.success(self.request, f'Variety "{form.instance.variety_name}" updated successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'plants'
        context['page_name'] = 'variety'
        context['page_action'] = 'update'
        return context

class VarietyDeleteView(LoginRequiredMixin, DeleteView):
    model = Variety
    success_url = reverse_lazy('plants:variety_list')

    def get_queryset(self):
        return Variety.objects.filter(group__in=self.request.user.groups.all())

    def delete(self, request, *args, **kwargs):
        variety = self.get_object()
        messages.success(request, f'Variety "{variety.variety_name}" deleted successfully.')
        return super().delete(request, *args, **kwargs)

@csrf_exempt
@require_POST
def update_varieties(request, pk):
    try:
        plant = Plant.objects.get(pk=pk, group__in=request.user.groups.all())
        # Update varieties with plant's specifications
        for variety in Variety.objects.filter(variety_plant=plant):
            variety.variety_days_to_maturity = plant.days_to_maturity
            variety.variety_days_from_seed_to_transplant = plant.days_from_seed_to_transplant
            variety.variety_days_from_frost_to_transplant = plant.days_from_frost_to_transplant
            variety.variety_days_to_germinate = plant.days_to_germinate
            variety.save()
        return JsonResponse({'success': True})
    except Plant.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Plant not found'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

class SearchMaturityView(LoginRequiredMixin, View):
    def post(self, request, pk):
        variety = get_object_or_404(Variety, pk=pk, group__in=request.user.groups.all())
        search_date = request.POST.get('search_date')

        # Perform web search (example implementation)
        try:
            query = f'{variety.variety_name} days to maturity'
            response = requests.get(f'https://www.google.com/search?q={query}')
            soup = BeautifulSoup(response.text, 'html.parser')

            # Extract relevant information (this is just an example)
            result_element = soup.find('div', class_='BNeawe')
            result = result_element.text if result_element else 'N/A'
            messages.info(request, f'Search result: {result}')
        except Exception as e:
            messages.error(request, f'Search failed: {str(e)}')

        return redirect('plants:variety_detail', pk=pk)

class PlantVarietyCreateView(LoginRequiredMixin, CreateView):
    model = Variety
    template_name = 'plants/variety_form.html'
    fields = [
        'variety_name', 'variety_description',
        'variety_planting_method', 'variety_spacing_between_plants', 'variety_spacing_between_rows',
        'variety_days_to_maturity', 'variety_days_from_seed_to_transplant',
        'variety_days_from_frost_to_transplant', 'variety_planting_season',
        'variety_open_pollinated', 'variety_plan_to_save_seed'
    ]
    
    def get_success_url(self):
        return reverse_lazy('plants:detail', kwargs={'pk': self.kwargs['plant_pk']})
    
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        plant = get_object_or_404(Plant, pk=self.kwargs['plant_pk'], group__in=self.request.user.groups.all())
        
        # Pre-populate form fields with values from the parent plant
        form.initial['variety_planting_method'] = plant.planting_method
        form.initial['variety_spacing_between_plants'] = plant.spacing_between_plants
        form.initial['variety_spacing_between_rows'] = plant.spacing_between_rows
        form.initial['variety_days_to_maturity'] = plant.days_to_maturity
        form.initial['variety_days_from_seed_to_transplant'] = plant.days_from_seed_to_transplant
        form.initial['variety_days_from_frost_to_transplant'] = plant.days_from_frost_to_transplant
        
        return form
    
    def form_valid(self, form):
        group = get_user_group(self.request)
        if not group:
            messages.error(self.request, 'You must be a member of at least one group to create a variety.')
            return redirect('plants:variety_list')
        instance = form.save(commit=False)
        instance.group = group
        instance.variety_plant = get_object_or_404(Plant, pk=self.kwargs['plant_pk'], group__in=self.request.user.groups.all())
        instance.save()
        messages.success(self.request, 'Variety added successfully!')
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['plant'] = get_object_or_404(Plant, pk=self.kwargs['plant_pk'], group__in=self.request.user.groups.all())
        context['page_app'] = 'plants'
        context['page_name'] = 'variety'
        context['page_action'] = 'form'
        return context
