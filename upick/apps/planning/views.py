import os
from django.contrib import messages
from django.urls import reverse_lazy, reverse
from django.views.generic import DetailView, UpdateView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import GardenConfiguration, AnnualPlantPurchaseRecord, AnnualPlantPurchaseItem, AnnualPlantPurchaseDocument
from .forms import GardenConfigurationForm, AnnualPlantPurchaseRecordForm, AnnualPlantPurchaseItemForm, DocumentForm
from django.views.generic import ListView, CreateView, DeleteView
from .models import Supplier
from django.shortcuts import redirect, get_object_or_404
from django.http import JsonResponse
from django.views import View
from .models import Plant, Variety
from .models import SupplierCategory

def get_user_group(request):
    """Get the user's active group or return None if user has no groups.
    Also adds an error message if the user has no groups.
    """
    if not request.user.groups.exists():
        messages.error(request, 'You must be a member of at least one group to perform this action. Please contact your administrator.')
        return None
    return request.user.groups.first()

# Supplier Views
class SupplierListView(LoginRequiredMixin, ListView):
    model = Supplier
    context_object_name = 'suppliers'
    template_name = 'planning/supplier_list.html'
    
    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.groups.exists():
            return queryset.filter(group__in=self.request.user.groups.all())
        return queryset.filter(group__isnull=True)

class SupplierDetailView(LoginRequiredMixin, DetailView):
    model = Supplier
    context_object_name = 'supplier'
    template_name = 'planning/supplier_detail.html'

    def get_queryset(self):
        return Supplier.objects.filter(group__in=self.request.user.groups.all())

class SupplierCreateView(LoginRequiredMixin, CreateView):
    model = Supplier
    template_name = 'planning/supplier_form.html'
    fields = ['name', 'website', 'contact_name', 'contact_email', 'contact_phone',
              'shipping_notes', 'account_number', 'notes', 'category']
    success_url = reverse_lazy('planning:supplier_list')

    def get_categories(self):
        # Sort categories alphabetically by their display label
        return sorted(SupplierCategory.choices, key=lambda x: x[1])

    def form_valid(self, form):
        if self.request.user.groups.exists():
            form.instance.group = self.request.user.groups.first()
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = self.get_categories()
        context['page_app'] = 'planning'
        context['page_name'] = 'suppliers'
        context['page_action'] = 'form'
        return context

class SupplierUpdateView(LoginRequiredMixin, UpdateView):
    model = Supplier
    template_name = 'planning/supplier_form.html'
    fields = ['name', 'website', 'contact_name', 'contact_email', 'contact_phone',
              'shipping_notes', 'account_number', 'notes', 'category']
    success_url = reverse_lazy('planning:supplier_list')

    def get_queryset(self):
        return Supplier.objects.filter(group__in=self.request.user.groups.all())

    def get_categories(self):
        # Sort categories alphabetically by their display label
        return sorted(SupplierCategory.choices, key=lambda x: x[1])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = self.get_categories()
        context['page_app'] = 'planning'
        context['page_name'] = 'suppliers'
        context['page_action'] = 'form'
        return context

class SupplierDeleteView(LoginRequiredMixin, DeleteView):
    model = Supplier
    template_name = 'planning/supplier_confirm_delete.html'
    success_url = reverse_lazy('planning:supplier_list')

    def get_queryset(self):
        return Supplier.objects.filter(group__in=self.request.user.groups.all())
class GardenConfigurationDetailView(LoginRequiredMixin, DetailView):
    model = GardenConfiguration
    template_name = 'planning/garden_configuration.html'
    context_object_name = 'config'
     
    def get_object(self):
        return GardenConfiguration.get_settings_group(get_user_group(self.request))
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['config'] = self.get_object()
        context['page_app'] = 'planning'
        context['page_name'] = 'garden_bed'
        context['page_action'] = 'view'
        return context

class GardenConfigurationUpdateView(LoginRequiredMixin,UpdateView):
    model = GardenConfiguration
    form_class = GardenConfigurationForm
    template_name = 'planning/garden_configuration_edit.html'
    success_url = reverse_lazy('planning:garden-configuration')

    def get_object(self):
        return GardenConfiguration.get_settings_group(get_user_group(self.request))

    def form_valid(self, form):
        instance = form.save(commit=False)
        instance.group = get_user_group(self.request)
        instance.save()
        messages.success(self.request, 'Garden configuration updated successfully.')
        return super().form_valid(form)


# AnnualPlantPurchaseRecord Views
class AnnualPurchaseRecordListView(LoginRequiredMixin, ListView):
    model = AnnualPlantPurchaseRecord
    template_name = 'planning/annual_purchase_record_list.html'
    context_object_name = 'purchase_records'

    def get_queryset(self):
        return AnnualPlantPurchaseRecord.objects.filter(group__in=self.request.user.groups.all())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'planning'
        context['page_name'] = 'annual_purchase_record'
        context['page_action'] = 'list'
        return context


class AnnualPurchaseRecordDetailView(LoginRequiredMixin, DetailView):
    model = AnnualPlantPurchaseRecord
    template_name = 'planning/annual_purchase_record_detail.html'
    context_object_name = 'purchase_record'

    def get_queryset(self):
        return AnnualPlantPurchaseRecord.objects.filter(group__in=self.request.user.groups.all())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        purchase_record_items = self.get_object().annualplantpurchaseitem_set.filter(purchase_record=self.get_object())
        context['purchase_record_items'] = purchase_record_items
        context['documents'] = AnnualPlantPurchaseDocument.objects.filter(annual_plant_purchase_record=self.get_object())
        context['item'] = self.get_object()
        context['page_app'] = 'planning'
        context['page_name'] = 'annual_purchase_record'
        context['page_action'] = 'detail'
        context['purchase_item_form'] = AnnualPlantPurchaseItemForm(purchase_record=self.get_object(),
        purchase_record_items=purchase_record_items)
        return context


class AnnualPurchaseRecordCreateView(LoginRequiredMixin, CreateView):
    model = AnnualPlantPurchaseRecord
    form_class = AnnualPlantPurchaseRecordForm
    template_name = 'planning/annual_purchase_record_form.html'

    def form_valid(self, form):
        instance = form.save(commit=False)
        group = get_user_group(self.request)
        if not group:
            return self.form_invalid(form)
        instance.group = group
        instance.save()
        messages.success(self.request, 'Annual purchase record created successfully!')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('planning:annual_purchase_record_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'planning'
        context['page_name'] = 'annual_purchase_record'
        context['page_action'] = 'form'
        return context


class AnnualPurchaseRecordUpdateView(LoginRequiredMixin, UpdateView):
    model = AnnualPlantPurchaseRecord
    form_class = AnnualPlantPurchaseRecordForm
    template_name = 'planning/annual_purchase_record_form.html'

    def get_queryset(self):
        return AnnualPlantPurchaseRecord.objects.filter(group__in=self.request.user.groups.all())

    def get_success_url(self):
        return reverse_lazy('planning:annual_purchase_record_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Annual purchase record updated successfully!')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'planning'
        context['page_name'] = 'annual_purchase_record'
        context['page_action'] = 'form'
        return context


class AnnualPurchaseRecordDeleteView(LoginRequiredMixin, DeleteView):
    model = AnnualPlantPurchaseRecord
    template_name = 'planning/annual_purchase_record_confirm_delete.html'

    def get_queryset(self):
        return AnnualPlantPurchaseRecord.objects.filter(group__in=self.request.user.groups.all())
    
    def get_success_url(self):
        return reverse_lazy('planning:annual_purchase_record_list')

    def delete(self, request, *args, **kwargs):
        purchase_record = self.get_object()
        messages.success(request, f'Annual purchase record for {purchase_record.purchase_date} was deleted successfully!')
        return super().delete(request, *args, **kwargs)


class AnnualPurchaseItemCreateView(LoginRequiredMixin, CreateView):
    model = AnnualPlantPurchaseItem
    form_class = AnnualPlantPurchaseItemForm
    template_name = 'planning/annual_purchase_record_detail.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        purchase_record_id = self.kwargs.get('purchase_record_id')
        purchase_record = get_object_or_404(AnnualPlantPurchaseRecord, id=purchase_record_id, group__in=self.request.user.groups.all())
        kwargs['purchase_record'] = purchase_record
        return kwargs
    
    def form_valid(self, form):
        purchase_record_id = self.kwargs.get('purchase_record_id')
        purchase_record = get_object_or_404(AnnualPlantPurchaseRecord, id=purchase_record_id, group__in=self.request.user.groups.all())
        
        instance = form.save(commit=False)
        instance.purchase_record = purchase_record
        instance.group = self.request.user.groups.first()
        instance.save()
        
        messages.success(self.request, 'Annual purchase item added successfully!')
        return redirect('planning:annual_purchase_record_detail', pk=purchase_record_id)
    
    def form_invalid(self, form):
        purchase_record_id = self.kwargs.get('purchase_record_id')
        messages.error(self.request, 'Error adding annual purchase item. Please check the form.')
        return redirect('planning:annual_purchase_record_detail', pk=purchase_record_id)


class AnnualPurchaseItemUpdateView(LoginRequiredMixin, UpdateView):
    model = AnnualPlantPurchaseItem
    form_class = AnnualPlantPurchaseItemForm
    template_name = 'planning/annual_purchase_record_detail.html'
    
    def get_object(self):
        item_id = self.kwargs.get('item_id')
        purchase_item = get_object_or_404(AnnualPlantPurchaseItem, id=item_id, purchase_record__group__in=self.request.user.groups.all())
        return purchase_item
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        purchase_record_id = self.kwargs.get('purchase_record_id')
        purchase_record = get_object_or_404(AnnualPlantPurchaseRecord, id=purchase_record_id, group__in=self.request.user.groups.all())
        kwargs['purchase_record'] = purchase_record
        return kwargs
    
    def form_valid(self, form):
        purchase_record_id = self.kwargs.get('purchase_record_id')
        
        instance = form.save(commit=False)
        instance.save()
        
        messages.success(self.request, 'Annual purchase item updated successfully!')
        return redirect('planning:annual_purchase_record_detail', pk=purchase_record_id)
    
    def form_invalid(self, form):
        purchase_record_id = self.kwargs.get('purchase_record_id')
        messages.error(self.request, 'Error updating annual purchase item. Please check the form.')
        return redirect('planning:annual_purchase_record_detail', pk=purchase_record_id)


class AnnualPurchaseItemDeleteView(LoginRequiredMixin, View):
    def post(self, request, purchase_record_id, item_id):
        purchase_item = get_object_or_404(AnnualPlantPurchaseItem, id=item_id, purchase_record__group__in=request.user.groups.all())
        purchase_record_id = purchase_item.purchase_record_id
        
        # Delete the purchase item
        purchase_item.delete()
        
        messages.success(request, f'Annual purchase item for {purchase_item.plant.name} was deleted successfully!')
        return redirect('planning:annual_purchase_record_detail', pk=purchase_record_id)


class GetVarietiesByPlant(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        from apps.security.throttling import AuthenticatedUserRateThrottle
        
        # Apply throttling manually for class-based view
        throttle = AuthenticatedUserRateThrottle()
        if not throttle.allow_request(request, self):
            response = JsonResponse({'error': 'Rate limit exceeded'}, status=429)
            response['Retry-After'] = str(throttle.wait())
            return response
            
        plant_id = request.GET.get('plant_id')
        plant = Plant.objects.get(id=plant_id)
        varieties = Variety.objects.filter(variety_plant=plant).values('id', 'variety_name')
        return JsonResponse(list(varieties), safe=False)


from django.http import JsonResponse

class DocumentCreateView(LoginRequiredMixin, CreateView):
    model = AnnualPlantPurchaseDocument
    form_class = DocumentForm
    template_name = 'planning/document_form.html'

    def get_success_url(self):
        return reverse('planning:annual_purchase_record_detail', args=[self.object.annual_plant_purchase_record.pk])

    def form_valid(self, form):
        form.instance.annual_plant_purchase_record = get_object_or_404(AnnualPlantPurchaseRecord, pk=self.kwargs['pk'], group__in=self.request.user.groups.all())
        instance = form.save(commit=False)
        if instance.pk is not None:
            if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'status': 'success',
                    'message': 'Document was already uploaded!',
                    'redirect_url': self.get_success_url()
                })
            return redirect(self.get_success_url())
        response = super().form_valid(form)
        messages.success(self.request, 'Document was successfully uploaded!')
        
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'success',
                'message': 'Document was successfully uploaded!',
                'redirect_url': self.get_success_url()
            })
        return response

    def form_invalid(self, form):
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'error',
                'errors': form.errors
            }, status=400)
        return super().form_invalid(form)

    def get(self, request, *args, **kwargs):
        # If it's an AJAX request, return 400 as we don't want to show the form directly
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'error',
                'message': 'Form cannot be accessed directly'
            }, status=400)
        # Redirect to the purchase record detail page if accessed directly
        return redirect('planning:annual_purchase_record_detail', pk=kwargs['pk'])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['purchase_record'] = get_object_or_404(AnnualPlantPurchaseRecord, pk=self.kwargs['pk'], group__in=self.request.user.groups.all())
        context['title'] = 'Add Document'
        return context

class DocumentUpdateView(LoginRequiredMixin, UpdateView):
    model = AnnualPlantPurchaseDocument
    form_class = DocumentForm
    template_name = 'planning/document_form.html'

    def get_queryset(self):
        return AnnualPlantPurchaseDocument.objects.filter(annual_plant_purchase_record__group__in=self.request.user.groups.all())

    def get_success_url(self):
        return reverse('planning:annual_purchase_record_detail', args=[self.object.annual_plant_purchase_record.pk])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['purchase_record'] = self.object.annual_plant_purchase_record
        context['title'] = 'Edit Document'
        return context

class DocumentDeleteView(LoginRequiredMixin, DeleteView):
    model = AnnualPlantPurchaseDocument

    def get_queryset(self):
        return AnnualPlantPurchaseDocument.objects.filter(annual_plant_purchase_record__group__in=self.request.user.groups.all())

    def get(self, request, *args, **kwargs):
        print("GET method called")
        return super().get(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        print("POST method called")
        return super().post(request, *args, **kwargs)
        
    def dispatch(self, request, *args, **kwargs):
        print(f"User: {request.user}, Authenticated: {request.user.is_authenticated}")
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        self.object = self.get_object()
        if self.object.file:
            if os.path.exists(self.object.file.path):
                os.remove(self.object.file.path)
        return reverse('planning:annual_purchase_record_detail', args=[self.object.annual_plant_purchase_record.pk])

    # for some reason this is not being called...leaving it here for now....
    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        if self.object.file:
            if os.path.exists(self.object.file.path):
                os.remove(self.object.file.path)
        return super().delete(request, *args, **kwargs)

class DocumentDetailView(LoginRequiredMixin, DetailView):
    model = AnnualPlantPurchaseDocument
    template_name = 'planning/document_detail.html'

    def get_queryset(self):
        return AnnualPlantPurchaseDocument.objects.filter(annual_plant_purchase_record__group__in=self.request.user.groups.all())

class DocumentListView(LoginRequiredMixin, ListView):
    model = AnnualPlantPurchaseDocument
    context_object_name = 'documents'
    template_name = 'planning/document_list.html'

    def get_queryset(self):
        record = get_object_or_404(AnnualPlantPurchaseRecord, pk=self.kwargs['pk'], group__in=self.request.user.groups.all())
        return record.documents.all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['record'] = get_object_or_404(AnnualPlantPurchaseRecord, pk=self.kwargs['pk'], group__in=self.request.user.groups.all())
        return context