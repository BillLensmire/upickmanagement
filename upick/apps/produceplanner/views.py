from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, CreateView, UpdateView, DetailView, DeleteView, TemplateView
from django.urls import reverse_lazy, reverse
from django.contrib import messages
from datetime import timedelta, datetime
from django.db import transaction
from .models import ProducePlanOverview, UpickPlannerParent, UpickEstPlantHarvestPerPick, UpickDay, UpickSeasonPass
from apps.plants.models import Plant, Variety
from .forms import ProducePlanOverviewForm, UpickConfigurationForm, UpickEstPlantHarvestPerPickForm, UpickDayForm, UpickSeasonPassForm
from apps.schedule.models import PlantingSchedule, GardenBed
from django.db.models import Case, When

def get_user_group(request):
    """Get the user's active group or return None if user has no groups.
    Also adds an error message if the user has no groups.
    """
    if not request.user.groups.exists():
        messages.error(request, 'You must be a member of at least one group to perform this action. Please contact your administrator.')
        return None
    return request.user.groups.first()

@login_required
def produce_availability_report(request, overview_id):
    overview = get_object_or_404(ProducePlanOverview, id=overview_id, group__in=request.user.groups.all())
    # Get the selected seed types from the query parameters
    selected_seed_types = request.GET.getlist('seed_type')
    
    # Get all planting schedules for this overview
    
    # Use the choices directly from the Plant model
    seed_type_choices = Plant.SEED_TYPE_CHOICES
    
    # Set all seed types as selected by default if none are selected
    selected_seed_types = request.GET.getlist('seed_type', [choice[0] for choice in seed_type_choices])
    
    # Filter by seed types if any are selected
    planting_schedules = []
    if selected_seed_types:
        planting_schedules = PlantingSchedule.objects.filter(produce_plan=overview).select_related('variety', 'variety__variety_plant')
        planting_schedules = planting_schedules.filter(variety__variety_plant__seed_type__in=selected_seed_types)
    

        # Get only plants that have entries in the PlantingSchedules
        varieties_with_schedules = planting_schedules.values_list('variety', flat=True).distinct()
    
    # Find the first Sunday before or on the start date
    start_date = overview.overall_start_date
    days_to_sunday = start_date.weekday() + 1  # weekday() returns 0-6 (Mon-Sun), so add 1 to get days until previous Sunday
    if days_to_sunday < 7:  # Only adjust if we're not already on a Sunday
        start_date = start_date - timedelta(days=days_to_sunday)

    # Generate weeks until we pass the end date
    date_ranges = []
    current_date = start_date
    while current_date <= overview.overall_end_date:
        week_end = current_date + timedelta(days=6)  # Saturday
        date_ranges.append({
            'date': current_date,
            'date_range': f"{current_date.strftime('%m/%d')}"
        })
        current_date += timedelta(days=7)  # Move to next Sunday

    # Create a matrix with plants/varieties as rows and weeks as columns
    plant_matrix = []
    
    # Create a dictionary to track unique plant/variety combinations
    unique_combinations = {}
    
    # Now add plants with varieties
    for schedule in planting_schedules:
        variety = schedule.variety
        plant = variety.variety_plant
        key = (plant.id, variety.id)
        
        if key not in unique_combinations:
            unique_combinations[key] = {
                'plant': f"{plant.name} ({variety.variety_name})",
                'plant_id': plant.id,
                'variety_id': variety.id,
                'availability': []
            }

        # For each week, check if the variety is available
        row = unique_combinations[key]
        if not row['availability']:
            # Only calculate availability if we haven't done it yet
            for week in date_ranges:
                variety_start_date = schedule.harvest_date
                variety_end_date = schedule.harvest_date + timedelta(days=variety.variety_days_to_maturity)
                is_available = variety_start_date <= week['date'] <= variety_end_date
                row['availability'].append(is_available)
    
    # Convert the dictionary values to a list for the template
    plant_matrix = list(unique_combinations.values())

    # Sort plant_matrix by plant name
    plant_matrix.sort(key=lambda x: x['plant'])
    
    context = {
        'overview': overview,
        'date_ranges': date_ranges,
        'plant_matrix': plant_matrix,
        'page_app': 'produceplanner',
        'page_name': 'report',
        'page_action': 'view',
        'seed_type_choices': seed_type_choices,
        'selected_seed_types': selected_seed_types
    }
    return render(request, 'produceplanner/report.html', context)

@login_required
def get_varieties(request, pk):
    varieties = Variety.objects.filter(variety_plant=pk).order_by('variety_name')
    print("varieties", varieties)
    jresp = JsonResponse({'varieties': list(varieties.values('id', 'variety_name'))})
    print("jresp", jresp.content)
    return jresp

class ProducePlanOverviewListView(LoginRequiredMixin, ListView):
    model = ProducePlanOverview
    template_name = 'produceplanner/overview_list.html'
    context_object_name = 'overviews'

    def get_queryset(self):
        return super().get_queryset().filter(group__in=self.request.user.groups.all())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'overview'
        context['page_action'] = 'list'
        return context

class ProducePlanOverviewCreateView(LoginRequiredMixin, CreateView):
    model = ProducePlanOverview
    template_name = 'produceplanner/overview_form.html'
    form_class = ProducePlanOverviewForm
    success_url = reverse_lazy('produceplanner:overview_list')

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        return form

    def form_valid(self, form):
        group = get_user_group(self.request)
        if not group:
            form.add_error(None, 'You must be a member of at least one group to create a produce plan overview.')
            return self.form_invalid(form)
        instance = form.save(commit=False)
        instance.group = group
        instance.save()
        messages.success(self.request, 'Produce plan overview created successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'overview'
        context['page_action'] = 'form'
        return context

class ProducePlanOverviewUpdateView(LoginRequiredMixin, UpdateView):
    model = ProducePlanOverview
    template_name = 'produceplanner/overview_form.html'
    form_class = ProducePlanOverviewForm
    success_url = reverse_lazy('produceplanner:overview_list')

    def get_queryset(self):
        return super().get_queryset().filter(group__in=self.request.user.groups.all())

    def form_valid(self, form):
        messages.success(self.request, 'Produce plan overview updated successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'overview'
        context['page_action'] = 'form'
        return context

class ProducePlanOverviewDuplicateView(LoginRequiredMixin, CreateView):
    model = ProducePlanOverview
    template_name = 'produceplanner/overview_duplicate_form.html'
    form_class = ProducePlanOverviewForm
    success_url = reverse_lazy('produceplanner:overview_list')
    
    def get_initial(self):
        # Get the original plan to duplicate
        original_plan = get_object_or_404(
            ProducePlanOverview, 
            pk=self.kwargs['pk'],
            group__in=self.request.user.groups.all()
        )
        
        # Set initial values based on the original plan
        initial = {
            'name': f"Copy of {original_plan.name}",
            'year': original_plan.year,
            'overall_start_date': original_plan.overall_start_date,
            'overall_end_date': original_plan.overall_end_date,
            'spring_frost_date': original_plan.spring_frost_date,
            'fall_frost_date': original_plan.fall_frost_date,
        }
        return initial
    
    def form_valid(self, form):
        # Get the original plan
        original_plan = get_object_or_404(
            ProducePlanOverview, 
            pk=self.kwargs['pk'],
            group__in=self.request.user.groups.all()
        )
        
        # Get user's group
        group = get_user_group(self.request)
        if not group:
            form.add_error(None, 'You must be a member of at least one group to duplicate a produce plan.')
            return self.form_invalid(form)
        
        # Save the new plan with the form data
        with transaction.atomic():
            # Create new plan
            new_plan = form.save(commit=False)
            new_plan.group = group
            new_plan.save()
            
            # Duplicate associated planting schedules
            original_schedules = PlantingSchedule.objects.filter(produce_plan=original_plan)
            for schedule in original_schedules:
                # Create a new planting schedule with the same attributes
                new_schedule = PlantingSchedule(
                    group=group,
                    garden_bed=schedule.garden_bed,
                    variety=schedule.variety,
                    produce_plan=new_plan,  # Link to the new plan
                    seed_inventory=schedule.seed_inventory,
                    inside_planting_date=schedule.inside_planting_date,
                    quantity=schedule.quantity,
                    rows=schedule.rows,
                    notes=schedule.notes,
                    location_notes=schedule.location_notes,
                    status='PLANNED',  # Always set as planned for the duplicate
                    outside_planting_date=schedule.outside_planting_date,
                    harvest_date=schedule.harvest_date,
                    succession_group=schedule.succession_group,
                    x_position=schedule.x_position,
                    y_position=schedule.y_position
                )
                new_schedule.save()
            
            # Add success message
            schedule_count = original_schedules.count()
            if schedule_count > 0:
                messages.success(
                    self.request, 
                    f'Produce plan "{new_plan.name}" created successfully as a duplicate of "{original_plan.name}" with {schedule_count} planting schedules.'
                )
            else:
                messages.success(
                    self.request, 
                    f'Produce plan "{new_plan.name}" created successfully as a duplicate of "{original_plan.name}".'
                )
            
            # Set the success URL to the detail view of the new plan
            self.success_url = reverse('produceplanner:overview_detail', kwargs={'pk': new_plan.pk})
            
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        original_plan = get_object_or_404(
            ProducePlanOverview, 
            pk=self.kwargs['pk'],
            group__in=self.request.user.groups.all()
        )
        context['original_plan'] = original_plan
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'overview'
        context['page_action'] = 'duplicate'
        return context


class ProducePlanOverviewDetailView(LoginRequiredMixin, DetailView):
    model = ProducePlanOverview
    template_name = 'produceplanner/overview_detail_plan.html'
    context_object_name = 'overview'

    def get_queryset(self):
        return super().get_queryset().filter(group__in=self.request.user.groups.all())
        
    def get_success_url(self):
        return reverse_lazy('produceplanner:overview_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['produce_plans'] = PlantingSchedule.objects.filter(produce_plan=self.object).select_related('variety').order_by('variety__variety_name')
        context['available_plants'] = Plant.objects.all().filter(group__in=self.request.user.groups.all())
        context['available_varieties'] = Variety.objects.all().filter(group__in=self.request.user.groups.all())
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'overview'
        context['page_action'] = 'detail'
        return context

class ProducePlanDeleteView2(LoginRequiredMixin, DeleteView):
    model = ProducePlanOverview
    template_name = 'produceplanner/produceplan_confirm_delete2.html'
    context_object_name = 'produceplan'
    
    def get_success_url(self):
        return reverse_lazy('produceplanner:overview_list')

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        success_url = self.get_success_url()
        self.object.delete()
        messages.success(request, 'Produce plan deleted')
        return redirect(success_url)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        produceplanoverviewid = self.request.GET.get('produceplanoverviewid')
        context['produceplanoverviewid'] = produceplanoverviewid
        selectedproduce_plan = ProducePlanOverview.objects.filter(id=produceplanoverviewid).first()
        context['selectedproduce_plan'] = selectedproduce_plan
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'produceplan'
        context['page_action'] = 'delete'
        return context


# UpickConfiguration Views
class UpickConfigurationListView(LoginRequiredMixin, ListView):
    model = UpickPlannerParent
    template_name = 'produceplanner/upick_configuration_list.html'
    context_object_name = 'configurations'

    def get_queryset(self):
        return super().get_queryset().filter(group__in=self.request.user.groups.all())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'upick_configuration'
        context['page_action'] = 'list'
        return context

class UpickConfigurationCreateView(LoginRequiredMixin, CreateView):
    model = UpickPlannerParent
    form_class = UpickConfigurationForm
    template_name = 'produceplanner/upick_configuration_form.html'

    def get_success_url(self):
        return reverse('produceplanner:upick_configuration_detail', kwargs={'pk': self.object.pk})

    def get_initial(self):
        initial = super().get_initial()
        produce_plan_overview_id = self.kwargs.get('produce_plan_overview_id')
        if produce_plan_overview_id:
            initial['produce_plan_overview'] = get_object_or_404(ProducePlanOverview, id=produce_plan_overview_id).id
        return initial

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        plan_overviews = ProducePlanOverview.objects.filter(group__in=self.request.user.groups.all())
        context['plan_overviews'] = plan_overviews
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'upick_configuration'
        context['page_action'] = 'create'
        return context

    def form_invalid(self, form):
        print(self.request.POST)
        print(form.errors)
        return super().form_invalid(form)

    def form_valid(self, form):
        group = get_user_group(self.request)
        if not group:
            form.add_error(None, 'You must be a member of at least one group to create a configuration.')
            return self.form_invalid(form)
        instance = form.save(commit=False)
        instance.group = group
        # Get the overview ID from the URL or form
        produce_plan_overview_id = self.kwargs.get('produce_plan_overview_id')
        if produce_plan_overview_id:
            instance.produce_plan_overview = get_object_or_404(ProducePlanOverview, id=produce_plan_overview_id)

        instance.save()

        # create all of the harvest estimates for the given produce plan overview
        schedule_list = PlantingSchedule.objects.filter(produce_plan=instance.produce_plan_overview)
        processed_plants = set()
        for schedule in schedule_list:
            plant = schedule.variety.variety_plant
            if plant.id not in processed_plants:
                uppp = UpickEstPlantHarvestPerPick.objects.create(
                    upick_configuration=instance,
                    plant=plant,
                    notes="",
                    est_harvest_quantity=0,
                    harvest_units=plant.yield_unit
                )
                uppp.save()
                processed_plants.add(plant.id)
            
        messages.success(self.request, 'Upick configuration created successfully.')
        return super().form_valid(form)

class UpickConfigurationUpdateView(LoginRequiredMixin, UpdateView):
    model = UpickPlannerParent
    form_class = UpickConfigurationForm
    template_name = 'produceplanner/upick_configuration_form.html'

    def get_queryset(self):
        return super().get_queryset().filter(group__in=self.request.user.groups.all())

    def get_success_url(self):
        return reverse('produceplanner:upick_configuration_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Upick configuration updated successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'upick_configuration'
        context['page_action'] = 'update'
        return context

class UpickConfigurationDetailView(LoginRequiredMixin, DetailView):
    model = UpickPlannerParent
    template_name = 'produceplanner/upick_configuration_detail.html'
    context_object_name = 'configuration'

    def get_queryset(self):
        return super().get_queryset().filter(group__in=self.request.user.groups.all())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'upick_configuration'
        context['page_action'] = 'detail'
        
        # Add related objects to context
        configuration = self.get_object()
        days_order = Case(
            When(day='SUNDAY', then=0),
            When(day='MONDAY', then=1),
            When(day='TUESDAY', then=2),
            When(day='WEDNESDAY', then=3),
            When(day='THURSDAY', then=4),
            When(day='FRIDAY', then=5),
            When(day='SATURDAY', then=6),
        )
        num_weeks_in_season = (configuration.produce_plan_overview.overall_end_date - configuration.produce_plan_overview.overall_start_date).days // 7
        num_weekly_picks = 0
        for pick in configuration.pick_days.all():
            num_weekly_picks += pick.num_picks
        total_num_picks_in_week = num_weekly_picks
        total_num_weekly_picks = num_weekly_picks * num_weeks_in_season
        total_num_tickets = total_num_weekly_picks * configuration.num_tickets_per_pick
        total_num_season_pass_visits = 0
        total_num_season_passes = 0
        total_revenue_season_passes = 0
        for pass_ in configuration.season_passes.all():
            total_num_season_passes += pass_.quantity_available
            total_revenue_season_passes += pass_.price * pass_.quantity_available
            pass_zero = pass_.quantity_available * pass_.percent_passes_used_zero / 100
            pass_once = pass_.quantity_available * pass_.percent_passes_used_once / 100
            pass_twice = pass_.quantity_available * pass_.percent_passes_used_twice / 100
            pass_three_or_more = pass_.quantity_available * pass_.percent_passes_used_three_or_more_times / 100
            total_num_season_pass_visits += (pass_once) + \
                                    (pass_twice * 2) + \
                                    (pass_three_or_more * pass_.average_num_picks_per_pass)
        total_revenue_tickets = total_num_tickets * configuration.ticket_price
        total_revenue = total_revenue_tickets + total_revenue_season_passes

        total_ticket_produce_revenue = total_num_tickets * configuration.est_produce_sale_amount_per_pick_per_ticket
        total_season_pass_produce_revenue = total_num_season_pass_visits * configuration.est_produce_sale_amount_per_pick_per_season_pass
        total_upick_revenue = total_ticket_produce_revenue + total_season_pass_produce_revenue + total_revenue_tickets + total_revenue_season_passes
        
        number_of_people_per_pick = configuration.number_of_people_per_ticket * configuration.num_tickets_per_pick
        context['total_num_season_pass_visits'] = total_num_season_pass_visits
        context['total_num_weekly_picks'] = total_num_weekly_picks
        context['total_num_tickets'] = total_num_tickets
        context['total_revenue_tickets'] = total_revenue_tickets
        context['total_revenue_season_passes'] = total_revenue_season_passes
        context['total_num_season_passes'] = total_num_season_passes
        context['total_upick_revenue'] = total_upick_revenue
        context['total_ticket_produce_revenue'] = total_ticket_produce_revenue
        context['total_season_pass_produce_revenue'] = total_season_pass_produce_revenue        
        context['num_weeks_in_season'] = num_weeks_in_season
        context['total_num_picks_in_week'] = total_num_picks_in_week
        context['number_of_people_per_pick'] = number_of_people_per_pick
        context['harvest_estimates'] = UpickEstPlantHarvestPerPick.objects.filter(upick_configuration=configuration).order_by('plant__seed_type', 'plant__name')
        context['pick_days'] = UpickDay.objects.filter(upick_configuration=configuration).order_by(days_order)
        context['season_passes'] = UpickSeasonPass.objects.filter(upick_configuration=configuration)
        context['total_revenue'] = total_revenue
        return context

class UpickConfigurationDeleteView(LoginRequiredMixin, DeleteView):
    model = UpickPlannerParent
    template_name = 'produceplanner/upick_configuration_confirm_delete.html'
    context_object_name = 'configuration'

    def get_queryset(self):
        return UpickPlannerParent.objects.filter(group__in=self.request.user.groups.all())

    def get_success_url(self):
        return reverse_lazy('produceplanner:upick_configuration_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Upick configuration deleted successfully.')
        return super().delete(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'upick_configuration'
        context['page_action'] = 'delete'
        return context


class UpickConfigurationDuplicateView(LoginRequiredMixin, CreateView):
    model = UpickPlannerParent
    template_name = 'produceplanner/upick_configuration_duplicate_form.html'
    form_class = UpickConfigurationForm
    
    def get_initial(self):
        # Get the original configuration to duplicate
        original_config = get_object_or_404(
            UpickPlannerParent, 
            pk=self.kwargs['pk'],
            group__in=self.request.user.groups.all()
        )
        
        # Set initial values based on the original configuration
        initial = {
            'name': f"Copy of {original_config.name}",
            'year': original_config.year,
            'produce_plan_overview': original_config.produce_plan_overview,
            'notes': original_config.notes,
            'percent_buffer_plants': original_config.percent_buffer_plants,
            'num_tickets_per_pick': original_config.num_tickets_per_pick,
            'ticket_price': original_config.ticket_price,
            'est_produce_sale_amount_per_pick_per_ticket': original_config.est_produce_sale_amount_per_pick_per_ticket,
            'est_produce_sale_amount_per_pick_per_season_pass': original_config.est_produce_sale_amount_per_pick_per_season_pass,
            'number_of_people_per_ticket': original_config.number_of_people_per_ticket,
            'num_tickets_per_pick': original_config.num_tickets_per_pick
        }
        return initial
    
    def form_error(self, form):
        messages.error(self.request, 'You must be a member of at least one group to duplicate a U-Pick planner.')
        return super().form_error(form)

    def form_valid(self, form):
        # Get the original configuration
        original_config = get_object_or_404(
            UpickPlannerParent, 
            pk=self.kwargs['pk'],
            group__in=self.request.user.groups.all()
        )
        
        # Get user's group
        group = get_user_group(self.request)
        if not group:
            form.add_error(None, 'You must be a member of at least one group to duplicate a U-Pick planner.')
            return self.form_invalid(form)
        
        # Save the new configuration with the form data
        with transaction.atomic():
            # Create new configuration
            new_config = form.save(commit=False)
            new_config.group = group
            new_config.save()
            
            # Duplicate associated plant harvest estimates
            original_harvests = UpickEstPlantHarvestPerPick.objects.filter(upick_configuration=original_config)
            for harvest in original_harvests:
                # Create a new harvest estimate with the same attributes
                new_harvest = UpickEstPlantHarvestPerPick(
                    upick_configuration=new_config,
                    plant=harvest.plant,
                    notes=harvest.notes,
                    est_harvest_quantity=harvest.est_harvest_quantity,
                    harvest_units=harvest.harvest_units,
                    percent_ticket_purchase=harvest.percent_ticket_purchase
                )
                new_harvest.save()
            
            # Duplicate associated pick days
            original_days = UpickDay.objects.filter(upick_configuration=original_config)
            for day in original_days:
                # Create a new pick day with the same attributes
                new_day = UpickDay(
                    upick_configuration=new_config,
                    day=day.day,
                    notes=day.notes,
                    num_picks=day.num_picks,
                    num_hours_per_pick=day.num_hours_per_pick,
                    start_time_of_day=day.start_time_of_day,
                    end_time_of_day=day.end_time_of_day
                )
                new_day.save()
            
            # Duplicate associated season passes
            original_passes = UpickSeasonPass.objects.filter(upick_configuration=original_config)
            for season_pass in original_passes:
                # Create a new season pass with the same attributes
                new_pass = UpickSeasonPass(
                    upick_configuration=new_config,
                    pass_type=season_pass.pass_type,
                    notes=season_pass.notes,
                    price=season_pass.price,
                    weekday_only=season_pass.weekday_only,
                    max_num_people=season_pass.max_num_people,
                    quantity_available=season_pass.quantity_available,
                    percent_passes_used_zero=season_pass.percent_passes_used_zero,
                    percent_passes_used_once=season_pass.percent_passes_used_once,
                    percent_passes_used_twice=season_pass.percent_passes_used_twice,
                    percent_passes_used_three_or_more_times=season_pass.percent_passes_used_three_or_more_times,
                    average_num_picks_per_pass=season_pass.average_num_picks_per_pass
                )
                new_pass.save()
            
            # Add success message with counts of duplicated items
            harvest_count = original_harvests.count()
            day_count = original_days.count()
            pass_count = original_passes.count()
            
            message = f'U-Pick Planner "{new_config.name}" created successfully as a duplicate of "{original_config.name}"'
            if harvest_count > 0 or day_count > 0 or pass_count > 0:
                message += f' with {harvest_count} harvest estimates, {day_count} pick days, and {pass_count} season passes.'
            else:
                message += '.'
                
            messages.success(self.request, message)
            
            # Set the success URL to the detail view of the new configuration
            self.success_url = reverse('produceplanner:upick_configuration_detail', kwargs={'pk': new_config.pk})
            
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        original_config = get_object_or_404(
            UpickPlannerParent, 
            pk=self.kwargs['pk'],
            group__in=self.request.user.groups.all()
        )
        context['original_config'] = original_config
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'upick_configuration'
        context['page_action'] = 'duplicate'
        return context

# UpickEstPlantHarvestPerPick Views
class UpickEstPlantHarvestPerPickCreateView(LoginRequiredMixin, CreateView):
    model = UpickEstPlantHarvestPerPick
    form_class = UpickEstPlantHarvestPerPickForm
    template_name = 'produceplanner/upick_est_plant_harvest_per_pick_form.html'

    def get_success_url(self):
        return reverse('produceplanner:upick_configuration_detail', kwargs={'pk': self.kwargs['config_id']})

    def form_valid(self, form):
        config_id = self.kwargs.get('config_id')
        configuration = get_object_or_404(UpickPlannerParent, id=config_id, group__in=self.request.user.groups.all())
        
        instance = form.save(commit=False)
        instance.upick_configuration = configuration
        instance.save()
        
        messages.success(self.request, 'Harvest estimate created successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'upick_harvest_estimate'
        context['page_action'] = 'create'
        context['configuration'] = get_object_or_404(UpickPlannerParent, id=self.kwargs['config_id'])
        return context

class UpickEstPlantHarvestPerPickUpdateView(LoginRequiredMixin, UpdateView):
    model = UpickEstPlantHarvestPerPick
    form_class = UpickEstPlantHarvestPerPickForm
    template_name = 'produceplanner/upick_est_plant_harvest_per_pick_form.html'

    def get_queryset(self):
        return super().get_queryset().filter(upick_configuration__group__in=self.request.user.groups.all())

    def get_success_url(self):
        return reverse('produceplanner:upick_configuration_detail', kwargs={'pk': self.object.upick_configuration.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Harvest estimate updated successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'upick_harvest_estimate'
        context['page_action'] = 'update'
        context['configuration'] = self.object.upick_configuration
        return context

class UpickEstPlantHarvestPerPickDeleteView(LoginRequiredMixin, DeleteView):
    model = UpickEstPlantHarvestPerPick
    template_name = 'produceplanner/upick_est_plant_harvest_per_pick_confirm_delete.html'
    context_object_name = 'harvest_estimate'

    def get_queryset(self):
        return super().get_queryset().filter(upick_configuration__group__in=self.request.user.groups.all())

    def get_success_url(self):
        return reverse('produceplanner:upick_configuration_detail', kwargs={'pk': self.object.upick_configuration.pk})

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Harvest estimate deleted successfully.')
        return super().delete(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'upick_harvest_estimate'
        context['page_action'] = 'delete'
        return context

# UpickDay Views
class UpickDayCreateView(LoginRequiredMixin, CreateView):
    model = UpickDay
    form_class = UpickDayForm
    template_name = 'produceplanner/upick_day_form.html'

    def get_success_url(self):
        return reverse('produceplanner:upick_configuration_detail', kwargs={'pk': self.kwargs['config_id']})

    def form_valid(self, form):
        config_id = self.kwargs.get('config_id')
        configuration = get_object_or_404(UpickPlannerParent, id=config_id, group__in=self.request.user.groups.all())
        
        instance = form.save(commit=False)
        instance.upick_configuration = configuration
        instance.save()
        
        messages.success(self.request, 'Pick day created successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'upick_day'
        context['page_action'] = 'create'
        context['configuration'] = get_object_or_404(UpickPlannerParent, id=self.kwargs['config_id'])
        return context

class UpickDayUpdateView(LoginRequiredMixin, UpdateView):
    model = UpickDay
    form_class = UpickDayForm
    template_name = 'produceplanner/upick_day_form.html'

    def get_queryset(self):
        return super().get_queryset().filter(upick_configuration__group__in=self.request.user.groups.all())

    def get_success_url(self):
        return reverse('produceplanner:upick_configuration_detail', kwargs={'pk': self.object.upick_configuration.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Pick day updated successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'upick_day'
        context['page_action'] = 'update'
        context['configuration'] = self.object.upick_configuration
        return context

class UpickDayDeleteView(LoginRequiredMixin, DeleteView):
    model = UpickDay
    template_name = 'produceplanner/upick_day_confirm_delete.html'
    context_object_name = 'pick_day'

    def get_queryset(self):
        return super().get_queryset().filter(upick_configuration__group__in=self.request.user.groups.all())

    def get_success_url(self):
        return reverse('produceplanner:upick_configuration_detail', kwargs={'pk': self.object.upick_configuration.pk})

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Pick day deleted successfully.')
        return super().delete(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'upick_day'
        context['page_action'] = 'delete'
        return context

# UpickSeasonPass Views
class UpickSeasonPassCreateView(LoginRequiredMixin, CreateView):
    model = UpickSeasonPass
    form_class = UpickSeasonPassForm
    template_name = 'produceplanner/upick_season_pass_form.html'

    def get_success_url(self):
        return reverse('produceplanner:upick_configuration_detail', kwargs={'pk': self.kwargs['config_id']})

    def form_valid(self, form):
        config_id = self.kwargs.get('config_id')
        configuration = get_object_or_404(UpickPlannerParent, id=config_id, group__in=self.request.user.groups.all())
        
        instance = form.save(commit=False)
        instance.upick_configuration = configuration
        instance.save()
        
        messages.success(self.request, 'Season pass created successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'upick_season_pass'
        context['page_action'] = 'create'
        context['configuration'] = get_object_or_404(UpickPlannerParent, id=self.kwargs['config_id'])
        return context

class UpickSeasonPassUpdateView(LoginRequiredMixin, UpdateView):
    model = UpickSeasonPass
    form_class = UpickSeasonPassForm
    template_name = 'produceplanner/upick_season_pass_form.html'

    def get_queryset(self):
        return super().get_queryset().filter(upick_configuration__group__in=self.request.user.groups.all())

    def get_success_url(self):
        return reverse('produceplanner:upick_configuration_detail', kwargs={'pk': self.object.upick_configuration.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Season pass updated successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'upick_season_pass'
        context['page_action'] = 'update'
        context['configuration'] = self.object.upick_configuration
        return context

class UpickSeasonPassDeleteView(LoginRequiredMixin, DeleteView):
    model = UpickSeasonPass
    template_name = 'produceplanner/upick_season_pass_confirm_delete.html'
    context_object_name = 'season_pass'

    def get_queryset(self):
        return super().get_queryset().filter(upick_configuration__group__in=self.request.user.groups.all())

    def get_success_url(self):
        return reverse('produceplanner:upick_configuration_detail', kwargs={'pk': self.object.upick_configuration.pk})

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Season pass deleted successfully.')
        return super().delete(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'upick_season_pass'
        context['page_action'] = 'delete'
        return context

class ProducePlanPDFView(LoginRequiredMixin, DetailView):
    def get(self, request, *args, **kwargs):
        from django.http import HttpResponse
        from weasyprint import HTML
        from django.template.loader import render_to_string
        from datetime import datetime
        from .models import UpickEstPlantHarvestPerPick, UpickDay, UpickSeasonPass, UpickPlannerParent

        # Fetch configuration and related data
        upick_configuration = get_object_or_404(UpickPlannerParent, id=kwargs['config_id'], group__in=request.user.groups.all())
        harvest_estimates = UpickEstPlantHarvestPerPick.objects.filter(
            upick_configuration=upick_configuration
        ).order_by('plant__name')
        pick_days = UpickDay.objects.filter(
            upick_configuration=upick_configuration
        ).order_by('day')
        season_passes = UpickSeasonPass.objects.filter(
            upick_configuration=upick_configuration
        )

        # Render HTML to string
        context = {
            'upick_configuration': upick_configuration,
            'harvest_estimates': harvest_estimates,
            'pick_days': pick_days,
            'season_passes': season_passes
        }
        html_string = render_to_string(
            'produceplanner/produce_plan_pdf.html', context
        )

        # Generate PDF
        html = HTML(string=html_string, base_url=request.build_absolute_uri())
        pdf = html.write_pdf()

        # Respond with PDF
        response = HttpResponse(pdf, content_type='application/pdf')
        filename = f"configuration_{upick_configuration.pk}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response

class UpickPlantEstimatePDFView(LoginRequiredMixin, TemplateView):
    def get(self, request, *args, **kwargs):
        from django.http import HttpResponse
        from weasyprint import HTML
        from django.template.loader import render_to_string
        import tempfile
        from datetime import datetime
        
        # Get the upick configuration
        upick_configuration = get_object_or_404(UpickPlannerParent, id=kwargs['config_id'], group__in=request.user.groups.all())

        num_weeks_in_season = (upick_configuration.produce_plan_overview.overall_end_date - upick_configuration.produce_plan_overview.overall_start_date).days // 7
        
        num_ticket_picks_in_week = 0
        for pick in upick_configuration.pick_days.all():
            num_ticket_picks_in_week += pick.num_picks
        
        num_ticket_picks_in_season = num_ticket_picks_in_week * num_weeks_in_season

        plant_harvest_demand = UpickEstPlantHarvestPerPick.objects.filter(upick_configuration=upick_configuration)

        num_pass_picks_in_season = 0
        for pass_ in upick_configuration.season_passes.all():
            pass_zero = pass_.quantity_available * pass_.percent_passes_used_zero / 100
            pass_once = pass_.quantity_available * pass_.percent_passes_used_once / 100
            pass_twice = pass_.quantity_available * pass_.percent_passes_used_twice / 100
            pass_three_or_more = pass_.quantity_available * pass_.percent_passes_used_three_or_more_times / 100
            num_pass_picks_in_season += (pass_once) + \
                                    (pass_twice * 2) + \
                                    (pass_three_or_more * pass_.average_num_picks_per_pass)
        num_pass_picks_in_week = num_pass_picks_in_season / num_weeks_in_season
        num_picks_in_week = num_pass_picks_in_week + num_ticket_picks_in_week
        num_picks_in_season = num_ticket_picks_in_season + num_pass_picks_in_season

        # Initialize a dictionary with empty lists for each unit
        plant_harvest_dict = {upick_plant.plant: {'harvest_ticket_demand_week':[], 'harvest_pass_demand_week':[], 'plant_needed_ticket_seasonal':[], 'plant_needed_pass_seasonal':[]} for upick_plant in plant_harvest_demand}

        for upick_plant in plant_harvest_demand:
            plant = upick_plant.plant
            plant_purchase_percent = upick_plant.percent_ticket_purchase/100
            plant_harvest_dict[plant]['harvest_ticket_demand_week'].append(upick_plant.est_harvest_quantity * num_ticket_picks_in_week * plant_purchase_percent)
            plant_harvest_dict[plant]['harvest_pass_demand_week'].append(upick_plant.est_harvest_quantity * num_pass_picks_in_week * plant_purchase_percent)

            average_yield = (plant.estimated_yield_per_week_low + plant.estimated_yield_per_week_high) / 2
            if plant.estimated_yield_per_week_high == 1:
                plant_harvest_dict[plant]['plant_needed_ticket_seasonal'].append(upick_plant.est_harvest_quantity * (num_ticket_picks_in_season * plant_purchase_percent))
                plant_harvest_dict[plant]['plant_needed_pass_seasonal'].append(upick_plant.est_harvest_quantity * (num_pass_picks_in_season * plant_purchase_percent))
            else:
                plant_harvest_dict[plant]['plant_needed_ticket_seasonal'].append(upick_plant.est_harvest_quantity * (num_ticket_picks_in_season*plant_purchase_percent) / average_yield)  # plant needed ticket seasonal
                plant_harvest_dict[plant]['plant_needed_pass_seasonal'].append(upick_plant.est_harvest_quantity * (num_pass_picks_in_season*plant_purchase_percent) / average_yield)  # plant needed pass seasonal

        # Calculate total demand for each plant
        plant_demand_list = [
            {
                'plant': plant,  # Fetch the plant object
                'plants_needed_season': sum(data['plant_needed_ticket_seasonal']) + sum(data['plant_needed_pass_seasonal']),
                'plant_needed_ticket_seasonal': sum(data['plant_needed_ticket_seasonal']),
                'plant_needed_pass_seasonal': sum(data['plant_needed_pass_seasonal']),
                'ticket_plants_needed_seasonal': sum(data['plant_needed_ticket_seasonal']) / plant.estimated_yield_per_week_low,
                'harvest_pass_demand_week': sum(data['harvest_pass_demand_week']),
                'harvest_ticket_demand_week': sum(data['harvest_ticket_demand_week']),
                'pass_demand_week': sum(data['harvest_pass_demand_week']),
                'plants_needed_low': (sum(data['harvest_ticket_demand_week']) + sum(data['harvest_pass_demand_week'])) / plant.estimated_yield_per_week_low,
                'plants_needed_high': (sum(data['harvest_ticket_demand_week']) + sum(data['harvest_pass_demand_week'])) / plant.estimated_yield_per_week_high,
                'total_demand_buffer': ((sum(data['plant_needed_ticket_seasonal']) + sum(data['plant_needed_pass_seasonal'])) * (upick_configuration.percent_buffer_plants/100))
            } for plant, data in plant_harvest_dict.items()
        ]
        plant_demand_list = sorted(plant_demand_list, key=lambda x: x['plant'].name)
        
        # Prepare context for the template
        context = {
            'num_pass_picks_in_season': num_pass_picks_in_season,
            'num_ticket_picks_in_season': num_ticket_picks_in_season,
            'num_weekly_picks': num_ticket_picks_in_week,
            'configuration': upick_configuration, 
            'plant_demand_list': plant_demand_list,
            'num_weeks_in_season': num_weeks_in_season,
            'page_app': 'produceplanner',
            'page_name': 'upick_plant_estimate',
            'page_action': 'pdf',
            'report_date': datetime.now().strftime('%m/%d/%Y')
        }
        
        # Render the HTML template
        html_string = render_to_string('produceplanner/upick_plant_estimate_pdf.html', context)
        
        # Create a temporary file to store the PDF
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as output:
            # Generate PDF using WeasyPrint
            HTML(string=html_string).write_pdf(output)
        
        # Create the HTTP response with PDF headers
        with open(output.name, 'rb') as f:
            response = HttpResponse(f.read(), content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="{upick_configuration.name}_plant_estimates_{datetime.now().strftime("%m%d%Y")}.pdf"'
        
        return response

# function to calculate estimated plants needed
class CalculateEstimatedPlantsView(LoginRequiredMixin, DetailView):
    def get(self, request, *args, **kwargs):
        upick_configuration = get_object_or_404(UpickPlannerParent, id=kwargs['config_id'], group__in=request.user.groups.all())

        num_weeks_in_season = (upick_configuration.produce_plan_overview.overall_end_date - upick_configuration.produce_plan_overview.overall_start_date).days // 7
        
        num_ticket_picks_in_week = 0
        for pick in upick_configuration.pick_days.all():
            num_ticket_picks_in_week += pick.num_picks
        
        num_ticket_picks_in_season = num_ticket_picks_in_week * num_weeks_in_season

        plant_harvest_demand = UpickEstPlantHarvestPerPick.objects.filter(upick_configuration=upick_configuration)

        num_pass_picks_in_season = 0
        for pass_ in upick_configuration.season_passes.all():
            pass_zero = pass_.quantity_available * pass_.percent_passes_used_zero / 100
            pass_once = pass_.quantity_available * pass_.percent_passes_used_once / 100
            pass_twice = pass_.quantity_available * pass_.percent_passes_used_twice / 100
            pass_three_or_more = pass_.quantity_available * pass_.percent_passes_used_three_or_more_times / 100
            num_pass_picks_in_season += (pass_once) + \
                                    (pass_twice * 2) + \
                                    (pass_three_or_more * pass_.average_num_picks_per_pass)
        num_pass_picks_in_week = num_pass_picks_in_season / num_weeks_in_season
        num_picks_in_week = num_pass_picks_in_week + num_ticket_picks_in_week
        num_picks_in_season = num_ticket_picks_in_season + num_pass_picks_in_season

        # Initialize a dictionary with empty lists for each unit
        plant_harvest_dict = {upick_plant.plant: {'harvest_ticket_demand_week':[], 'harvest_pass_demand_week':[], 'plant_needed_ticket_seasonal':[], 'plant_needed_pass_seasonal':[]} for upick_plant in plant_harvest_demand}

        for upick_plant in plant_harvest_demand:
            plant = upick_plant.plant
            plant_purchase_percent = upick_plant.percent_ticket_purchase/100
            plant_harvest_dict[plant]['harvest_ticket_demand_week'].append(upick_plant.est_harvest_quantity * num_ticket_picks_in_week * plant_purchase_percent)
            plant_harvest_dict[plant]['harvest_pass_demand_week'].append(upick_plant.est_harvest_quantity * num_pass_picks_in_week * plant_purchase_percent)

            average_yield = (plant.estimated_yield_per_week_low + plant.estimated_yield_per_week_high) / 2
            if plant.estimated_yield_per_week_high == 1:
                plant_harvest_dict[plant]['plant_needed_ticket_seasonal'].append(upick_plant.est_harvest_quantity * (num_ticket_picks_in_season * plant_purchase_percent))
                plant_harvest_dict[plant]['plant_needed_pass_seasonal'].append(upick_plant.est_harvest_quantity * (num_pass_picks_in_season * plant_purchase_percent))
            else:
                plant_harvest_dict[plant]['plant_needed_ticket_seasonal'].append(upick_plant.est_harvest_quantity * (num_ticket_picks_in_season*plant_purchase_percent) / average_yield)  # plant needed ticket seasonal
                plant_harvest_dict[plant]['plant_needed_pass_seasonal'].append(upick_plant.est_harvest_quantity * (num_pass_picks_in_season*plant_purchase_percent) / average_yield)  # plant needed pass seasonal

        # Calculate total demand for each plant
        plant_demand_list = [
            {
                'plant': plant,  # Fetch the plant object
                'plants_needed_season': sum(data['plant_needed_ticket_seasonal']) + sum(data['plant_needed_pass_seasonal']),
                'plant_needed_ticket_seasonal': sum(data['plant_needed_ticket_seasonal']),
                'plant_needed_pass_seasonal': sum(data['plant_needed_pass_seasonal']),
                'ticket_plants_needed_seasonal': sum(data['plant_needed_ticket_seasonal']) / plant.estimated_yield_per_week_low,
                'harvest_pass_demand_week': sum(data['harvest_pass_demand_week']),
                'harvest_ticket_demand_week': sum(data['harvest_ticket_demand_week']),
                'pass_demand_week': sum(data['harvest_pass_demand_week']),
                'plants_needed_low': (sum(data['harvest_ticket_demand_week']) + sum(data['harvest_pass_demand_week'])) / plant.estimated_yield_per_week_low,
                'plants_needed_high': (sum(data['harvest_ticket_demand_week']) + sum(data['harvest_pass_demand_week'])) / plant.estimated_yield_per_week_high,
                'total_demand_buffer': ((sum(data['plant_needed_ticket_seasonal']) + sum(data['plant_needed_pass_seasonal'])) * (upick_configuration.percent_buffer_plants/100))
            } for plant, data in plant_harvest_dict.items()
        ]
        plant_demand_list = sorted(plant_demand_list, key=lambda x: (x['plant'].seed_type, 
                                                                    x['plant'].name))

        context = {
                'num_pass_picks_in_season': num_pass_picks_in_season,
                'num_ticket_picks_in_season': num_ticket_picks_in_season,
                'num_weekly_picks': num_ticket_picks_in_week,
                'configuration': upick_configuration, 
                'plant_demand_list': plant_demand_list,
                'num_weeks_in_season': num_weeks_in_season
            }
        return render(request, 'produceplanner/upick_plant_estimate_detail.html', context)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'produceplanner'
        context['page_name'] = 'calculate_estimated_plants'
        context['page_action'] = 'calculate'
        return context