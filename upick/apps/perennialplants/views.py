from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, View, FormView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy, reverse
from django.contrib import messages
from django.db.models import Q, Sum
from django.http import JsonResponse, HttpResponseRedirect, HttpResponse
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
# Financial analysis imports removed
from decimal import Decimal
import json

def convert_decimal_to_float(obj):
    """Recursively converts Decimal objects to floats for JSON serialization"""
    if isinstance(obj, Decimal):
        return float(obj)
    elif isinstance(obj, list):
        return [convert_decimal_to_float(item) for item in obj]
    elif isinstance(obj, dict):
        return {key: convert_decimal_to_float(value) for key, value in obj.items()}
    return obj

from .models import (
    PerennialPlant, 
    PerennialPlantPurchaseRecord, 
    PerennialPlantPurchaseItem, 
    PerennialPlantYearlyApplicationList, 
    PerennialPlantYearTask, 
    PerennialPlantPurchaseDocument
)
from .forms import (
    PerennialPlantForm, 
    PerennialPlantPurchaseRecordForm, 
    PerennialPlantPurchaseItemForm, 
    PerennialPlantYearlyApplicationListForm, 
    PerennialPlantYearTaskForm, 
    PerennialPlantPurchaseDocumentForm
)

# Helper function to get user's group
def get_user_group(request):
    """Get the user's active group or return None if user has no groups.
    Also adds an error message if the user has no groups.
    """
    if not request.user.groups.exists():
        messages.error(request, 'You must be a member of at least one group to perform this action. Please contact your administrator.')
        return None
    return request.user.groups.first()

class PerennialPlantListView(LoginRequiredMixin, ListView):
    model = PerennialPlant
    template_name = 'perennialplants/perennialplant_list.html'
    context_object_name = 'perennialplants'

    def get_queryset(self):
        return PerennialPlant.objects.filter(group__in=self.request.user.groups.all()).order_by('plant_type', 'name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['plant_types'] = dict(sorted(PerennialPlant._meta.get_field('plant_type').choices))
        context['page_app'] = 'perennialplants'
        context['page_name'] = 'perennialplant'
        context['page_action'] = 'list'
        return context

class PerennialPlantDetailView(LoginRequiredMixin, DetailView):
    model = PerennialPlant
    template_name = 'perennialplants/perennialplant_detail.html'
    context_object_name = 'perennialplant'

    def get_queryset(self):
        return PerennialPlant.objects.filter(group__in=self.request.user.groups.all())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        perennialplant = self.get_object()
        context['page_app'] = 'perennialplants'
        context['page_name'] = 'perennialplant'
        context['page_action'] = 'detail'
        next_plant = PerennialPlant.objects.filter(name__gt=perennialplant.name, group__in=self.request.user.groups.all()).order_by('name').first()
        context['next_plant'] = next_plant if next_plant else PerennialPlant.objects.filter(group__in=self.request.user.groups.all()).order_by('name').first()
        return context

class PerennialPlantSearchView(LoginRequiredMixin, ListView):
    model = PerennialPlant
    template_name = 'perennialplants/perennialplant_list.html'
    context_object_name = 'perennialplants'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['plant_types'] = dict(sorted(PerennialPlant._meta.get_field('plant_type').choices))
        context['page_app'] = 'perennialplants'
        context['page_name'] = 'perennialplant'
        context['page_action'] = 'list'
        context['search_query'] = self.request.GET.get('q', '')
        context['selected_type'] = self.request.GET.get('type', '')
        return context

    def get_queryset(self):
        queryset = PerennialPlant.objects.filter(group__in=self.request.user.groups.all())
        q = self.request.GET.get('q')
        plant_type = self.request.GET.get('type')
        
        if q:
            queryset = queryset.filter(
                Q(name__icontains=q) |
                Q(description__icontains=q)
            )
        
        if plant_type:
            queryset = queryset.filter(plant_type=plant_type)
            
        return queryset

class PerennialPlantCreateView(LoginRequiredMixin, CreateView):
    model = PerennialPlant
    form_class = PerennialPlantForm
    template_name = 'perennialplants/perennialplant_form.html'

    def form_valid(self, form):
        instance = form.save(commit=False)
        instance.group = self.request.user.groups.first()
        if not instance.group:
            messages.error(self.request, 'You must be a member of at least one group to create a perennial plant.')
            return self.form_invalid(form)
        instance.save()
        # Save many-to-many relationships
        form.save_m2m()
        messages.success(self.request, 'Perennial plant created successfully!')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('perennialplants:detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'perennialplants'
        context['page_name'] = 'perennialplant'
        context['page_action'] = 'form'
        context['groups'] = get_user_group(self.request)
        return context

class PerennialPlantUpdateView(LoginRequiredMixin, UpdateView):
    model = PerennialPlant
    form_class = PerennialPlantForm
    template_name = 'perennialplants/perennialplant_form.html'

    def get_queryset(self):
        return PerennialPlant.objects.filter(group__in=self.request.user.groups.all())

    def get_success_url(self):
        return reverse_lazy('perennialplants:detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Perennial plant updated successfully!')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'perennialplants'
        context['page_name'] = 'perennialplant'
        context['page_action'] = 'form'
        context['search_query'] = self.request.GET.get('q', '')
        context['selected_type'] = self.request.GET.get('type', '')
        return context

class PerennialPlantDeleteView(LoginRequiredMixin, DeleteView):
    model = PerennialPlant
    success_url = reverse_lazy('perennialplants:list')
    template_name = 'perennialplants/perennialplant_confirm_delete.html'

    def get_queryset(self):
        return PerennialPlant.objects.filter(group__in=self.request.user.groups.all())
    
    def delete(self, request, *args, **kwargs):
        perennialplant = self.get_object()
        messages.success(request, f'Perennial plant "{perennialplant.name}" was deleted successfully!')
        return super().delete(request, *args, **kwargs)

class PerennialPlantDuplicateView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        original_plant = get_object_or_404(PerennialPlant, pk=kwargs['pk'], group__in=request.user.groups.all())
    
        new_plant = PerennialPlant.objects.create(
            group=original_plant.group,
            supplier=original_plant.supplier,
            perennialplantyearlyapplicationlist=original_plant.perennialplantyearlyapplicationlist,
            name=f'{original_plant.name} (Copy)',
            plant_type=original_plant.plant_type,
            description=original_plant.description,
            root_stock=original_plant.root_stock,
            spacing_between_plants=original_plant.spacing_between_plants,
            spacing_between_rows=original_plant.spacing_between_rows,
            years_to_maturity=original_plant.years_to_maturity,
            pruning_season=original_plant.pruning_season,
            pruning_notes=original_plant.pruning_notes,
            harvest_start_date=original_plant.harvest_start_date,
            harvest_end_date=original_plant.harvest_end_date,
            height_at_maturity=original_plant.height_at_maturity,
            width_at_maturity=original_plant.width_at_maturity,
            pollination_requirements=original_plant.pollination_requirements,
            disease_resistance=original_plant.disease_resistance,
            pest_susceptibility=original_plant.pest_susceptibility,
            research_notes=original_plant.research_notes
        )
        messages.success(request, 'Perennial plant duplicated successfully!')
        return redirect('perennialplants:edit', pk=new_plant.pk)


# PerennialPlantPurchaseRecord Views
class PurchaseRecordListView(LoginRequiredMixin, ListView):
    model = PerennialPlantPurchaseRecord
    template_name = 'perennialplants/purchase_record_list.html'
    context_object_name = 'purchase_records'

    def get_queryset(self):
        return PerennialPlantPurchaseRecord.objects.filter(group__in=self.request.user.groups.all())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'perennialplants'
        context['page_name'] = 'purchase_record'
        context['page_action'] = 'list'
        return context


class PurchaseRecordDetailView(LoginRequiredMixin, DetailView):
    model = PerennialPlantPurchaseRecord
    template_name = 'perennialplants/purchase_record_detail.html'
    context_object_name = 'purchase_record'

    def get_queryset(self):
        return PerennialPlantPurchaseRecord.objects.filter(group__in=self.request.user.groups.all())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        purchase_record = self.get_object()
        purchase_record_items = purchase_record.perennialplantpurchaseitem_set.filter(purchase_record=purchase_record)
        context['purchase_record_items'] = purchase_record_items
        context['page_app'] = 'perennialplants'
        context['page_name'] = 'purchase_record'
        context['page_action'] = 'detail'
        context['purchase_item_form'] = PerennialPlantPurchaseItemForm(
            purchase_record=purchase_record,
            purchase_record_items=purchase_record_items
        )
        context['document_form'] = PerennialPlantPurchaseDocumentForm()
        context['documents'] = purchase_record.documents.all()
        context['perennial_plants'] = PerennialPlant.objects.filter(group__in=self.request.user.groups.all())
        return context


class PurchaseRecordCreateView(LoginRequiredMixin, CreateView):
    model = PerennialPlantPurchaseRecord
    form_class = PerennialPlantPurchaseRecordForm
    template_name = 'perennialplants/purchase_record_form.html'

    def form_valid(self, form):
        instance = form.save(commit=False)
        group = get_user_group(self.request)
        if not group:
            return self.form_invalid(form)
        instance.group = group
        instance.save()
        messages.success(self.request, 'Purchase record created successfully!')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('perennialplants:purchase_record_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'perennialplants'
        context['page_name'] = 'purchase_record'
        context['page_action'] = 'form'
        return context


class PurchaseRecordUpdateView(LoginRequiredMixin, UpdateView):
    model = PerennialPlantPurchaseRecord
    form_class = PerennialPlantPurchaseRecordForm
    template_name = 'perennialplants/purchase_record_form.html'

    def get_queryset(self):
        return PerennialPlantPurchaseRecord.objects.filter(group__in=self.request.user.groups.all())

    def get_success_url(self):
        return reverse_lazy('perennialplants:purchase_record_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Purchase record updated successfully!')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'perennialplants'
        context['page_name'] = 'purchase_record'
        context['page_action'] = 'form'
        return context


class PurchaseRecordDeleteView(LoginRequiredMixin, DeleteView):
    model = PerennialPlantPurchaseRecord
    success_url = reverse_lazy('perennialplants:purchase_record_list')
    template_name = 'perennialplants/purchase_record_confirm_delete.html'

    def get_queryset(self):
        return PerennialPlantPurchaseRecord.objects.filter(group__in=self.request.user.groups.all())
    
    def delete(self, request, *args, **kwargs):
        purchase_record = self.get_object()
        messages.success(request, f'Purchase record for {purchase_record.purchase_date} was deleted successfully!')
        return super().delete(request, *args, **kwargs)


class PurchaseItemCreateView(LoginRequiredMixin, CreateView):
    model = PerennialPlantPurchaseItem
    form_class = PerennialPlantPurchaseItemForm
    template_name = 'perennialplants/purchase_record_detail.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        purchase_record_id = self.kwargs.get('purchase_record_id')
        purchase_record = get_object_or_404(PerennialPlantPurchaseRecord, id=purchase_record_id, group__in=self.request.user.groups.all())
        kwargs['purchase_record'] = purchase_record
        return kwargs
    
    def form_valid(self, form):
        purchase_record_id = self.kwargs.get('purchase_record_id')
        purchase_record = get_object_or_404(PerennialPlantPurchaseRecord, id=purchase_record_id, group__in=self.request.user.groups.all())
        
        instance = form.save(commit=False)
        instance.purchase_record = purchase_record
        instance.group = self.request.user.groups.first()
        instance.save()
        
        messages.success(self.request, 'Purchase item added successfully!')
        return redirect('perennialplants:purchase_record_detail', pk=purchase_record_id)
    
    def form_invalid(self, form):
        purchase_record_id = self.kwargs.get('purchase_record_id')
        messages.error(self.request, 'Error adding purchase item. Please check the form.')
        return redirect('perennialplants:purchase_record_detail', pk=purchase_record_id)


class PurchaseItemUpdateView(LoginRequiredMixin, UpdateView):
    model = PerennialPlantPurchaseItem
    form_class = PerennialPlantPurchaseItemForm
    template_name = 'perennialplants/purchase_record_detail.html'
    
    def get_object(self):
        item_id = self.kwargs.get('item_id')
        return get_object_or_404(PerennialPlantPurchaseItem, id=item_id, purchase_record__group__in=self.request.user.groups.all())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        purchase_record_id = self.kwargs.get('purchase_record_id')
        purchase_record = get_object_or_404(PerennialPlantPurchaseRecord, id=purchase_record_id, group__in=self.request.user.groups.all())
        kwargs['purchase_record'] = purchase_record
        return kwargs
    
    def form_valid(self, form):
        purchase_record_id = self.kwargs.get('purchase_record_id')
        
        instance = form.save(commit=False)
        instance.save()
        
        messages.success(self.request, 'Purchase item updated successfully!')
        return redirect('perennialplants:purchase_record_detail', pk=purchase_record_id)
    
    def form_invalid(self, form):
        purchase_record_id = self.kwargs.get('purchase_record_id')
        messages.error(self.request, 'Error updating purchase item. Please check the form.')
        return redirect('perennialplants:purchase_record_detail', pk=purchase_record_id)


class PurchaseItemDeleteView(LoginRequiredMixin, View):
    def post(self, request, purchase_record_id, item_id):
        purchase_record = get_object_or_404(PerennialPlantPurchaseRecord, id=purchase_record_id, group__in=request.user.groups.all())
        purchase_item = get_object_or_404(PerennialPlantPurchaseItem, id=item_id, purchase_record__group__in=request.user.groups.all())
        
        # Get the plant name before deleting for the success message
        plant_name = purchase_item.perennialplant.name
        
        # Delete the purchase item
        purchase_item.delete()
        
        messages.success(request, f'Purchase item for {plant_name} was deleted successfully!')
        return redirect('perennialplants:purchase_record_detail', pk=purchase_record_id)


# PerennialPlantYearlyApplicationList Views
class ApplicationListView(LoginRequiredMixin, ListView):
    model = PerennialPlantYearlyApplicationList
    template_name = 'perennialplants/application_list.html'
    context_object_name = 'application_lists'

    def get_queryset(self):
        return PerennialPlantYearlyApplicationList.objects.filter(group__in=self.request.user.groups.all())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'perennialplants'
        context['page_name'] = 'application_list'
        context['page_action'] = 'list'
        return context


class ApplicationListDetailView(LoginRequiredMixin, DetailView):
    model = PerennialPlantYearlyApplicationList
    template_name = 'perennialplants/application_list_detail.html'
    context_object_name = 'application_list'

    def get_queryset(self):
        return PerennialPlantYearlyApplicationList.objects.filter(group__in=self.request.user.groups.all())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'perennialplants'
        context['page_name'] = 'application_list'
        context['page_action'] = 'detail'
        context['application_list_id'] = self.get_object().id
        context['tasks'] = PerennialPlantYearTask.objects.filter(
            perennialplantyearlyapplicationlist=self.get_object()
        )
        context['task_form'] = PerennialPlantYearTaskForm(application_list=self.get_object())
        return context


class ApplicationListCreateView(LoginRequiredMixin, CreateView):
    model = PerennialPlantYearlyApplicationList
    form_class = PerennialPlantYearlyApplicationListForm
    template_name = 'perennialplants/application_list_form.html'

    def form_valid(self, form):
        instance = form.save(commit=False)
        group = get_user_group(self.request)
        if not group:
            return self.form_invalid(form)
        instance.group = group
        instance.save()
        messages.success(self.request, 'Application list created successfully!')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('perennialplants:application_list_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'perennialplants'
        context['page_name'] = 'application_list'
        context['page_action'] = 'form'
        return context


class ApplicationListUpdateView(LoginRequiredMixin, UpdateView):
    model = PerennialPlantYearlyApplicationList
    form_class = PerennialPlantYearlyApplicationListForm
    template_name = 'perennialplants/application_list_form.html'

    def get_queryset(self):
        return PerennialPlantYearlyApplicationList.objects.filter(group__in=self.request.user.groups.all())

    def get_success_url(self):
        return reverse('perennialplants:application_list_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Application list updated successfully!')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'perennialplants'
        context['page_name'] = 'application_list'
        context['page_action'] = 'form'
        return context
 

class ApplicationListDeleteView(LoginRequiredMixin, DeleteView):
    model = PerennialPlantYearlyApplicationList
    success_url = reverse_lazy('perennialplants:application_list')
    template_name = 'perennialplants/application_list_confirm_delete.html'

    def get_queryset(self):
        return PerennialPlantYearlyApplicationList.objects.filter(group__in=self.request.user.groups.all())
    
    def delete(self, request, *args, **kwargs):
        application_list = self.get_object()
        messages.success(request, f'Application list "{application_list.title}" was deleted successfully!')
        return super().delete(request, *args, **kwargs)


# PerennialPlantYearTask Views
class YearTaskCreateView(LoginRequiredMixin, CreateView):
    model = PerennialPlantYearTask
    form_class = PerennialPlantYearTaskForm
    template_name = 'perennialplants/application_list_detail.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        application_list_id = self.kwargs.get('application_list_id')
        application_list = get_object_or_404(PerennialPlantYearlyApplicationList, id=application_list_id, group__in=self.request.user.groups.all())
        kwargs['application_list'] = application_list
        return kwargs

    def form_valid(self, form):
        instance = form.save(commit=False)
        application_list_id = self.kwargs.get('application_list_id')
        application_list = get_object_or_404(PerennialPlantYearlyApplicationList, id=application_list_id, group__in=self.request.user.groups.all())
        instance.perennialplantyearlyapplicationlist = application_list
        group = get_user_group(self.request)
        if not group:
            return self.form_invalid(form)
        instance.group = group
        instance.save()
        messages.success(self.request, 'Task created successfully!')
        return redirect('perennialplants:application_list_detail', pk=application_list_id)

    def form_invalid(self, form):
        application_list_id = self.kwargs.get('application_list_id')
        messages.error(self.request, 'There was an error creating the task. Please check the form.')
        return redirect('perennialplants:application_list_detail', pk=application_list_id)


class YearTaskUpdateView(LoginRequiredMixin, UpdateView):
    model = PerennialPlantYearTask
    form_class = PerennialPlantYearTaskForm
    template_name = 'perennialplants/year_task_form.html'

    def get_object(self):
        task_id = self.kwargs.get('task_id')
        application_list_id = self.kwargs.get('application_list_id')
        return get_object_or_404(
            PerennialPlantYearTask, 
            id=task_id, 
            perennialplantyearlyapplicationlist_id=application_list_id,
            group__in=self.request.user.groups.all()
        )

    def get_success_url(self):
        return reverse('perennialplants:application_list_detail', kwargs={'pk': self.kwargs.get('application_list_id')})

    def form_valid(self, form):
        messages.success(self.request, 'Task updated successfully!')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'perennialplants'
        context['page_name'] = 'year_task'
        context['page_action'] = 'form'
        context['application_list_id'] = self.kwargs.get('application_list_id')
        return context


class YearTaskDeleteView(LoginRequiredMixin, View):
    def post(self, request, application_list_id, task_id):
        task = get_object_or_404(
            PerennialPlantYearTask, 
            id=task_id, 
            perennialplantyearlyapplicationlist_id=application_list_id,
            perennialplantyearlyapplicationlist__group__in=request.user.groups.all()
        )
        task.delete()
        messages.success(request, 'Task deleted successfully!')
        return redirect('perennialplants:application_list_detail', pk=application_list_id)


class DocumentCreateView(LoginRequiredMixin, CreateView):
    model = PerennialPlantPurchaseDocument
    form_class = PerennialPlantPurchaseDocumentForm
    template_name = 'perennialplants/purchase_record_detail.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        purchase_record = get_object_or_404(
            PerennialPlantPurchaseRecord,
            id=self.kwargs['purchase_record_id'],
            group__in=self.request.user.groups.all()
        )
        kwargs['purchase_record'] = purchase_record
        return kwargs
        
    def form_valid(self, form):
        instance = form.save(commit=False)
        instance.perennial_plant_purchase_record_id = self.kwargs['purchase_record_id']
        instance.save()
        messages.success(self.request, 'Document uploaded successfully!')
        return super().form_valid(form)
        
    def get_success_url(self):
        return reverse('perennialplants:purchase_record_detail', kwargs={'pk': self.kwargs['purchase_record_id']})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'perennialplants'
        context['page_name'] = 'document'
        context['page_action'] = 'form'
        return context


class DocumentUpdateView(LoginRequiredMixin, UpdateView):
    model = PerennialPlantPurchaseDocument
    form_class = PerennialPlantPurchaseDocumentForm
    template_name = 'perennialplants/document_form.html'

    def get_object(self):
        return get_object_or_404(
            PerennialPlantPurchaseDocument,
            id=self.kwargs['document_id'],
            perennial_plant_purchase_record_id=self.kwargs['purchase_record_id'],
            perennial_plant_purchase_record__group__in=self.request.user.groups.all()
        )

    def get_success_url(self):
        return reverse('perennialplants:purchase_record_detail', kwargs={'pk': self.kwargs['purchase_record_id']})

    def form_valid(self, form):
        messages.success(self.request, 'Document updated successfully!')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'perennialplants'
        context['page_name'] = 'document'
        context['page_action'] = 'edit'
        context['purchase_record_id'] = self.kwargs['purchase_record_id']
        return context


class DocumentDeleteView(LoginRequiredMixin, View):
    def post(self, request, purchase_record_id, document_id):
        document = get_object_or_404(
            PerennialPlantPurchaseDocument,
            id=document_id,
            perennial_plant_purchase_record_id=purchase_record_id,
            perennial_plant_purchase_record__group__in=request.user.groups.all()
        )
        document.delete()
        messages.success(request, 'Document deleted successfully.')
        return redirect('perennialplants:purchase_record_detail', pk=purchase_record_id)


# Financial Analysis Views removed

# FinancialAnalysisCreateView, FinancialAnalysisUpdateView, and FinancialAnalysisDeleteView removed

# PerennialPlantAnalysisView removed


# ExportFinancialAnalysisPDFView removed
