from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse_lazy, reverse
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView
)
from django.http import JsonResponse, HttpResponse
from django.db.models import Q, Count
from django.utils import timezone
from datetime import date
import qrcode
from io import BytesIO
import base64
import uuid

from .models import SeedSavingRecord, SeedImage, ViabilityTest
from .forms import (
    SeedSavingRecordForm, SeedImageForm, ViabilityTestForm, 
    SeedSavingRecordFilterForm
)


class GroupRequiredMixin:
    """Mixin to ensure that the user is in the correct group"""
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            from django.shortcuts import redirect
            return redirect('authentication:login')
        
        if not request.user.groups.exists():
            messages.error(request, 'You must be assigned to a group to access this page.')
            from django.shortcuts import redirect
            return redirect('home')
        
        return super().dispatch(request, *args, **kwargs)
    
    def get_group(self):
        """Get the group of the current user"""
        return self.request.user.groups.first()


class SeedSavingRecordListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    """List view for seed saving records with filtering"""
    model = SeedSavingRecord
    template_name = 'seedmgr/seedsavingrecord_list.html'
    context_object_name = 'seed_records'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = SeedSavingRecord.objects.filter(
            group=self.get_group()
        ).select_related(
            'variety__variety_plant', 'parent_generation'
        ).prefetch_related('images', 'viability_tests')
        
        # Apply filters
        form = SeedSavingRecordFilterForm(self.request.GET)
        if form.is_valid():
            if form.cleaned_data.get('variety'):
                queryset = queryset.filter(variety=form.cleaned_data['variety'])
            
            if form.cleaned_data.get('harvest_year'):
                queryset = queryset.filter(harvest_year=form.cleaned_data['harvest_year'])
            
            if form.cleaned_data.get('seed_type'):
                queryset = queryset.filter(seed_type=form.cleaned_data['seed_type'])
            
            if form.cleaned_data.get('viability_status'):
                queryset = queryset.filter(viability_status=form.cleaned_data['viability_status'])
            
            if form.cleaned_data.get('needs_testing'):
                # Filter for records that need viability testing
                current_year = date.today().year
                queryset = queryset.filter(
                    Q(last_viability_test_date__isnull=True, harvest_year__lt=current_year) |
                    Q(harvest_year__lt=current_year-1, last_viability_test_date__lt=date.today().replace(year=date.today().year-1))
                )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = SeedSavingRecordFilterForm(self.request.GET)
        
        # Add summary statistics
        group_records = SeedSavingRecord.objects.filter(group=self.get_group())
        context['stats'] = {
            'total_records': group_records.count(),
            'current_year_records': group_records.filter(harvest_year=date.today().year).count(),
            'needs_testing': sum(1 for record in group_records if record.needs_viability_test),
            'varieties_count': group_records.values('variety').distinct().count(),
        }
        
        return context


class SeedSavingRecordDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    """Detail view for a single seed saving record"""
    model = SeedSavingRecord
    template_name = 'seedmgr/seedsavingrecord_detail.html'
    context_object_name = 'seed_record'
    
    def get_queryset(self):
        return SeedSavingRecord.objects.filter(
            group=self.get_group()
        ).select_related(
            'variety__variety_plant', 'parent_generation'
        ).prefetch_related(
            'images', 'viability_tests', 'offspring_generations'
        )
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Add forms for adding images and viability tests
        context['image_form'] = SeedImageForm()
        context['viability_form'] = ViabilityTestForm()
        
        # Generate QR code data
        qr_url = self.request.build_absolute_uri(self.object.get_absolute_url())
        context['qr_url'] = qr_url
        
        # Generate QR code image
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(qr_url)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        qr_code_base64 = base64.b64encode(buffer.getvalue()).decode()
        context['qr_code_image'] = qr_code_base64
        
        return context


class SeedSavingRecordCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    """Create view for new seed saving records"""
    model = SeedSavingRecord
    form_class = SeedSavingRecordForm
    template_name = 'seedmgr/seedsavingrecord_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, 'Seed saving record created successfully!')
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('seedmgr:detail', kwargs={'pk': self.object.pk})


class SeedSavingRecordUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    """Update view for editing seed saving records"""
    model = SeedSavingRecord
    form_class = SeedSavingRecordForm
    template_name = 'seedmgr/seedsavingrecord_form.html'
    
    def get_queryset(self):
        return SeedSavingRecord.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, 'Seed saving record updated successfully!')
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('seedmgr:detail', kwargs={'pk': self.object.pk})


class SeedSavingRecordDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    """Delete view for seed saving records"""
    model = SeedSavingRecord
    template_name = 'seedmgr/seedsavingrecord_confirm_delete.html'
    success_url = reverse_lazy('seedmgr:list')
    
    def get_queryset(self):
        return SeedSavingRecord.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Seed saving record deleted successfully!')
        return super().delete(request, *args, **kwargs)


class SeedImageCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    """AJAX view for adding images to seed records"""
    model = SeedImage
    form_class = SeedImageForm
    
    def form_valid(self, form):
        seed_record = get_object_or_404(
            SeedSavingRecord, 
            pk=self.kwargs['seed_record_pk'],
            group=self.get_group()
        )
        form.instance.seed_record = seed_record
        
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            form.save()
            return JsonResponse({
                'success': True,
                'message': 'Image uploaded successfully!'
            })
        else:
            messages.success(self.request, 'Image uploaded successfully!')
            form.save()
            return redirect('seedmgr:detail', pk=seed_record.pk)
    
    def form_invalid(self, form):
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'errors': form.errors
            })
        else:
            messages.error(self.request, 'Error uploading image. Please check the form.')
            seed_record_pk = self.kwargs['seed_record_pk']
            return redirect('seedmgr:detail', pk=seed_record_pk)


class SeedImageDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    """Delete view for seed images"""
    model = SeedImage
    
    def get_queryset(self):
        return SeedImage.objects.filter(seed_record__group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        image = self.get_object()
        seed_record_pk = image.seed_record.pk
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            image.delete()
            return JsonResponse({
                'success': True,
                'message': 'Image deleted successfully!'
            })
        else:
            messages.success(request, 'Image deleted successfully!')
            image.delete()
            return redirect('seedmgr:detail', pk=seed_record_pk)


class ViabilityTestCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    """AJAX view for adding viability tests to seed records"""
    model = ViabilityTest
    form_class = ViabilityTestForm
    
    def form_valid(self, form):
        seed_record = get_object_or_404(
            SeedSavingRecord,
            pk=self.kwargs['seed_record_pk'],
            group=self.get_group()
        )
        form.instance.seed_record = seed_record
        
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            test = form.save()
            return JsonResponse({
                'success': True,
                'message': f'Viability test recorded! Germination rate: {test.germination_percentage}%'
            })
        else:
            test = form.save()
            messages.success(
                self.request, 
                f'Viability test recorded! Germination rate: {test.germination_percentage}%'
            )
            return redirect('seedmgr:detail', pk=seed_record.pk)
    
    def form_invalid(self, form):
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'errors': form.errors
            })
        else:
            messages.error(self.request, 'Error recording test. Please check the form.')
            seed_record_pk = self.kwargs['seed_record_pk']
            return redirect('seedmgr:detail', pk=seed_record_pk)


class ViabilityTestDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    """Delete view for viability tests"""
    model = ViabilityTest
    
    def get_queryset(self):
        return ViabilityTest.objects.filter(seed_record__group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        test = self.get_object()
        seed_record_pk = test.seed_record.pk
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            test.delete()
            return JsonResponse({
                'success': True,
                'message': 'Viability test deleted successfully!'
            })
        else:
            messages.success(request, 'Viability test deleted successfully!')
            test.delete()
            return redirect('seedmgr:detail', pk=seed_record_pk)


@login_required
def generate_qr_label(request, pk):
    """Generate a printable QR code label for a seed record"""
    # Check if user has a group
    if not request.user.groups.exists():
        messages.error(request, 'You must be assigned to a group to access this page.')
        return redirect('home')
    
    user_group = request.user.groups.first()
    seed_record = get_object_or_404(
        SeedSavingRecord,
        pk=pk,
        group=user_group
    )
    
    # Update the QR code data and mark as printed
    qr_url = request.build_absolute_uri(seed_record.get_absolute_url())
    seed_record.qr_code_data = qr_url
    seed_record.label_printed = True
    seed_record.label_printed_date = date.today()
    seed_record.save()
    
    # Generate QR code image
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(qr_url)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    qr_code_base64 = base64.b64encode(buffer.getvalue()).decode()
    
    context = {
        'seed_record': seed_record,
        'qr_url': qr_url,
        'qr_code_image': qr_code_base64,
    }
    
    return render(request, 'seedmgr/qr_label.html', context)


@login_required
def print_multiple_labels(request):
    """Generate printable QR code labels for multiple seed records"""
    # Check if user has a group
    if not request.user.groups.exists():
        messages.error(request, 'You must be assigned to a group to access this page.')
        return redirect('home')
    
    user_group = request.user.groups.first()
    
    # Get the list of record IDs from the query parameters
    record_ids = request.GET.get('ids', '').split(',')
    
    if not record_ids or record_ids[0] == '':
        messages.error(request, 'No seed records selected for printing labels.')
        return redirect('seedmgr:list')
    
    # Get all the selected seed records
    seed_records = []
    qr_codes = []
    
    # Limit to 12 labels per page (3 columns × 4 rows) to ensure they fit on a single page
    max_labels_per_page = 12
    record_ids = record_ids[:max_labels_per_page]
    
    for record_id in record_ids:
        try:
            seed_record = SeedSavingRecord.objects.get(
                pk=record_id,
                group=user_group
            )
            
            # Update the QR code data and mark as printed
            qr_url = request.build_absolute_uri(seed_record.get_absolute_url())
            seed_record.qr_code_data = qr_url
            seed_record.label_printed = True
            seed_record.label_printed_date = date.today()
            seed_record.save()
            
            # Generate QR code image - reduce box size for better fit on page
            qr = qrcode.QRCode(version=1, box_size=8, border=4)
            qr.add_data(qr_url)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            buffer = BytesIO()
            img.save(buffer, format='PNG')
            buffer.seek(0)
            
            qr_code_base64 = base64.b64encode(buffer.getvalue()).decode()
            
            seed_records.append(seed_record)
            qr_codes.append({
                'seed_record': seed_record,
                'qr_url': qr_url,
                'qr_code_image': qr_code_base64,
            })
            
        except (SeedSavingRecord.DoesNotExist, ValueError):
            # Skip invalid IDs
            continue
    
    if not seed_records:
        messages.error(request, 'No valid seed records found for printing labels.')
        return redirect('seedmgr:list')
    
    # Calculate rows needed based on number of labels (3 columns per row)
    total_labels = len(qr_codes)
    rows_needed = (total_labels + 2) // 3  # Ceiling division to get number of rows
    
    context = {
        'qr_codes': qr_codes,
        'count': len(qr_codes),
        'rows_needed': rows_needed,
        'max_labels': max_labels_per_page,
    }
    
    return render(request, 'seedmgr/multiple_qr_labels.html', context)


@login_required
def duplicate_seed_record(request, pk):
    """Duplicate an existing seed saving record"""
    # Check if user has a group
    if not request.user.groups.exists():
        messages.error(request, 'You must be assigned to a group to access this page.')
        return redirect('home')
    
    user_group = request.user.groups.first()
    
    # Get the original record
    original_record = get_object_or_404(
        SeedSavingRecord,
        pk=pk,
        group=user_group
    )
    
    # Create a new record by setting pk to None (this creates a copy)
    new_record = SeedSavingRecord(
        # Core seed information
        variety=original_record.variety,
        variety_name_override=original_record.variety_name_override,
        scientific_name=original_record.scientific_name,
        seed_type=original_record.seed_type,
        pollination_type=original_record.pollination_type,
        
        # Harvest and collection details
        harvest_year=original_record.harvest_year,
        harvest_date=original_record.harvest_date,
        harvest_location=original_record.harvest_location,
        
        # Source and lineage tracking
        seed_source=original_record.seed_source,
        parent_generation=original_record.parent_generation,
        generation_number=original_record.generation_number,
        
        # Plant performance and selection notes
        plant_performance_notes=original_record.plant_performance_notes,
        selection_criteria=original_record.selection_criteria,
        fruit_history=original_record.fruit_history,
        
        # Seed processing and storage
        processing_method=original_record.processing_method,
        processing_date=original_record.processing_date,
        storage_method=original_record.storage_method,
        storage_location=original_record.storage_location,
        storage_condition=original_record.storage_condition,
        
        # Quantity and viability
        estimated_seed_count=original_record.estimated_seed_count,
        weight_grams=original_record.weight_grams,
        
        # Viability testing
        last_viability_test_date=original_record.last_viability_test_date,
        last_viability_percentage=original_record.last_viability_percentage,
        viability_status=original_record.viability_status,
        
        # Additional notes and observations
        general_notes=original_record.general_notes,
        
        # Cross-pollination and isolation notes
        isolation_method=original_record.isolation_method,
        potential_crosses=original_record.potential_crosses,
        
        # Set the group and user
        group=user_group,
        created_by=request.user,
        
        # Reset these fields
        label_printed=False,
        label_printed_date=None,
        qr_code_data=None
    )
    
    # Save the new record
    new_record.save()
    
    messages.success(request, f'Successfully duplicated record for {new_record.display_variety_name}')
    return redirect('seedmgr:detail', pk=new_record.pk)
