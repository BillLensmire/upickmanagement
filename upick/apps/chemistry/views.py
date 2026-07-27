from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, FormView, View, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.db import transaction
from decimal import Decimal
import json
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER

from .models import Material, ChelationRatio, ChelationCalculation, ChelationCalculationLigand, FoliarRecommendation, CalculationInstruction, MaterialPurchase
from .forms import MaterialForm, ChelationRatioForm, ChelationCalculatorForm, LigandForm, FoliarRecommendationForm, CalculationInstructionForm, MaterialPurchaseForm


class GroupRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('authentication:login')
        
        if not request.user.groups.exists():
            messages.error(request, _('You must be assigned to a group to access this page.'))
            return redirect('home')
        
        return super().dispatch(request, *args, **kwargs)
    
    def get_group(self):
        return self.request.user.groups.first()


class ChemistryHomeView(LoginRequiredMixin, GroupRequiredMixin, TemplateView):
    template_name = 'chemistry/home.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        group = self.get_group()
        
        context['total_minerals'] = Material.objects.filter(group=group, material_type='mineral', is_active=True).count()
        context['total_chelators'] = Material.objects.filter(group=group, material_type='chelator', is_active=True).count()
        context['total_ratios'] = ChelationRatio.objects.filter(group=group).count()
        context['total_calculations'] = ChelationCalculation.objects.filter(group=group).count()
        context['total_foliar_recommendations'] = FoliarRecommendation.objects.filter(group=group, is_active=True).count()
        context['total_instructions'] = CalculationInstruction.objects.filter(group=group, is_active=True).count()
        context['recent_calculations'] = ChelationCalculation.objects.filter(group=group)[:5]
        
        return context


class MaterialListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = Material
    template_name = 'chemistry/material_list.html'
    context_object_name = 'materials'
    
    def get_queryset(self):
        return Material.objects.filter(group=self.get_group(), is_active=True)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        group = self.get_group()
        context['minerals'] = Material.objects.filter(group=group, material_type='mineral', is_active=True)
        context['chelators'] = Material.objects.filter(group=group, material_type='chelator', is_active=True)
        return context


class MaterialCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = Material
    form_class = MaterialForm
    template_name = 'chemistry/material_form.html'
    success_url = reverse_lazy('chemistry:material_list')
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Material created successfully.'))
        return super().form_valid(form)


class MaterialUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = Material
    form_class = MaterialForm
    template_name = 'chemistry/material_form.html'
    success_url = reverse_lazy('chemistry:material_list')
    
    def get_queryset(self):
        return Material.objects.filter(group=self.get_group())
    
    def form_valid(self, form):
        messages.success(self.request, _('Material updated successfully.'))
        return super().form_valid(form)


class MaterialDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = Material
    success_url = reverse_lazy('chemistry:material_list')
    
    def get_queryset(self):
        return Material.objects.filter(group=self.get_group())
    
    def post(self, request, *args, **kwargs):
        material = self.get_object()
        material.is_active = False
        material.save()
        messages.success(request, _('Material deactivated successfully.'))
        return redirect(self.success_url)


class ChelationRatioListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = ChelationRatio
    template_name = 'chemistry/ratio_list.html'
    context_object_name = 'ratios'
    
    def get_queryset(self):
        return ChelationRatio.objects.filter(group=self.get_group())


class ChelationRatioCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = ChelationRatio
    form_class = ChelationRatioForm
    template_name = 'chemistry/ratio_form.html'
    success_url = reverse_lazy('chemistry:ratio_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Chelation ratio created successfully.'))
        return super().form_valid(form)


class ChelationRatioUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = ChelationRatio
    form_class = ChelationRatioForm
    template_name = 'chemistry/ratio_form.html'
    success_url = reverse_lazy('chemistry:ratio_list')
    
    def get_queryset(self):
        return ChelationRatio.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Chelation ratio updated successfully.'))
        return super().form_valid(form)


class ChelationRatioDeleteView(LoginRequiredMixin, GroupRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        ratio = get_object_or_404(ChelationRatio, pk=kwargs['pk'], group=self.get_group())
        ratio.delete()
        messages.success(request, _('Chelation ratio deleted successfully.'))
        return redirect('chemistry:ratio_list')


class ChelationCalculatorView(LoginRequiredMixin, GroupRequiredMixin, FormView):
    template_name = 'chemistry/calculator.html'
    form_class = ChelationCalculatorForm
    success_url = reverse_lazy('chemistry:calculator')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def get_initial(self):
        initial = super().get_initial()
        load_id = self.request.GET.get('load')
        newcalc = self.request.GET.get('newcalc')
        if load_id:
            try:
                calc = ChelationCalculation.objects.get(id=load_id, group=self.get_group())
                initial['batch_size_gallons'] = calc.batch_size_gallons
                initial['mineral'] = calc.mineral.id
                initial['mineral_amount_grams'] = calc.mineral_amount_grams
                initial['mineral_is_salt'] = calc.mineral_is_salt
                initial['calculation_name'] = calc.name
            except ChelationCalculation.DoesNotExist:
                pass
        return initial
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Chelation Calculator'
        context['saved_calculations'] = ChelationCalculation.objects.filter(group=self.get_group())[:10]
        context['chelators'] = Material.objects.filter(group=self.get_group(), material_type='chelator', is_active=True)
        
        load_id = self.request.GET.get('load')
        newcalc = self.request.GET.get('newcalc')
        if load_id:
            try:
                calc = ChelationCalculation.objects.get(id=load_id, group=self.get_group())
                context['loaded_ligands'] = calc.ligands.all()
            except ChelationCalculation.DoesNotExist:
                pass
        elif newcalc:
            # Clear saved inputs when accessing calculator without loading a saved calculation
            if self.request.method == 'GET':
                self.request.session.pop('calculator_inputs', None)
        
        # Restore calculator inputs from session if available (only after POST)
        if 'calculator_inputs' in self.request.session and not load_id:
            saved_inputs = self.request.session['calculator_inputs']
            context['saved_inputs_json'] = json.dumps(saved_inputs)
        
        if 'show_results' in self.request.session and self.request.session.pop('show_results'):
            if 'results' in self.request.session:
                context['results'] = self.request.session['results']
        
        return context
    
    def post(self, request, *args, **kwargs):
        form = self.get_form()
        
        ligands_data = []
        ligand_index = 0
        
        while f'ligand-{ligand_index}-chelator' in request.POST:
            chelator_id = request.POST.get(f'ligand-{ligand_index}-chelator')
            molar_ratio = request.POST.get(f'ligand-{ligand_index}-molar_ratio')
            percentage = request.POST.get(f'ligand-{ligand_index}-percentage')
            
            if chelator_id and percentage:
                ligands_data.append({
                    'chelator_id': chelator_id,
                    'molar_ratio': molar_ratio,
                    'percentage': percentage,
                })
            ligand_index += 1
        
        if not ligands_data:
            messages.error(request, _('Please add at least one chelator.'))
            return self.form_invalid(form)
        
        total_percentage = sum(Decimal(lig['percentage']) for lig in ligands_data)
        if total_percentage != Decimal('100.00'):
            messages.error(request, _('Total percentage must equal 100%. Current total: {total}%').format(total=total_percentage))
            return self.form_invalid(form)
        
        if form.is_valid():
            # Check for missing chelation ratios and warn user
            mineral_id = form.cleaned_data['mineral'].id
            missing_ratios = []
            
            for ligand_data in ligands_data:
                chelator_id = ligand_data['chelator_id']
                try:
                    ChelationRatio.objects.get(
                        group=self.get_group(),
                        mineral_id=mineral_id,
                        chelator_id=chelator_id
                    )
                except ChelationRatio.DoesNotExist:
                    chelator = Material.objects.get(pk=chelator_id)
                    missing_ratios.append(chelator.name)
            
            if missing_ratios:
                messages.warning(
                    request,
                    _('Warning: No chelation ratios found for {chelators}. Using default 1:1 ratio. Consider adding proper ratios in the Chelation Ratios section.').format(
                        chelators=', '.join(missing_ratios)
                    )
                )
            
            return self.form_valid(form, ligands_data)
        else:
            return self.form_invalid(form)
    
    def form_valid(self, form, ligands_data):
        batch_size_gallons = form.cleaned_data['batch_size_gallons']
        mineral = form.cleaned_data['mineral']
        mineral_amount_grams = form.cleaned_data['mineral_amount_grams']
        mineral_is_salt = form.cleaned_data['mineral_is_salt']
        calculation_name = form.cleaned_data.get('calculation_name', '')
        
        batch_size_liters = batch_size_gallons * Decimal('3.78541')
        
        if mineral_is_salt and mineral.element_percentage:
            elemental_mineral_grams = mineral_amount_grams * (mineral.element_percentage / Decimal('100'))
        else:
            elemental_mineral_grams = mineral_amount_grams
        
        atomic_weight = mineral.elemental_atomic_weight or mineral.molecular_weight
        mineral_moles = elemental_mineral_grams / atomic_weight
        
        ligand_results = []
        total_chelator_grams = Decimal('0')
        total_chelator_moles = Decimal('0')
        
        for ligand_data in ligands_data:
            chelator = Material.objects.get(pk=ligand_data['chelator_id'])
            molar_ratio = Decimal(ligand_data['molar_ratio'])
            percentage = Decimal(ligand_data['percentage'])
            
            total_moles_for_ratio = mineral_moles * molar_ratio
            
            ligand_moles = total_moles_for_ratio * (percentage / Decimal('100'))
            
            ligand_grams = ligand_moles * chelator.molecular_weight
            
            # Calculate actual molar ratio for this specific ligand
            ligand_actual_ratio = ligand_moles / mineral_moles if mineral_moles > 0 else Decimal('0')
            
            total_chelator_grams += ligand_grams
            total_chelator_moles += ligand_moles
            
            ligand_results.append({
                'chelator_name': chelator.name,
                'chelator_id': chelator.id,
                'molar_ratio': float(molar_ratio),
                'percentage': float(percentage),
                'moles': float(ligand_moles),
                'grams': float(ligand_grams),
                'actual_molar_ratio': float(ligand_actual_ratio),
            })
        
        # Calculate actual molar ratio of total chelator to metal
        actual_molar_ratio = total_chelator_moles / mineral_moles if mineral_moles > 0 else Decimal('0')
        
        # Calculate actual elemental mass from moles for accurate PPM
        # This ensures correct calculation: moles × atomic weight = elemental mass
        elemental_mass_for_ppm = mineral_moles * (mineral.elemental_atomic_weight or mineral.molecular_weight)
        concentration_ppm = (elemental_mass_for_ppm / batch_size_liters) * Decimal('1000')
        concentration_mg_per_ml = elemental_mass_for_ppm / batch_size_liters
        
        # Look up foliar recommendation for this mineral
        foliar_recommendation = None
        application_guidance = None
        dilution_low = None
        dilution_mid = None
        dilution_high = None
        
        try:
            foliar_recommendation = FoliarRecommendation.objects.get(
                group=self.get_group(),
                mineral=mineral,
                is_active=True
            )
            
            if concentration_ppm > 0:
                ml_per_gallon = Decimal('3785.41')
                threshold_ml = Decimal('50')
                
                # Calculate dilution for LOW end of range
                target_ppm_low = foliar_recommendation.min_ppm
                dilution_ml_low = (target_ppm_low / concentration_ppm) * ml_per_gallon
                
                if dilution_ml_low < threshold_ml:
                    base_water_low = ml_per_gallon
                    dilution_low = {
                        'target_ppm': float(target_ppm_low),
                        'stock_ml': float(dilution_ml_low),
                        'base_water_gallons': 1.0,
                        'base_water_ml': float(base_water_low),
                        'instruction': f"Add {dilution_ml_low:.1f} mL of stock solution to 1 gallon ({ml_per_gallon:.1f} mL) of water to achieve ~{target_ppm_low:.0f} ppm."
                    }
                else:
                    base_water_ml_low = ml_per_gallon - dilution_ml_low
                    base_water_gallons_low = base_water_ml_low / ml_per_gallon
                    dilution_low = {
                        'target_ppm': float(target_ppm_low),
                        'stock_ml': float(dilution_ml_low),
                        'base_water_gallons': float(base_water_gallons_low),
                        'base_water_ml': float(base_water_ml_low),
                        'instruction': f"Mix {dilution_ml_low:.1f} mL of stock solution with {base_water_gallons_low:.2f} gallons ({base_water_ml_low:.1f} mL) of water (total = 1 gallon) to achieve ~{target_ppm_low:.0f} ppm."
                    }
                
                # Calculate dilution for MID range (average)
                target_ppm_mid = (foliar_recommendation.min_ppm + foliar_recommendation.max_ppm) / Decimal('2')
                dilution_ml_mid = (target_ppm_mid / concentration_ppm) * ml_per_gallon
                
                if dilution_ml_mid < threshold_ml:
                    base_water_mid = ml_per_gallon
                    dilution_mid = {
                        'target_ppm': float(target_ppm_mid),
                        'stock_ml': float(dilution_ml_mid),
                        'base_water_gallons': 1.0,
                        'base_water_ml': float(base_water_mid),
                        'instruction': f"Add {dilution_ml_mid:.1f} mL of stock solution to 1 gallon ({ml_per_gallon:.1f} mL) of water to achieve ~{target_ppm_mid:.0f} ppm."
                    }
                else:
                    base_water_ml_mid = ml_per_gallon - dilution_ml_mid
                    base_water_gallons_mid = base_water_ml_mid / ml_per_gallon
                    dilution_mid = {
                        'target_ppm': float(target_ppm_mid),
                        'stock_ml': float(dilution_ml_mid),
                        'base_water_gallons': float(base_water_gallons_mid),
                        'base_water_ml': float(base_water_ml_mid),
                        'instruction': f"Mix {dilution_ml_mid:.1f} mL of stock solution with {base_water_gallons_mid:.2f} gallons ({base_water_ml_mid:.1f} mL) of water (total = 1 gallon) to achieve ~{target_ppm_mid:.0f} ppm."
                    }
                
                # Calculate dilution for HIGH end of range
                target_ppm_high = foliar_recommendation.max_ppm
                dilution_ml_high = (target_ppm_high / concentration_ppm) * ml_per_gallon
                
                if dilution_ml_high < threshold_ml:
                    base_water_high = ml_per_gallon
                    dilution_high = {
                        'target_ppm': float(target_ppm_high),
                        'stock_ml': float(dilution_ml_high),
                        'base_water_gallons': 1.0,
                        'base_water_ml': float(base_water_high),
                        'instruction': f"Add {dilution_ml_high:.1f} mL of stock solution to 1 gallon ({ml_per_gallon:.1f} mL) of water to achieve ~{target_ppm_high:.0f} ppm."
                    }
                else:
                    base_water_ml_high = ml_per_gallon - dilution_ml_high
                    base_water_gallons_high = base_water_ml_high / ml_per_gallon
                    dilution_high = {
                        'target_ppm': float(target_ppm_high),
                        'stock_ml': float(dilution_ml_high),
                        'base_water_gallons': float(base_water_gallons_high),
                        'base_water_ml': float(base_water_ml_high),
                        'instruction': f"Mix {dilution_ml_high:.1f} mL of stock solution with {base_water_gallons_high:.2f} gallons ({base_water_ml_high:.1f} mL) of water (total = 1 gallon) to achieve ~{target_ppm_high:.0f} ppm."
                    }
                
                # Generate general guidance text
                if concentration_ppm < foliar_recommendation.min_ppm:
                    application_guidance = f"Stock concentration ({concentration_ppm:.1f} ppm) is below recommended range. Consider making a more concentrated batch."
                elif concentration_ppm > foliar_recommendation.max_ppm:
                    application_guidance = f"Stock concentration is above recommended range. Use dilution instructions below."
                else:
                    application_guidance = f"Stock concentration is within recommended range. Can be used directly or diluted as needed."
        except FoliarRecommendation.DoesNotExist:
            pass
        
        # Fetch applicable instructions
        instructions = []
        
        # Global instructions
        global_instructions = CalculationInstruction.objects.filter(
            group=self.get_group(),
            instruction_type='global',
            is_active=True
        ).order_by('order', 'title')
        
        for inst in global_instructions:
            instructions.append({
                'type': 'global',
                'title': inst.title,
                'content': inst.content,
                'order': inst.order,
            })
        
        # Mineral-specific instructions
        mineral_instructions = CalculationInstruction.objects.filter(
            group=self.get_group(),
            instruction_type='mineral',
            material=mineral,
            is_active=True
        ).order_by('order', 'title')
        
        for inst in mineral_instructions:
            instructions.append({
                'type': 'mineral',
                'material_name': mineral.name,
                'title': inst.title,
                'content': inst.content,
                'order': inst.order,
            })
        
        # Chelator-specific instructions
        chelator_ids = [lig['chelator_id'] for lig in ligand_results]
        chelator_instructions = CalculationInstruction.objects.filter(
            group=self.get_group(),
            instruction_type='chelator',
            material_id__in=chelator_ids,
            is_active=True
        ).order_by('order', 'title')
        
        for inst in chelator_instructions:
            instructions.append({
                'type': 'chelator',
                'material_name': inst.material.name,
                'title': inst.title,
                'content': inst.content,
                'order': inst.order,
            })
        
        # Calculate costs for display
        mineral_cost_per_gram = mineral.current_cost_per_gram
        total_mineral_cost = None
        total_chelator_cost = Decimal('0')
        has_chelator_costs = False
        
        if mineral_cost_per_gram:
            total_mineral_cost = mineral_amount_grams * mineral_cost_per_gram
        
        for ligand in ligand_results:
            chelator = Material.objects.get(pk=ligand['chelator_id'])
            if chelator.current_cost_per_gram:
                ligand_cost = Decimal(str(ligand['grams'])) * chelator.current_cost_per_gram
                total_chelator_cost += ligand_cost
                has_chelator_costs = True
        
        total_batch_cost = None
        cost_per_gallon = None
        applications_per_gallon = None
        cost_per_application = None
        
        if total_mineral_cost and has_chelator_costs:
            total_batch_cost = total_mineral_cost + total_chelator_cost
            cost_per_gallon = total_batch_cost / batch_size_gallons
        elif total_mineral_cost:
            total_batch_cost = total_mineral_cost
            cost_per_gallon = total_mineral_cost / batch_size_gallons
        
        # Calculate applications per gallon for each dilution level
        if dilution_low:
            ml_per_gallon = Decimal('3785.41')
            dilution_low['applications_per_gallon'] = float(ml_per_gallon / Decimal(str(dilution_low['stock_ml'])))
            if cost_per_gallon:
                dilution_low['cost_per_application'] = float(cost_per_gallon / Decimal(str(dilution_low['applications_per_gallon'])))
        
        if dilution_mid:
            ml_per_gallon = Decimal('3785.41')
            dilution_mid['applications_per_gallon'] = float(ml_per_gallon / Decimal(str(dilution_mid['stock_ml'])))
            if cost_per_gallon:
                dilution_mid['cost_per_application'] = float(cost_per_gallon / Decimal(str(dilution_mid['applications_per_gallon'])))
        
        if dilution_high:
            ml_per_gallon = Decimal('3785.41')
            dilution_high['applications_per_gallon'] = float(ml_per_gallon / Decimal(str(dilution_high['stock_ml'])))
            if cost_per_gallon:
                dilution_high['cost_per_application'] = float(cost_per_gallon / Decimal(str(dilution_high['applications_per_gallon'])))
        
        results = {
            'batch_size_gallons': float(batch_size_gallons),
            'batch_size_liters': float(batch_size_liters),
            'mineral_name': mineral.name,
            'mineral_id': mineral.id,
            'mineral_amount_grams': float(mineral_amount_grams),
            'mineral_is_salt': mineral_is_salt,
            'elemental_mineral_grams': float(elemental_mineral_grams),
            'mineral_moles': float(mineral_moles),
            'ligands': ligand_results,
            'total_chelator_grams': float(total_chelator_grams),
            'total_chelator_moles': float(total_chelator_moles),
            'actual_molar_ratio': float(actual_molar_ratio),
            'concentration_ppm': float(concentration_ppm),
            'concentration_mg_per_ml': float(concentration_mg_per_ml),
            'foliar_recommendation': {
                'element_symbol': foliar_recommendation.element_symbol,
                'min_ppm': float(foliar_recommendation.min_ppm),
                'max_ppm': float(foliar_recommendation.max_ppm),
                'notes': foliar_recommendation.notes,
            } if foliar_recommendation else None,
            'application_guidance': application_guidance,
            'dilution_low': dilution_low,
            'dilution_mid': dilution_mid,
            'dilution_high': dilution_high,
            'instructions': instructions,
            'mineral_cost_per_gram': float(mineral_cost_per_gram) if mineral_cost_per_gram else None,
            'total_mineral_cost': float(total_mineral_cost) if total_mineral_cost else None,
            'total_chelator_cost': float(total_chelator_cost) if has_chelator_costs else None,
            'total_batch_cost': float(total_batch_cost) if total_batch_cost else None,
            'cost_per_gallon': float(cost_per_gallon) if cost_per_gallon else None,
            'cost_per_application': float(cost_per_application) if cost_per_application else None,
        }
        
        # Save form inputs to session to preserve them after calculation
        self.request.session['calculator_inputs'] = {
            'batch_size_gallons': float(batch_size_gallons),
            'mineral': mineral.id,
            'mineral_amount_grams': float(mineral_amount_grams),
            'mineral_is_salt': mineral_is_salt,
            'calculation_name': calculation_name,
            'ligands': ligands_data,
        }
        
        self.request.session['results'] = results
        self.request.session['show_results'] = True
        
        if 'save_calculation' in self.request.POST:
            with transaction.atomic():
                # Calculate costs
                mineral_cost_per_gram = mineral.current_cost_per_gram
                total_mineral_cost = None
                total_chelator_cost = Decimal('0')
                
                if mineral_cost_per_gram:
                    total_mineral_cost = mineral_amount_grams * mineral_cost_per_gram
                
                calculation = ChelationCalculation.objects.create(
                    group=self.get_group(),
                    user=self.request.user,
                    name=calculation_name,
                    batch_size_gallons=batch_size_gallons,
                    batch_size_liters=batch_size_liters,
                    mineral=mineral,
                    mineral_amount_grams=mineral_amount_grams,
                    mineral_is_salt=mineral_is_salt,
                    elemental_mineral_grams=elemental_mineral_grams,
                    mineral_moles=mineral_moles,
                    total_chelator_moles_needed=sum(Decimal(str(lig['moles'])) for lig in ligand_results),
                    concentration_ppm=concentration_ppm,
                    concentration_mg_per_ml=concentration_mg_per_ml,
                    mineral_cost_per_gram=mineral_cost_per_gram
                )
                
                for index, ligand_result in enumerate(ligand_results):
                    chelator = Material.objects.get(pk=ligand_result['chelator_id'])
                    chelator_cost_per_gram = chelator.current_cost_per_gram
                    ligand_cost = None
                    
                    if chelator_cost_per_gram:
                        ligand_cost = Decimal(str(ligand_result['grams'])) * chelator_cost_per_gram
                        total_chelator_cost += ligand_cost
                    
                    ChelationCalculationLigand.objects.create(
                        calculation=calculation,
                        chelator_id=ligand_result['chelator_id'],
                        molar_ratio=Decimal(str(ligand_result['molar_ratio'])),
                        percentage=Decimal(str(ligand_result['percentage'])),
                        chelator_moles=Decimal(str(ligand_result['moles'])),
                        chelator_grams=Decimal(str(ligand_result['grams'])),
                        chelator_cost_per_gram=chelator_cost_per_gram,
                        ligand_cost=ligand_cost,
                        order=index
                    )
                
                # Update calculation with total costs
                calculation.total_mineral_cost = total_mineral_cost
                calculation.total_chelator_cost = total_chelator_cost if total_chelator_cost > 0 else None
                
                if total_mineral_cost and total_chelator_cost:
                    calculation.total_batch_cost = total_mineral_cost + total_chelator_cost
                    calculation.cost_per_gallon = calculation.total_batch_cost / batch_size_gallons
                elif total_mineral_cost:
                    calculation.total_batch_cost = total_mineral_cost
                    calculation.cost_per_gallon = total_mineral_cost / batch_size_gallons
                
                calculation.save()
            
            messages.success(self.request, _('Calculation saved successfully.'))
        
        return super().form_valid(form)


class ChelationCalculationListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = ChelationCalculation
    template_name = 'chemistry/calculation_list.html'
    context_object_name = 'calculations'
    paginate_by = 20
    
    def get_queryset(self):
        return ChelationCalculation.objects.filter(group=self.get_group()).prefetch_related('ligands')


class ChelationCalculationDeleteView(LoginRequiredMixin, GroupRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        calculation = get_object_or_404(ChelationCalculation, pk=kwargs['pk'], group=self.get_group())
        calculation.delete()
        messages.success(request, _('Calculation deleted successfully.'))
        return redirect('chemistry:calculation_list')


class ChelationCalculationPDFView(LoginRequiredMixin, GroupRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        if 'results' not in request.session:
            messages.error(request, _('No calculation results to export.'))
            return redirect('chemistry:calculator')
        
        results = request.session['results']
        
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="chelation_calculation.pdf"'
        
        doc = SimpleDocTemplate(
            response, 
            pagesize=letter,
            topMargin=0.5*inch,
            bottomMargin=0.5*inch,
            leftMargin=0.75*inch,
            rightMargin=0.75*inch
        )
        story = []
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2C5F2D'),
            spaceAfter=12,
            alignment=TA_CENTER
        )
        
        story.append(Paragraph("Chelation Calculation Report", title_style))
        
        # Create styles for table cells
        normal_style = styles['Normal']
        bold_style = ParagraphStyle('Bold', parent=normal_style, fontName='Helvetica-Bold')
        
        # Helper function to wrap text in Paragraph
        def p(text, style=normal_style):
            # Replace newlines with HTML br tags to preserve line breaks
            text_with_breaks = str(text).replace('\n', '<br/>')
            return Paragraph(text_with_breaks, style)
        
        data = [
            [p('Batch Information', bold_style), p('')],
            [p('Batch Size:'), p(f"{results['batch_size_gallons']:.2f} gallons ({results['batch_size_liters']:.2f} liters)")],
            [p(''), p('')],
            [p('Mineral Details', bold_style), p('')],
            [p('Mineral:'), p(results['mineral_name'])],
            [p('Grams of Mineral Needed To Mix'), p(f"{results['mineral_amount_grams']:.4f} grams")],
        ]
        
        if results['mineral_is_salt']:
            data.append([p('Elemental Metal:'), p(f"{results['elemental_mineral_grams']:.4f} grams")])
        
        data.extend([
            [p('Mineral Moles:'), p(f"{results['mineral_moles']:.6f} mol")],
            [p(''), p('')],
            [p('Chelator Requirements', bold_style), p('')],
        ])
        
        for ligand in results['ligands']:
            data.extend([
                [p(f"{ligand['chelator_name']}:", bold_style), p('')],
                [p('    Grams of Ligand Needed To Mix:'), p(f"{ligand['grams']:.4f} g")],
                [p('    Percentage:'), p(f"{ligand['percentage']:.2f}%")],
                [p('    Material Ratio:'), p(f"{ligand['molar_ratio']:.2f}:1")],
                [p('    Molar Ratio:'), p(f"{ligand['actual_molar_ratio']:.2f}:1")],
                [p('    Ligand Moles:'), p(f"{ligand['moles']:.6f} mol")],
            ])
        
        data.extend([
            [p(''), p('')],
            [p('TOTAL LIGAND', bold_style), p(f"{results['total_chelator_grams']:.4f} grams")],
            [p('Total Ligand Moles:'), p(f"{results['total_chelator_moles']:.6f} mol")],
            [p('Molar Ratio (Ligand:Metal):', bold_style), p(f"{results['actual_molar_ratio']:.2f}:1", bold_style)],
            [p(''), p('')],
            [p('Final Solution', bold_style), p('')],
            [p('Concentration:'), p(f"{results['concentration_ppm']:.2f} ppm")],
            [p('Concentration:'), p(f"{results['concentration_mg_per_ml']:.4f} mg/mL")],
        ])
        
        if results.get('foliar_recommendation'):
            rec = results['foliar_recommendation']
            data.extend([
                [p(''), p('')],
                [p('Foliar Application Guidance', bold_style), p('')],
                [p('Element:'), p(rec['element_symbol'])],
                [p('Recommended Foliar Range:'), p(f"{rec['min_ppm']:.0f} - {rec['max_ppm']:.0f} ppm")],
            ])
            
            if results.get('application_guidance'):
                data.append([p('Status:'), p(results['application_guidance'])])
            
            # Add LOW range dilution
            if results.get('dilution_low'):
                dil = results['dilution_low']
                data.extend([
                    [p(''), p('')],
                    [p(f"LOW Range Foliar Target: {dil['target_ppm']:.0f} ppm", bold_style), p('')],
                    [p('Stock Solution To Use:'), p(f"{dil['stock_ml']:.1f} mL")],
                    [p('Base Water:'), p(f"{dil['base_water_gallons']:.2f} gal ({dil['base_water_ml']:.1f} mL)")],
                    [p('Applications per Batch:'), p(f"{dil['applications_per_gallon']:.1f}")],
                ])
                if dil.get('cost_per_application'):
                    data.append([p('Cost per Application:'), p(f"${dil['cost_per_application']:.4f}")])
            
            # Add MID range dilution
            if results.get('dilution_mid'):
                dil = results['dilution_mid']
                data.extend([
                    [p(''), p('')],
                    [p(f"MID Range - Target: {dil['target_ppm']:.0f} ppm", bold_style), p('')],
                    [p('Stock Solution:'), p(f"{dil['stock_ml']:.1f} mL")],
                    [p('Base Water:'), p(f"{dil['base_water_gallons']:.2f} gal ({dil['base_water_ml']:.1f} mL)")],
                    [p('Applications per Batch:'), p(f"{dil['applications_per_gallon']:.1f}")],
                ])
                if dil.get('cost_per_application'):
                    data.append([p('Cost per Application:'), p(f"${dil['cost_per_application']:.4f}")])
            
            # Add HIGH range dilution
            if results.get('dilution_high'):
                dil = results['dilution_high']
                data.extend([
                    [p(''), p('')],
                    [p(f"HIGH Range - Target: {dil['target_ppm']:.0f} ppm", bold_style), p('')],
                    [p('Stock Solution:'), p(f"{dil['stock_ml']:.1f} mL")],
                    [p('Base Water:'), p(f"{dil['base_water_gallons']:.2f} gal ({dil['base_water_ml']:.1f} mL)")],
                    [p('Applications per Batch:'), p(f"{dil['applications_per_gallon']:.1f}")],
                ])
                if dil.get('cost_per_application'):
                    data.append([p('Cost per Application:'), p(f"${dil['cost_per_application']:.4f}")])
            
            if rec.get('notes'):
                data.extend([
                    [p(''), p('')],
                    [p('Notes:'), p(rec['notes'])]
                ])
        
        # Add cost information if available
        if results.get('total_batch_cost') or results.get('total_mineral_cost'):
            data.extend([
                [p(''), p('')],
                [p('Cost Information', bold_style), p('')],
            ])
                        
            if results.get('total_batch_cost'):
                data.append([p('Total Batch Cost:'), p(f"${results['total_batch_cost']:.2f}", bold_style)])
            
            if results.get('total_mineral_cost'):
                data.append([p('Total Mineral Cost:'), p(f"${results['total_mineral_cost']:.2f}")])
            
            if results.get('total_chelator_cost'):
                data.append([p('Total Chelator Cost:'), p(f"${results['total_chelator_cost']:.2f}")])
            
            if results.get('cost_per_application'):
                data.append([p('Cost per Dilution Unit:'), p(f"${results['cost_per_application']:.4f}")])
        
        # Create main table
        table = Table(data, colWidths=[3*inch, 3.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C5F2D')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
        ]))
        
        story.append(table)
        
        # Add instructions section on a new page
        if results.get('instructions'):
            #story.append(PageBreak())
            
            instructions_data = [
                [p(''), p('')],
                [p('Instructions & Notes', bold_style), p('')],
            ]
            span_rows = []
            
            for instruction in results['instructions']:
                # Add type badge and title
                type_label = ''
                if instruction['type'] == 'global':
                    type_label = '[Global] '
                elif instruction['type'] == 'ineral':
                    type_label = f"[{instruction['material_name']}] "
                elif instruction['type'] == 'chelator':
                    type_label = f"[{instruction['material_name']}] "
                
                instructions_data.extend([
                    [p(f"{type_label}{instruction['title']}", bold_style), p('')],
                    [p(instruction['content']), p('')],
                ])
                # Track the row index for the content row to span it
                span_rows.append(len(instructions_data) - 1)
            
            instructions_table = Table(instructions_data, colWidths=[3*inch, 3.5*inch])
            instructions_table_styles = [
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C5F2D')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ]
            
            # Add SPAN commands for instruction content rows
            for row_idx in span_rows:
                instructions_table_styles.append(('SPAN', (0, row_idx), (1, row_idx)))
            
            instructions_table.setStyle(TableStyle(instructions_table_styles))
            story.append(instructions_table)
        doc.build(story)
        
        return response


class GetRatioAjaxView(LoginRequiredMixin, GroupRequiredMixin, View):
    def get(self, request):
        mineral_id = request.GET.get('mineral_id')
        chelator_id = request.GET.get('chelator_id')
        
        if not mineral_id or not chelator_id:
            return JsonResponse({'error': 'Missing parameters'}, status=400)
        
        try:
            ratio = ChelationRatio.objects.get(
                group=self.get_group(),
                mineral_id=mineral_id,
                chelator_id=chelator_id
            )
            return JsonResponse({
                'molar_ratio': float(ratio.molar_ratio),
                'is_recommended': ratio.is_recommended
            })
        except ChelationRatio.DoesNotExist:
            return JsonResponse({
                'molar_ratio': 1.00,
                'is_recommended': False,
                'warning': 'No chelation ratio found. Using default 1:1 ratio.'
            })


class FoliarRecommendationListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = FoliarRecommendation
    template_name = 'chemistry/foliar_recommendation_list.html'
    context_object_name = 'recommendations'
    
    def get_queryset(self):
        return FoliarRecommendation.objects.filter(group=self.get_group(), is_active=True)


class FoliarRecommendationCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = FoliarRecommendation
    form_class = FoliarRecommendationForm
    template_name = 'chemistry/foliar_recommendation_form.html'
    success_url = reverse_lazy('chemistry:foliar_recommendation_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Foliar recommendation created successfully.'))
        return super().form_valid(form)


class FoliarRecommendationUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = FoliarRecommendation
    form_class = FoliarRecommendationForm
    template_name = 'chemistry/foliar_recommendation_form.html'
    success_url = reverse_lazy('chemistry:foliar_recommendation_list')
    
    def get_queryset(self):
        return FoliarRecommendation.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Foliar recommendation updated successfully.'))
        return super().form_valid(form)


class FoliarRecommendationDeleteView(LoginRequiredMixin, GroupRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        recommendation = get_object_or_404(FoliarRecommendation, pk=kwargs['pk'], group=self.get_group())
        recommendation.is_active = False
        recommendation.save()
        messages.success(request, _('Foliar recommendation deactivated successfully.'))
        return redirect('chemistry:foliar_recommendation_list')


class CalculationInstructionListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = CalculationInstruction
    template_name = 'chemistry/instruction_list.html'
    context_object_name = 'instructions'
    
    def get_queryset(self):
        return CalculationInstruction.objects.filter(group=self.get_group(), is_active=True)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        instructions = context['instructions']
        context['global_instructions'] = instructions.filter(instruction_type='global')
        context['mineral_instructions'] = instructions.filter(instruction_type='mineral')
        context['chelator_instructions'] = instructions.filter(instruction_type='chelator')
        return context


class CalculationInstructionCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = CalculationInstruction
    form_class = CalculationInstructionForm
    template_name = 'chemistry/instruction_form.html'
    success_url = reverse_lazy('chemistry:instruction_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Instruction created successfully.'))
        return super().form_valid(form)


class CalculationInstructionUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = CalculationInstruction
    form_class = CalculationInstructionForm
    template_name = 'chemistry/instruction_form.html'
    success_url = reverse_lazy('chemistry:instruction_list')
    
    def get_queryset(self):
        return CalculationInstruction.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Instruction updated successfully.'))
        return super().form_valid(form)


class CalculationInstructionDeleteView(LoginRequiredMixin, GroupRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        instruction = get_object_or_404(CalculationInstruction, pk=kwargs['pk'], group=self.get_group())
        instruction.is_active = False
        instruction.save()
        messages.success(request, _('Instruction deactivated successfully.'))
        return redirect('chemistry:instruction_list')


class MaterialPurchaseListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = MaterialPurchase
    template_name = 'chemistry/material_purchase_list.html'
    context_object_name = 'purchases'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = MaterialPurchase.objects.filter(group=self.get_group()).select_related('material')
        
        material_id = self.request.GET.get('material')
        if material_id:
            queryset = queryset.filter(material_id=material_id)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['materials'] = Material.objects.filter(group=self.get_group(), is_active=True)
        context['selected_material'] = self.request.GET.get('material', '')
        return context


class MaterialPurchaseCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = MaterialPurchase
    form_class = MaterialPurchaseForm
    template_name = 'chemistry/material_purchase_form.html'
    success_url = reverse_lazy('chemistry:purchase_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Purchase recorded successfully.'))
        return super().form_valid(form)


class MaterialPurchaseUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = MaterialPurchase
    form_class = MaterialPurchaseForm
    template_name = 'chemistry/material_purchase_form.html'
    success_url = reverse_lazy('chemistry:purchase_list')
    
    def get_queryset(self):
        return MaterialPurchase.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Purchase updated successfully.'))
        return super().form_valid(form)


class MaterialPurchaseDeleteView(LoginRequiredMixin, GroupRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        purchase = get_object_or_404(MaterialPurchase, pk=kwargs['pk'], group=self.get_group())
        purchase.delete()
        messages.success(request, _('Purchase deleted successfully.'))
        return redirect('chemistry:purchase_list')


class MaterialPurchaseHistoryView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = MaterialPurchase
    template_name = 'chemistry/material_purchase_history.html'
    context_object_name = 'purchases'
    
    def get_queryset(self):
        material_id = self.kwargs.get('pk')
        return MaterialPurchase.objects.filter(
            material_id=material_id,
            group=self.get_group()
        ).order_by('-purchase_date', '-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        material_id = self.kwargs.get('pk')
        context['material'] = get_object_or_404(Material, pk=material_id, group=self.get_group())
        return context
