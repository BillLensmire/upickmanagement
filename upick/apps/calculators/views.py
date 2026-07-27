from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import FormView, ListView, View, CreateView, UpdateView, DeleteView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy, reverse
from django.utils.translation import gettext_lazy as _
from django.contrib import messages
from django.http import HttpResponse, JsonResponse, HttpResponseRedirect
from decimal import Decimal
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from .forms import (BoronCalculatorForm, SoilBoronCalculatorForm, BoronSourceForm,
                    CoverCropSeedForm, CoverCropSeedPurchaseForm, CoverCropRecipeForm,
                    CoverCropRecipeItemForm, CoverCropCalculatorForm, PlantFamilyForm)
from .models import (BoronCalculation, SoilBoronCalculation, BoronSource,
                     CoverCropSeed, CoverCropSeedPurchase, CoverCropRecipe, CoverCropRecipeItem,
                     PlantFamily)


class GroupRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            from django.shortcuts import redirect
            return redirect('authentication:login')
        
        if not request.user.groups.exists():
            from django.contrib import messages
            messages.error(request, _('You must be assigned to a group to access this page.'))
            return redirect('home')
        
        return super().dispatch(request, *args, **kwargs)
    
    def get_group(self):
        return self.request.user.groups.first()


class BoronCalculatorView(LoginRequiredMixin, GroupRequiredMixin, FormView):
    template_name = 'calculators/rainfall_boron_calculator.html'
    form_class = BoronCalculatorForm
    success_url = reverse_lazy('calculators:rainfall_boron_calculator')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def get_initial(self):
        initial = super().get_initial()
        load_id = self.request.GET.get('load')
        if load_id:
            try:
                calc = BoronCalculation.objects.get(id=load_id, group=self.get_group())
                initial['bed_width'] = calc.bed_width
                initial['bed_length'] = calc.bed_length
                initial['boron_source'] = calc.boron_source_id
                if calc.annual_rainfall:
                    initial['annual_rainfall'] = calc.annual_rainfall
            except BoronCalculation.DoesNotExist:
                pass
        return initial
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Rainfall Replacement Boron Calculator'
        context['saved_calculations'] = BoronCalculation.objects.filter(group=self.get_group())[:10]
        
        # Only show results if explicitly requested via show_results flag
        if 'show_results' in self.request.session and self.request.session.pop('show_results'):
            if 'results' in self.request.session:
                context['results'] = self.request.session['results']
        
        return context
    
    def form_valid(self, form):
        bed_width = form.cleaned_data['bed_width']
        bed_length = form.cleaned_data['bed_length']
        boron_source = form.cleaned_data['boron_source']
        target_boron_rate = form.cleaned_data.get('target_boron_rate')
        annual_rainfall = form.cleaned_data.get('annual_rainfall')
        
        calculated_from_rainfall = False
        if annual_rainfall and not target_boron_rate:
            target_boron_rate = (annual_rainfall / Decimal('10')) * Decimal('0.5')
            calculated_from_rainfall = True
        
        bed_area_sq_ft = bed_width * bed_length
        bed_area_acres = bed_area_sq_ft / Decimal('43560')
        
        boron_percentage = boron_source.boron_fraction
        source_name = boron_source.name
        
        elemental_boron_needed = target_boron_rate * bed_area_acres
        source_material_needed = elemental_boron_needed / boron_percentage
        
        source_material_grams = source_material_needed * Decimal('453.592')
        source_material_kg = source_material_grams / Decimal('1000')
        
        results = {
            'bed_width': float(bed_width),
            'bed_length': float(bed_length),
            'bed_area_sq_ft': float(bed_area_sq_ft),
            'bed_area_acres': float(bed_area_acres),
            'boron_source': source_name,
            'boron_source_id': boron_source.id,
            'boron_percentage': float(boron_source.boron_percentage),
            'target_boron_rate': float(target_boron_rate),
            'elemental_boron_needed': float(elemental_boron_needed),
            'source_material_needed': float(source_material_needed),
            'source_material_grams': float(source_material_grams),
            'source_material_kg': float(source_material_kg),
            'calculated_from_rainfall': calculated_from_rainfall,
        }
        
        if annual_rainfall:
            results['annual_rainfall'] = float(annual_rainfall)
        
        self.request.session['results'] = results
        self.request.session['show_results'] = True
        
        if 'save_calculation' in self.request.POST:
            calculation = BoronCalculation.objects.create(
                group=self.get_group(),
                user=self.request.user,
                name=self.request.POST.get('calculation_name', ''),
                bed_width=bed_width,
                bed_length=bed_length,
                boron_source=boron_source,
                boron_source_name=source_name,
                boron_source_percentage=boron_source.boron_percentage,
                target_boron_rate=target_boron_rate,
                annual_rainfall=annual_rainfall,
                bed_area_sq_ft=bed_area_sq_ft,
                bed_area_acres=bed_area_acres,
                elemental_boron_needed=elemental_boron_needed,
                source_material_needed=source_material_needed,
                source_material_grams=source_material_grams,
                source_material_kg=source_material_kg
            )
            
            if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'message': _('Calculation saved successfully.')})
            else:
                messages.success(self.request, _('Calculation saved successfully.'))
        
        return super().form_valid(form)


class SoilBoronCalculatorView(LoginRequiredMixin, GroupRequiredMixin, FormView):
    template_name = 'calculators/soil_boron_calculator.html'
    form_class = SoilBoronCalculatorForm
    success_url = reverse_lazy('calculators:soil_boron_calculator')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def get_initial(self):
        initial = super().get_initial()
        load_id = self.request.GET.get('load')
        if load_id:
            try:
                calc = SoilBoronCalculation.objects.get(id=load_id, group=self.get_group())
                initial['bed_width'] = calc.bed_width
                initial['bed_length'] = calc.bed_length
                initial['current_boron_ppm'] = calc.current_boron_ppm
                initial['calcium_lbs_acre'] = calc.calcium_lbs_acre
                initial['target_boron_ppm'] = calc.target_boron_ppm
                initial['boron_source'] = calc.boron_source_id
            except SoilBoronCalculation.DoesNotExist:
                pass
        return initial
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Soil-Based Boron Calculator'
        context['saved_calculations'] = SoilBoronCalculation.objects.filter(group=self.get_group())[:10]
        
        # Only show results if explicitly requested via show_results flag
        if 'show_results' in self.request.session and self.request.session.pop('show_results'):
            if 'results' in self.request.session:
                context['results'] = self.request.session['results']
        
        return context
    
    def form_valid(self, form):
        bed_width = form.cleaned_data['bed_width']
        bed_length = form.cleaned_data['bed_length']
        current_boron_ppm = form.cleaned_data['current_boron_ppm']
        calcium_lbs_acre = form.cleaned_data['calcium_lbs_acre']
        target_boron_ppm = form.cleaned_data['target_boron_ppm']
        boron_source = form.cleaned_data['boron_source']
        
        bed_area_sq_ft = bed_width * bed_length
        bed_area_acres = bed_area_sq_ft / Decimal('43560')
        
        soil_weight_per_acre = Decimal('2000000')
        
        calcium_ppm = (calcium_lbs_acre / soil_weight_per_acre) * Decimal('1000000')
        
        recommended_boron_ppm = (calcium_ppm / Decimal('1000')) * target_boron_ppm
        
        boron_deficit_ppm = recommended_boron_ppm - current_boron_ppm
        
        elemental_boron_needed_lbs = (boron_deficit_ppm * soil_weight_per_acre) / Decimal('1000000')
        elemental_boron_for_bed = elemental_boron_needed_lbs * bed_area_acres
        
        boron_percentage = boron_source.boron_fraction
        source_name = boron_source.name
        
        source_material_needed = elemental_boron_for_bed / boron_percentage
        
        source_material_grams = source_material_needed * Decimal('453.592')
        source_material_kg = source_material_grams / Decimal('1000')
        
        boron_calcium_ratio_current = (current_boron_ppm / calcium_ppm) * Decimal('1000') if calcium_ppm > 0 else Decimal('0')
        boron_calcium_ratio_target = (recommended_boron_ppm / calcium_ppm) * Decimal('1000') if calcium_ppm > 0 else Decimal('0')
        
        results = {
            'bed_width': float(bed_width),
            'bed_length': float(bed_length),
            'bed_area_sq_ft': float(bed_area_sq_ft),
            'bed_area_acres': float(bed_area_acres),
            'calcium_lbs_acre': float(calcium_lbs_acre),
            'calcium_ppm': float(calcium_ppm),
            'target_boron_ppm': float(target_boron_ppm),
            'recommended_boron_ppm': float(recommended_boron_ppm),
            'current_boron_ppm': float(current_boron_ppm),
            'boron_deficit_ppm': float(boron_deficit_ppm),
            'boron_source': source_name,
            'boron_source_id': boron_source.id,
            'boron_percentage': float(boron_source.boron_percentage),
            'elemental_boron_needed_lbs': float(elemental_boron_needed_lbs),
            'elemental_boron_for_bed': float(elemental_boron_for_bed),
            'source_material_needed': float(source_material_needed),
            'source_material_grams': float(source_material_grams),
            'source_material_kg': float(source_material_kg),
            'boron_calcium_ratio_current': float(boron_calcium_ratio_current),
            'boron_calcium_ratio_target': float(boron_calcium_ratio_target),
        }
        
        self.request.session['results'] = results
        self.request.session['show_results'] = True
        
        if 'save_calculation' in self.request.POST:
            calculation = SoilBoronCalculation.objects.create(
                group=self.get_group(),
                user=self.request.user,
                name=self.request.POST.get('calculation_name', ''),
                bed_width=bed_width,
                bed_length=bed_length,
                current_boron_ppm=current_boron_ppm,
                calcium_lbs_acre=calcium_lbs_acre,
                target_boron_ppm=target_boron_ppm,
                boron_source=boron_source,
                boron_source_name=source_name,
                boron_source_percentage=boron_source.boron_percentage,
                calcium_ppm=calcium_ppm,
                recommended_boron_ppm=recommended_boron_ppm,
                boron_deficit_ppm=boron_deficit_ppm,
                bed_area_sq_ft=bed_area_sq_ft,
                bed_area_acres=bed_area_acres,
                elemental_boron_needed_lbs=elemental_boron_needed_lbs,
                elemental_boron_for_bed=elemental_boron_for_bed,
                source_material_needed=source_material_needed,
                source_material_grams=source_material_grams,
                source_material_kg=source_material_kg,
                boron_calcium_ratio_current=boron_calcium_ratio_current,
                boron_calcium_ratio_target=boron_calcium_ratio_target
            )
            
            if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'message': _('Calculation saved successfully.')})
            else:
                messages.success(self.request, _('Calculation saved successfully.'))
        
        return super().form_valid(form)


class BoronCalculationPDFView(LoginRequiredMixin, GroupRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        if 'results' not in request.session:
            messages.error(request, _('No calculation results to export.'))
            return redirect('calculators:rainfall_boron_calculator')
        
        results = request.session['results']
        
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="boron_calculation.pdf"'
        
        doc = SimpleDocTemplate(response, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2C5F2D'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        story.append(Paragraph("Rainfall Replacement Boron Application", title_style))
        story.append(Spacer(1, 0.3*inch))
        
        data = [
            ['Bed Dimensions', ''],
            ['Width:', f"{results['bed_width']:.2f} ft"],
            ['Length:', f"{results['bed_length']:.2f} ft"],
            ['Area:', f"{results['bed_area_sq_ft']:.2f} sq ft ({results['bed_area_acres']:.4f} acres)"],
            ['', ''],
            ['Application Details', ''],
            ['Boron Source:', f"{results['boron_source']} ({results['boron_percentage']:.1f}%)"],
            ['Target Rate:', f"{results['target_boron_rate']:.2f} lbs/acre"],
        ]
        
        if results.get('annual_rainfall'):
            data.append(['Annual Rainfall:', f"{results['annual_rainfall']:.2f} inches"])
            if results.get('calculated_from_rainfall'):
                data.append(['Note:', 'Target rate calculated from rainfall'])
        
        data.extend([
            ['Elemental Boron Needed:', f"{results['elemental_boron_needed']:.4f} lbs"],
            ['', ''],
            ['', ''],
            ['FINAL RESULT', ''],
            [f"{results['boron_source']} Needed:", f"{results['source_material_needed']:.2f} lbs"],
        ])
        
        if results['source_material_kg'] >= 1:
            data.append(['Metric:', f"{results['source_material_kg']:.2f} kg ({results['source_material_grams']:.0f} g)"])
        else:
            data.append(['Metric:', f"{results['source_material_grams']:.2f} grams"])
        
        table = Table(data, colWidths=[3*inch, 3.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C5F2D')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 5), (-1, 5), colors.HexColor('#2C5F2D')),
            ('TEXTCOLOR', (0, 5), (-1, 5), colors.whitesmoke),
            ('BACKGROUND', (0, 12), (-1, 12), colors.HexColor('#97BE11')),
            ('TEXTCOLOR', (0, 12), (-1, 12), colors.whitesmoke),
            ('FONTNAME', (0, 12), (-1, 12), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 12), (-1, 12), 14),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
        ]))
        
        story.append(table)
        doc.build(story)
        return response


class BoronCalculationDeleteView(LoginRequiredMixin, GroupRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        calculation = get_object_or_404(BoronCalculation, pk=kwargs['pk'], group=self.get_group())
        calculation.delete()
        messages.success(request, _('Calculation deleted successfully.'))
        return redirect('calculators:rainfall_boron_calculator')


class SoilBoronCalculationDeleteView(LoginRequiredMixin, GroupRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        calculation = get_object_or_404(SoilBoronCalculation, pk=kwargs['pk'], group=self.get_group())
        calculation.delete()
        messages.success(request, _('Calculation deleted successfully.'))
        return redirect('calculators:soil_boron_calculator')


class SoilBoronCalculationPDFView(LoginRequiredMixin, GroupRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        if 'results' not in request.session:
            messages.error(request, _('No calculation results to export.'))
            return redirect('calculators:soil_boron_calculator')
        
        results = request.session['results']
        
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="soil_boron_calculation.pdf"'
        
        doc = SimpleDocTemplate(response, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2C5F2D'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        story.append(Paragraph("Soil-Based Boron Calculator", title_style))
        story.append(Spacer(1, 0.3*inch))
        
        data = [
            ['Bed Dimensions', ''],
            ['Width:', f"{results['bed_width']:.2f} ft"],
            ['Length:', f"{results['bed_length']:.2f} ft"],
            ['Area:', f"{results['bed_area_sq_ft']:.2f} sq ft ({results['bed_area_acres']:.4f} acres)"],
            ['', ''],
            ['Soil Analysis', ''],
            ['Calcium:', f"{results['calcium_lbs_acre']:.2f} lbs/acre ({results['calcium_ppm']:.2f} PPM)"],
            ['Current Boron:', f"{results['current_boron_ppm']:.2f} PPM"],
            ['Recommended Boron:', f"{results['recommended_boron_ppm']:.2f} PPM (calculated from Ca)"],
            ['Boron Deficit:', f"{results['boron_deficit_ppm']:.2f} PPM"],
            ['', ''],
            ['Nutrient Ratios', ''],
            ['Current B:Ca Ratio:', f"{results['boron_calcium_ratio_current']:.2f}"],
            ['Target B:Ca Ratio:', f"{results['boron_calcium_ratio_target']:.2f}"],
            ['', ''],
            ['Application Details', ''],
            ['Boron Source:', f"{results['boron_source']} ({results['boron_percentage']:.1f}%)"],
            ['Elemental Boron/Acre:', f"{results['elemental_boron_needed_lbs']:.2f} lbs"],
            ['Elemental Boron for Bed:', f"{results['elemental_boron_for_bed']:.4f} lbs"],
            ['', ''],
            ['FINAL RESULT', ''],
            [f"{results['boron_source']} Needed:", f"{results['source_material_needed']:.2f} lbs"],
        ]
        
        if results['source_material_kg'] >= 1:
            data.append(['Metric:', f"{results['source_material_kg']:.2f} kg ({results['source_material_grams']:.0f} g)"])
        else:
            data.append(['Metric:', f"{results['source_material_grams']:.2f} grams"])
        
        table = Table(data, colWidths=[3*inch, 3.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C5F2D')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 5), (-1, 5), colors.HexColor('#2C5F2D')),
            ('TEXTCOLOR', (0, 5), (-1, 5), colors.whitesmoke),
            ('BACKGROUND', (0, 11), (-1, 11), colors.HexColor('#2C5F2D')),
            ('TEXTCOLOR', (0, 11), (-1, 11), colors.whitesmoke),
            ('BACKGROUND', (0, 15), (-1, 15), colors.HexColor('#2C5F2D')),
            ('TEXTCOLOR', (0, 15), (-1, 15), colors.whitesmoke),
            ('BACKGROUND', (0, 20), (-1, 20), colors.HexColor('#97BE11')),
            ('TEXTCOLOR', (0, 20), (-1, 20), colors.whitesmoke),
            ('FONTNAME', (0, 20), (-1, 20), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 20), (-1, 20), 14),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
        ]))
        
        story.append(table)
        doc.build(story)
        
        return response


class BoronSourceListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = BoronSource
    template_name = 'calculators/boron_source_list.html'
    context_object_name = 'boron_sources'
    
    def get_queryset(self):
        return BoronSource.objects.filter(group=self.get_group())


class BoronSourceCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = BoronSource
    form_class = BoronSourceForm
    template_name = 'calculators/boron_source_form.html'
    success_url = reverse_lazy('calculators:boron_source_list')
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Boron source created successfully.'))
        return super().form_valid(form)


class BoronSourceUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = BoronSource
    form_class = BoronSourceForm
    template_name = 'calculators/boron_source_form.html'
    success_url = reverse_lazy('calculators:boron_source_list')
    
    def get_queryset(self):
        return BoronSource.objects.filter(group=self.get_group())
    
    def form_valid(self, form):
        messages.success(self.request, _('Boron source updated successfully.'))
        return super().form_valid(form)


class BoronSourceDeleteView(LoginRequiredMixin, GroupRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        boron_source = get_object_or_404(BoronSource, pk=kwargs['pk'], group=self.get_group())
        boron_source.is_active = False
        boron_source.save()
        messages.success(request, _('Boron source deactivated successfully.'))
        return redirect('calculators:boron_source_list')


# Plant Family Views
class PlantFamilyListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = PlantFamily
    template_name = 'calculators/plantfamily_list.html'
    context_object_name = 'families'

    def get_queryset(self):
        show_inactive = self.request.GET.get('show_inactive', False) == 'true'
        queryset = PlantFamily.objects.filter(group=self.get_group())
        if not show_inactive:
            queryset = queryset.filter(is_active=True)
        return queryset.order_by('name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Plant Families'
        context['show_inactive'] = self.request.GET.get('show_inactive', False) == 'true'
        return context


class PlantFamilyCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = PlantFamily
    form_class = PlantFamilyForm
    template_name = 'calculators/plantfamily_form.html'
    success_url = reverse_lazy('calculators:plantfamily_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs

    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Plant family created successfully.'))
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Add Plant Family'
        context['submit_text'] = 'Create'
        return context


class PlantFamilyUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = PlantFamily
    form_class = PlantFamilyForm
    template_name = 'calculators/plantfamily_form.html'
    success_url = reverse_lazy('calculators:plantfamily_list')

    def get_queryset(self):
        return PlantFamily.objects.filter(group=self.get_group())

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, _('Plant family updated successfully.'))
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Edit Plant Family'
        context['submit_text'] = 'Save'
        return context


class PlantFamilyDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = PlantFamily
    template_name = 'calculators/plantfamily_confirm_delete.html'
    success_url = reverse_lazy('calculators:plantfamily_list')

    def get_queryset(self):
        return PlantFamily.objects.filter(group=self.get_group())

    def delete(self, request, *args, **kwargs):
        family = self.get_object()
        family.is_active = False
        family.save()
        messages.success(request, _('Plant family deactivated successfully.'))
        return redirect(self.success_url)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Deactivate Plant Family'
        return context


# Cover Crop Seed Views
class CoverCropSeedListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = CoverCropSeed
    template_name = 'calculators/covercrop_seed_list.html'
    context_object_name = 'seeds'

    def get_queryset(self):
        show_inactive = self.request.GET.get('show_inactive', False) == 'true'
        queryset = CoverCropSeed.objects.filter(group=self.get_group())
        if not show_inactive:
            queryset = queryset.filter(is_active=True)
        return queryset.order_by('name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Cover Crop Seeds'
        context['show_inactive'] = self.request.GET.get('show_inactive', False) == 'true'
        return context


class CoverCropSeedCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = CoverCropSeed
    form_class = CoverCropSeedForm
    template_name = 'calculators/covercrop_seed_form.html'
    success_url = reverse_lazy('calculators:covercrop_seed_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs

    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Cover crop seed created successfully.'))
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Add Cover Crop Seed'
        context['submit_text'] = 'Create'
        return context


class CoverCropSeedUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = CoverCropSeed
    form_class = CoverCropSeedForm
    template_name = 'calculators/covercrop_seed_form.html'
    success_url = reverse_lazy('calculators:covercrop_seed_list')

    def get_queryset(self):
        return CoverCropSeed.objects.filter(group=self.get_group())

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, _('Cover crop seed updated successfully.'))
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Edit Cover Crop Seed: {self.object.name}'
        context['submit_text'] = 'Update'
        return context


class CoverCropSeedDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = CoverCropSeed
    template_name = 'calculators/covercrop_seed_detail.html'
    context_object_name = 'seed'

    def get_queryset(self):
        return CoverCropSeed.objects.filter(group=self.get_group())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Cover Crop Seed: {self.object.name}'
        context['purchases'] = self.object.purchases.all().order_by('-purchase_date')
        return context


class CoverCropSeedDeleteView(LoginRequiredMixin, GroupRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        seed = get_object_or_404(CoverCropSeed, pk=kwargs['pk'], group=self.get_group())
        seed.is_active = False
        seed.save()
        messages.success(request, _('Cover crop seed deactivated successfully.'))
        return redirect('calculators:covercrop_seed_list')


# Cover Crop Seed Purchase Views
class CoverCropSeedPurchaseCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = CoverCropSeedPurchase
    form_class = CoverCropSeedPurchaseForm
    template_name = 'calculators/covercrop_seed_purchase_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.seed = get_object_or_404(CoverCropSeed, pk=self.kwargs['seed_id'], group=self.get_group())
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs

    def form_valid(self, form):
        form.instance.group = self.get_group()
        form.instance.seed = self.seed
        messages.success(self.request, _('Purchase record added successfully.'))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('calculators:covercrop_seed_detail', kwargs={'pk': self.seed.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Add Purchase for: {self.seed.name}'
        context['seed'] = self.seed
        context['submit_text'] = 'Add Purchase'
        return context


class CoverCropSeedPurchaseUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = CoverCropSeedPurchase
    form_class = CoverCropSeedPurchaseForm
    template_name = 'calculators/covercrop_seed_purchase_form.html'

    def get_queryset(self):
        return CoverCropSeedPurchase.objects.filter(group=self.get_group())

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, _('Purchase record updated successfully.'))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('calculators:covercrop_seed_detail', kwargs={'pk': self.object.seed.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Edit Purchase for: {self.object.seed.name}'
        context['seed'] = self.object.seed
        context['submit_text'] = 'Update'
        return context


class CoverCropSeedPurchaseDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = CoverCropSeedPurchase
    template_name = 'calculators/covercrop_seed_purchase_confirm_delete.html'

    def get_queryset(self):
        return CoverCropSeedPurchase.objects.filter(group=self.get_group())

    def get_success_url(self):
        return reverse_lazy('calculators:covercrop_seed_detail', kwargs={'pk': self.object.seed.pk})

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        messages.success(request, _('Purchase record deleted successfully.'))
        return super().delete(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Delete Purchase Record'
        context['seed'] = self.object.seed
        return context


# Cover Crop Recipe Views
class CoverCropRecipeListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = CoverCropRecipe
    template_name = 'calculators/covercrop_recipe_list.html'
    context_object_name = 'recipes'

    def get_queryset(self):
        return CoverCropRecipe.objects.filter(group=self.get_group()).prefetch_related('items__seed').order_by('name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Cover Crop Recipes'
        return context


class CoverCropRecipeCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = CoverCropRecipe
    form_class = CoverCropRecipeForm
    template_name = 'calculators/covercrop_recipe_form.html'

    def form_valid(self, form):
        form.instance.group = self.get_group()
        form.instance.user = self.request.user
        messages.success(self.request, _('Cover crop recipe created successfully.'))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('calculators:covercrop_recipe_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Create Cover Crop Recipe'
        context['submit_text'] = 'Create'
        return context


class CoverCropRecipeUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = CoverCropRecipe
    form_class = CoverCropRecipeForm
    template_name = 'calculators/covercrop_recipe_form.html'

    def get_queryset(self):
        return CoverCropRecipe.objects.filter(group=self.get_group())

    def form_valid(self, form):
        messages.success(self.request, _('Cover crop recipe updated successfully.'))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('calculators:covercrop_recipe_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Edit Recipe: {self.object.name}'
        context['submit_text'] = 'Update'
        return context


class CoverCropRecipeDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = CoverCropRecipe
    template_name = 'calculators/covercrop_recipe_detail.html'
    context_object_name = 'recipe'

    def get_queryset(self):
        return CoverCropRecipe.objects.filter(group=self.get_group())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Recipe: {self.object.name}'
        context['recipe_items'] = self.object.items.all().select_related('seed')
        return context


class CoverCropRecipeDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = CoverCropRecipe
    template_name = 'calculators/covercrop_recipe_confirm_delete.html'
    success_url = reverse_lazy('calculators:covercrop_recipe_list')

    def get_queryset(self):
        return CoverCropRecipe.objects.filter(group=self.get_group())

    def delete(self, request, *args, **kwargs):
        messages.success(request, _('Cover crop recipe deleted successfully.'))
        return super().delete(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Delete Recipe: {self.object.name}'
        return context


class CoverCropRecipeDuplicateView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = CoverCropRecipe

    def get_queryset(self):
        return CoverCropRecipe.objects.filter(group=self.get_group())

    def get(self, request, *args, **kwargs):
        original_recipe = self.get_object()

        new_recipe = CoverCropRecipe(
            group=self.get_group(),
            user=request.user,
            name=f"Copy of {original_recipe.name}",
            description=original_recipe.description
        )
        new_recipe.save()

        for item in original_recipe.items.all():
            CoverCropRecipeItem.objects.create(
                recipe=new_recipe,
                seed=item.seed,
                rate_oz_per_acre=item.rate_oz_per_acre
            )

        messages.success(request, _('Recipe duplicated successfully. You can now edit the copy.'))
        return redirect('calculators:covercrop_recipe_update', pk=new_recipe.pk)


# Cover Crop Recipe Item Views
class CoverCropRecipeItemCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = CoverCropRecipeItem
    form_class = CoverCropRecipeItemForm
    template_name = 'calculators/covercrop_recipe_item_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.recipe = get_object_or_404(CoverCropRecipe, pk=self.kwargs['recipe_id'], group=self.get_group())
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        kwargs['recipe'] = self.recipe
        return kwargs

    def form_valid(self, form):
        form.instance.recipe = self.recipe
        messages.success(self.request, _('Seed added to recipe successfully.'))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('calculators:covercrop_recipe_detail', kwargs={'pk': self.recipe.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Add Seed to: {self.recipe.name}'
        context['recipe'] = self.recipe
        context['submit_text'] = 'Add Seed'
        return context


class CoverCropRecipeItemUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = CoverCropRecipeItem
    form_class = CoverCropRecipeItemForm
    template_name = 'calculators/covercrop_recipe_item_form.html'

    def get_queryset(self):
        return CoverCropRecipeItem.objects.filter(recipe__group=self.get_group())

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        kwargs['recipe'] = self.object.recipe
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, _('Recipe item updated successfully.'))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('calculators:covercrop_recipe_detail', kwargs={'pk': self.object.recipe.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Edit: {self.object.seed.name}'
        context['recipe'] = self.object.recipe
        context['submit_text'] = 'Update'
        return context


class CoverCropRecipeItemDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = CoverCropRecipeItem
    template_name = 'calculators/covercrop_recipe_item_confirm_delete.html'

    def get_queryset(self):
        return CoverCropRecipeItem.objects.filter(recipe__group=self.get_group())

    def get_success_url(self):
        return reverse_lazy('calculators:covercrop_recipe_detail', kwargs={'pk': self.object.recipe.pk})

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        messages.success(request, _('Seed removed from recipe successfully.'))
        return super().delete(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Remove {self.object.seed.name} from Recipe'
        context['recipe'] = self.object.recipe
        return context


# Cover Crop Calculator View
class CoverCropCalculatorView(LoginRequiredMixin, GroupRequiredMixin, FormView):
    template_name = 'calculators/covercrop_calculator.html'
    form_class = CoverCropCalculatorForm
    success_url = reverse_lazy('calculators:covercrop_calculator')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Cover Crop Calculator'
        context['saved_recipes'] = CoverCropRecipe.objects.filter(group=self.get_group())[:10]

        if 'show_results' in self.request.session and self.request.session.pop('show_results'):
            if 'covercrop_results' in self.request.session:
                context['results'] = self.request.session['covercrop_results']

        return context

    def form_valid(self, form):
        recipe = form.cleaned_data['recipe']
        bed_width_inches = form.cleaned_data['bed_width']
        bed_length_feet = form.cleaned_data['bed_length']
        number_of_beds = form.cleaned_data['number_of_beds']

        bed_width_feet = bed_width_inches / Decimal('12')
        bed_area_sq_ft = bed_width_feet * bed_length_feet
        total_area_sq_ft = bed_area_sq_ft * number_of_beds
        total_area_acres = total_area_sq_ft / Decimal('43560')

        seed_details = []
        total_cost = Decimal('0')

        for item in recipe.items.all().select_related('seed'):
            seed = item.seed
            seed_oz_needed = item.rate_oz_per_acre * total_area_acres
            seed_lbs_needed = seed_oz_needed / Decimal('16')

            price_per_oz = seed.price_per_oz()
            seed_cost = Decimal('0')
            if price_per_oz:
                seed_cost = seed_oz_needed * price_per_oz
                total_cost += seed_cost

            latest_purchase = seed.latest_purchase()

            seed_details.append({
                'name': seed.name,
                'plant_family': seed.plant_family.name if seed.plant_family else None,
                'rate_oz_per_acre': float(item.rate_oz_per_acre),
                'oz_needed': float(seed_oz_needed),
                'lbs_needed': float(seed_lbs_needed),
                'price_per_oz': float(price_per_oz) if price_per_oz else None,
                'cost': float(seed_cost),
                'has_purchase': latest_purchase is not None,
            })

        results = {
            'recipe_name': recipe.name,
            'recipe_id': recipe.id,
            'bed_width_inches': float(bed_width_inches),
            'bed_length_feet': float(bed_length_feet),
            'number_of_beds': number_of_beds,
            'bed_area_sq_ft': float(bed_area_sq_ft),
            'total_area_sq_ft': float(total_area_sq_ft),
            'total_area_acres': float(total_area_acres),
            'seed_details': seed_details,
            'total_cost': float(total_cost),
        }

        self.request.session['covercrop_results'] = results
        self.request.session['show_results'] = True

        return super().form_valid(form)


class CoverCropCalculationPDFView(LoginRequiredMixin, GroupRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        if 'covercrop_results' not in request.session:
            messages.error(request, _('No calculation results to export.'))
            return redirect('calculators:covercrop_calculator')

        results = request.session['covercrop_results']

        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="covercrop_{results["recipe_name"]}.pdf"'

        doc = SimpleDocTemplate(response, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2C5F2D'),
            spaceAfter=30,
            alignment=TA_CENTER
        )

        story.append(Paragraph(f"Cover Crop Mix: {results['recipe_name']}", title_style))
        story.append(Spacer(1, 0.3*inch))

        bed_data = [
            ['Bed Information', ''],
            ['Bed Width:', f"{results['bed_width_inches']:.2f} inches"],
            ['Bed Length:', f"{results['bed_length_feet']:.2f} feet"],
            ['Number of Beds:', f"{results['number_of_beds']}"],
            ['Area per Bed:', f"{results['bed_area_sq_ft']:.2f} sq ft"],
            ['Total Area:', f"{results['total_area_sq_ft']:.2f} sq ft ({results['total_area_acres']:.4f} acres)"],
        ]

        bed_table = Table(bed_data, colWidths=[2.5*inch, 4*inch])
        bed_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C5F2D')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
        ]))
        story.append(bed_table)
        story.append(Spacer(1, 0.3*inch))

        seed_data = [['Seed', 'Family', 'Rate (oz/ac)', 'Amount (oz)', 'Amount (lbs)', 'Cost']]
        for seed in results['seed_details']:
            cost_str = f"${seed['cost']:.2f}" if seed['has_purchase'] else "N/A"
            seed_data.append([
                seed['name'],
                seed['plant_family'],
                f"{seed['rate_oz_per_acre']:.2f}",
                f"{seed['oz_needed']:.2f}",
                f"{seed['lbs_needed']:.3f}",
                cost_str
            ])

        seed_data.append(['', '', '', '', 'TOTAL:', f"${results['total_cost']:.2f}"])

        seed_table = Table(seed_data, colWidths=[1.5*inch, 1.2*inch, 0.9*inch, 0.9*inch, 0.9*inch, 0.8*inch])
        seed_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C5F2D')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#97BE11')),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ]))
        story.append(seed_table)

        doc.build(story)
        return response
