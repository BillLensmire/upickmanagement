from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from datetime import timedelta

from .models import Reminder, RepeatOptions
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import login_required
from apps.foliars.models import FoliarDrenchSchedule
from apps.schedule.models import TodoTask, PlantingSchedule, SoilAmendmentSchedule
from django.db import models
from .notification_service import NotificationService
from .calendar_service import ICSParser

class ReminderListView(LoginRequiredMixin, ListView):
    model = Reminder
    template_name = 'reminders/reminder_list.html'
    context_object_name = 'reminders'

    def get_queryset(self):
        # Get reminders owned by the user or shared with the user's groups
        user_groups = self.request.user.groups.all()
        return Reminder.objects.filter(
            Q(owner=self.request.user) | Q(group__in=user_groups)
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        reminders = context['object_list']
        
        # Group reminders by date
        reminders_by_today = {}
        reminders_by_tomorrow = {}
        reminders_by_future_date = {}
        reminders_completed = {}
        reminders_past_due = {}
        
        # Get the current date in the local timezone (America/Chicago)
        # timezone.now() returns UTC, so we need to convert it to the local timezone
        local_now = timezone.localtime(timezone.now())
        today = local_now.date()
        tomorrow = today + timedelta(days=1)
        
        date_str_fmt = '%a %b %-d, %Y'
        date_str_fmt_parse = '%a %b %d, %Y'
        tomorrow_str = tomorrow.strftime(date_str_fmt)

        # past due PlantingSchedules from ProducePlanOverview that have show_reminders set to True
        #   PlantingSchedules that are PLANNED and have an inside_planting_date less than today
        planting_schedules_processing_list = PlantingSchedule.objects.filter(
            produce_plan__show_reminders=True,
            status='PLANNED',
            inside_planting_date__lt=today,
            group__in=self.request.user.groups.all()
        ).order_by('inside_planting_date')
        for planting_schedule in planting_schedules_processing_list:
            if planting_schedule.inside_planting_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = planting_schedule.inside_planting_date.strftime(date_str_fmt)
            if date_str not in reminders_past_due:
                reminders_past_due[date_str] = []
            reminders_past_due[date_str].append(planting_schedule)
        
        #   PlantingSchedules that are PLANTED and have an outside_planting_date less than today
        planting_schedules_processing_list = PlantingSchedule.objects.filter(
            produce_plan__show_reminders=True,
            outside_planting_date__lt=today,
            status__in=['PLANNED', 'PLANTED', 'PLANTED_INSIDE'],
            group__in=self.request.user.groups.all()
        ).order_by('outside_planting_date')
        for planting_schedule in planting_schedules_processing_list:
            if planting_schedule.outside_planting_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = planting_schedule.outside_planting_date.strftime(date_str_fmt)
            if date_str not in reminders_past_due:
                reminders_past_due[date_str] = []
            reminders_past_due[date_str].append(planting_schedule)
        
        #   PlantingSchedules that are PLANTED_OUTSIDE and have a harvest_date less than today
        planting_schedules_processing_list = PlantingSchedule.objects.filter(
            produce_plan__show_reminders=True,
            harvest_date__lt=today,
            status='PLANTED_OUTSIDE',
            group__in=self.request.user.groups.all()
        ).order_by('harvest_date')
        for planting_schedule in planting_schedules_processing_list:
            if planting_schedule.harvest_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = planting_schedule.harvest_date.strftime(date_str_fmt)
            if date_str not in reminders_past_due:
                reminders_past_due[date_str] = []
            reminders_past_due[date_str].append(planting_schedule)
        
        # past SoilAmendmentSchedule tasks
        # Note: apply_date is a method, not a field, so we must filter in Python
        amendment_schedules_all = SoilAmendmentSchedule.objects.filter(
            schedule_type='CALCULATED_DATE',
            plant_schedule__group__in=self.request.user.groups.all(),
            applied=False
        ).select_related('plant_schedule')
        
        # Filter and sort by apply_date in Python
        amendment_schedules = []
        for amendment_sched in amendment_schedules_all:
            apply_date = amendment_sched.apply_date()
            if apply_date and apply_date < today:
                amendment_schedules.append(amendment_sched)
        
        # Sort by apply_date
        amendment_schedules.sort(key=lambda x: x.apply_date() or today)
        
        for amendment_sched in amendment_schedules:
            apply_date = amendment_sched.apply_date()
            if apply_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = apply_date.strftime(date_str_fmt)
            if date_str not in reminders_past_due:
                reminders_past_due[date_str] = []
            reminders_past_due[date_str].append(amendment_sched)


        # past todo tasks
        todo_tasks_processing_list = TodoTask.objects.filter(
            due_date__lt=today,
            status__in=['TODO', 'IN_PROGRESS'],
            group__in=self.request.user.groups.all()
        ).order_by('due_date')
        for todo_task in todo_tasks_processing_list:
            if todo_task.due_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = todo_task.due_date.strftime(date_str_fmt)
            if date_str not in reminders_past_due:
                reminders_past_due[date_str] = []
            reminders_past_due[date_str].append(todo_task)

        # past due Foliar Drench
        foliar_drench_reminders_processing_list = FoliarDrenchSchedule.objects.filter(
            scheduled_date__lt=today,
            actual_date__isnull=True,
            group__in=self.request.user.groups.all()
        ).order_by('scheduled_date')
        for foliar_drench_schedule in foliar_drench_reminders_processing_list:
            if foliar_drench_schedule.scheduled_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = foliar_drench_schedule.scheduled_date.strftime(date_str_fmt)
            if date_str not in reminders_past_due:
                reminders_past_due[date_str] = []
            reminders_past_due[date_str].append(foliar_drench_schedule)

        # removed: past due foliar drench house plant

        # past due reminders
        reminders_processing_list = Reminder.objects.filter(
            due_date__lt=today,
            completed=False,
            group__in=self.request.user.groups.all()
        ).order_by('due_date', 'due_time', 'priority', '-created_at')

        for reminder in reminders_processing_list:
            if reminder.due_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = reminder.due_date.strftime(date_str_fmt)
            if date_str not in reminders_past_due:
                reminders_past_due[date_str] = []
            reminders_past_due[date_str].append(reminder)

        # today PlantingSchedules from ProducePlanOverview that have show_reminders set to True
        #   PlantingSchedules that are PLANNED and have an inside_planting_date equal to today
        planting_schedules_processing_list = PlantingSchedule.objects.filter(
            produce_plan__show_reminders=True,
            inside_planting_date=today,
            status='PLANNED',
            group__in=self.request.user.groups.all()
        ).order_by('inside_planting_date')
        for planting_schedule in planting_schedules_processing_list:
            if planting_schedule.inside_planting_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = planting_schedule.inside_planting_date.strftime(date_str_fmt)
            if date_str not in reminders_by_today:
                reminders_by_today[date_str] = []
            reminders_by_today[date_str].append(planting_schedule)


        #   PlantingSchedules that are PLANTED and have an outside_planting_date equal to today
        planting_schedules_processing_list = PlantingSchedule.objects.filter(
            produce_plan__show_reminders=True,
            outside_planting_date=today,
            status__in=['PLANNED', 'PLANTED', 'PLANTED_INSIDE'],
            group__in=self.request.user.groups.all()
        ).order_by('outside_planting_date')
        for planting_schedule in planting_schedules_processing_list:
            if planting_schedule.outside_planting_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = planting_schedule.outside_planting_date.strftime(date_str_fmt)
            if date_str not in reminders_by_today:
                reminders_by_today[date_str] = []
            reminders_by_today[date_str].append(planting_schedule)


        #   PlantingSchedules that are PLANTED_OUTSIDE and have a harvest_date equal to today
        planting_schedules_processing_list = PlantingSchedule.objects.filter(
            produce_plan__show_reminders=True,
            harvest_date=today,
            status='PLANTED_OUTSIDE',
            group__in=self.request.user.groups.all()
        ).order_by('harvest_date')
        for planting_schedule in planting_schedules_processing_list:
            if planting_schedule.harvest_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = planting_schedule.harvest_date.strftime(date_str_fmt)
            if date_str not in reminders_by_today:
                reminders_by_today[date_str] = []
            reminders_by_today[date_str].append(planting_schedule)
        
        # SoilAmendmentSchedule tasks that are due today
        # Note: apply_date is a method, not a field, so we must filter in Python
        amendment_schedules_all = SoilAmendmentSchedule.objects.filter(
            schedule_type='CALCULATED_DATE',
            plant_schedule__group__in=self.request.user.groups.all(),
            applied=False
        ).select_related('plant_schedule')
        
        # Filter and sort by apply_date in Python
        amendment_schedules = []
        for amendment_sched in amendment_schedules_all:
            apply_date = amendment_sched.apply_date()
            if apply_date and apply_date == today:
                amendment_schedules.append(amendment_sched)
        
        # Sort by apply_date
        amendment_schedules.sort(key=lambda x: x.apply_date() or today)
        
        for amendment_sched in amendment_schedules:
            apply_date = amendment_sched.apply_date()
            if apply_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = apply_date.strftime(date_str_fmt)
            if date_str not in reminders_by_today:
                reminders_by_today[date_str] = []
            reminders_by_today[date_str].append(amendment_sched)


        # todo task by today
        todo_tasks_processing_list = TodoTask.objects.filter(
            due_date=today,
            status__in=['TODO', 'IN_PROGRESS'],
            group__in=self.request.user.groups.all()
        ).order_by('due_date')
        for todo_task in todo_tasks_processing_list:
            if todo_task.due_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = todo_task.due_date.strftime(date_str_fmt)
            if date_str not in reminders_by_today:
                reminders_by_today[date_str] = []
            reminders_by_today[date_str].append(todo_task)

        # foliar Drench by today
        foliar_drench_reminders_processing_list = FoliarDrenchSchedule.objects.filter(
            scheduled_date=today,
            actual_date__isnull=True,
            group__in=self.request.user.groups.all()
        ).order_by('scheduled_date')
        for foliar_drench_schedule in foliar_drench_reminders_processing_list:
            if foliar_drench_schedule.scheduled_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = foliar_drench_schedule.scheduled_date.strftime(date_str_fmt)
            if date_str not in reminders_by_today:
                reminders_by_today[date_str] = []
            reminders_by_today[date_str].append(foliar_drench_schedule)

        # removed: foliar Drench house plant by today

        #reminders by today
        reminders_processing_list = Reminder.objects.filter(
            due_date=today,
            completed=False,
            group__in=self.request.user.groups.all()
        ).order_by('due_time', 'priority', '-created_at')
        for reminder in reminders_processing_list:
            if reminder.due_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = reminder.due_date.strftime(date_str_fmt)
            if date_str not in reminders_by_today:
                reminders_by_today[date_str] = []
            reminders_by_today[date_str].append(reminder)

        # todo task by future date
        todo_tasks_processing_list = TodoTask.objects.filter(
            models.Q(due_date__gt=today) | models.Q(due_date__isnull=True),
            status__in=['TODO', 'IN_PROGRESS'],
            group__in=self.request.user.groups.all()
        ).order_by('due_date')
        for todo_task in todo_tasks_processing_list:
            if todo_task.due_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = todo_task.due_date.strftime(date_str_fmt)
            if date_str not in reminders_by_future_date:
                reminders_by_future_date[date_str] = []
            reminders_by_future_date[date_str].append(todo_task)



        # today PlantingSchedules from ProducePlanOverview that have show_reminders set to True
        #   PlantingSchedules that are PLANNED and have an inside_planting_date in the future
        planting_schedules_processing_list = PlantingSchedule.objects.filter(
            produce_plan__show_reminders=True,
            inside_planting_date__gt=today,
            status='PLANNED',
            group__in=self.request.user.groups.all()
        ).order_by('inside_planting_date')
        for planting_schedule in planting_schedules_processing_list:
            if planting_schedule.inside_planting_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = planting_schedule.inside_planting_date.strftime(date_str_fmt)
            if date_str not in reminders_by_future_date:
                reminders_by_future_date[date_str] = []
            reminders_by_future_date[date_str].append(planting_schedule)

        
        #   PlantingSchedules that are PLANTED and have an outside_planting_date in the future
        planting_schedules_processing_list = PlantingSchedule.objects.filter(
            produce_plan__show_reminders=True,
            outside_planting_date__gt=today,
            status__in=['PLANNED', 'PLANTED', 'PLANTED_INSIDE'],
            group__in=self.request.user.groups.all()
        ).order_by('outside_planting_date')
        for planting_schedule in planting_schedules_processing_list:
            if planting_schedule.outside_planting_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = planting_schedule.outside_planting_date.strftime(date_str_fmt)
            if date_str not in reminders_by_future_date:
                reminders_by_future_date[date_str] = []
            reminders_by_future_date[date_str].append(planting_schedule)


        #   PlantingSchedules that are PLANTED_OUTSIDE and have an harvest_date in the future
        planting_schedules_processing_list = PlantingSchedule.objects.filter(
            produce_plan__show_reminders=True,
            harvest_date__gt=today,
            status='PLANTED_OUTSIDE',
            group__in=self.request.user.groups.all()
        ).order_by('harvest_date')
        for planting_schedule in planting_schedules_processing_list:
            if planting_schedule.harvest_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = planting_schedule.harvest_date.strftime(date_str_fmt)
            if date_str not in reminders_by_future_date:
                reminders_by_future_date[date_str] = []
            reminders_by_future_date[date_str].append(planting_schedule)


        
        # SoilAmendmentSchedule tasks that are future
        # Note: apply_date is a method, not a field, so we must filter in Python
        amendment_schedules_all = SoilAmendmentSchedule.objects.filter(
            schedule_type='CALCULATED_DATE',
            plant_schedule__group__in=self.request.user.groups.all(),
            applied=False
        ).select_related('plant_schedule')
        
        # Filter and sort by apply_date in Python
        amendment_schedules = []
        for amendment_sched in amendment_schedules_all:
            apply_date = amendment_sched.apply_date()
            if apply_date and apply_date > today:
                amendment_schedules.append(amendment_sched)
        
        # Sort by apply_date
        amendment_schedules.sort(key=lambda x: x.apply_date() or today)
        
        for amendment_sched in amendment_schedules:
            apply_date = amendment_sched.apply_date()
            if apply_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = apply_date.strftime(date_str_fmt)
            if date_str not in reminders_by_future_date:
                reminders_by_future_date[date_str] = []
            reminders_by_future_date[date_str].append(amendment_sched)


        # foliar Drench by future date
        foliar_drench_reminders_processing_list = FoliarDrenchSchedule.objects.filter(
            scheduled_date__gt=today,
            actual_date__isnull=True,
            group__in=self.request.user.groups.all()
        ).order_by('scheduled_date')
        for foliar_drench_schedule in foliar_drench_reminders_processing_list:
            if foliar_drench_schedule.scheduled_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = foliar_drench_schedule.scheduled_date.strftime(date_str_fmt)
            if date_str not in reminders_by_future_date:
                reminders_by_future_date[date_str] = []
            reminders_by_future_date[date_str].append(foliar_drench_schedule)

        # removed: foliar Drench house plant by future date

        #reminders by future date
        reminders_processing_list = Reminder.objects.filter(
            due_date__gt=today,
            completed=False,
            group__in=self.request.user.groups.all()
        ).order_by('due_date', 'due_time', 'priority', '-created_at')
        for reminder in reminders_processing_list:
            if reminder.due_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = reminder.due_date.strftime(date_str_fmt)
            if date_str not in reminders_by_future_date:
                reminders_by_future_date[date_str] = []
            reminders_by_future_date[date_str].append(reminder)
        
        # Add empty days for the next two weeks (today through today+13)
        for day_offset in range(14):
            date_obj = today + timedelta(days=day_offset)
            date_str = date_obj.strftime(date_str_fmt)
            if day_offset == 0:
                if date_str not in reminders_by_today:
                    reminders_by_today[date_str] = []
            elif day_offset == 1:
                if date_str not in reminders_by_tomorrow:
                    reminders_by_tomorrow[date_str] = []
            else:
                if date_str not in reminders_by_future_date:
                    reminders_by_future_date[date_str] = []

        date_threshold = today - timedelta(days=90)
        # todo task completed
        todo_tasks_completed_processing_list = TodoTask.objects.filter(
            status__in=['COMPLETED', 'CANCELLED'],
            group__in=self.request.user.groups.all()
        ).order_by('due_date')
        for todo_task in todo_tasks_completed_processing_list:
            # add name of day to date_str
            date_str = todo_task.due_date.strftime(date_str_fmt) if todo_task.due_date else 'No Date'
            if date_str not in reminders_completed:
                reminders_completed[date_str] = []
            reminders_completed[date_str].append(todo_task)
        
        # foliar drench completed
        foliar_drench_completed_processing_list = FoliarDrenchSchedule.objects.filter(
            actual_date__isnull=False,
            actual_date__gte=date_threshold,
            group__in=self.request.user.groups.all()
        ).order_by('scheduled_date')
        for foliar_drench_schedule in foliar_drench_completed_processing_list:
            # add name of day to date_str
            date_str = foliar_drench_schedule.scheduled_date.strftime(date_str_fmt)
            if date_str not in reminders_completed:
                reminders_completed[date_str] = []
            reminders_completed[date_str].append(foliar_drench_schedule)

        # removed: foliar drench house plant completed

        # completed reminders
        # display only reminders that are completed less than 60 days ago
        reminders_processing_list = Reminder.objects.filter(
            completed=True,
            updated_at__gte=date_threshold
        ).order_by('due_date', 'due_time', 'priority', '-created_at')
        for reminder in reminders_processing_list:
            if reminder.due_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = reminder.due_date.strftime(date_str_fmt)
            if date_str not in reminders_completed:
                reminders_completed[date_str] = []
            reminders_completed[date_str].append(reminder)
        
        # sort reminders by due date chronologically for all reminder dictionaries
        # Import datetime and logging at the top of the function
        from datetime import datetime
        import logging
        logger = logging.getLogger(__name__)
        
        # Helper function to create date mapping for chronological sorting
        def create_date_mapping(date_dict):
            date_mapping = {}
            for date_str in date_dict.keys():
                if date_str == 'No Date':
                    # Put 'No Date' at the end
                    date_mapping[date_str] = datetime.max
                else:
                    try:
                        # Parse the date string back to a datetime object
                        date_mapping[date_str] = datetime.strptime(date_str, date_str_fmt_parse)
                    except ValueError as e:
                        # Log the error and fallback if parsing fails
                        logger.warning(
                            f"Date parsing failed for '{date_str}' with format '{date_str_fmt_parse}': {e}"
                        )
                        date_mapping[date_str] = datetime.max
            return date_mapping
        
        # Move tomorrow's items from future to tomorrow
        if tomorrow_str in reminders_by_future_date:
            reminders_by_tomorrow[tomorrow_str] = reminders_by_future_date.pop(tomorrow_str)
        
        # Apply chronological sorting to all reminder dictionaries
        past_due_mapping = create_date_mapping(reminders_past_due)
        today_mapping = create_date_mapping(reminders_by_today)
        tomorrow_mapping = create_date_mapping(reminders_by_tomorrow)
        future_mapping = create_date_mapping(reminders_by_future_date)
        completed_mapping = create_date_mapping(reminders_completed)
        
        # Sort by the actual date objects
        sorted_reminders_past_due = dict(sorted(reminders_past_due.items(), 
                                           key=lambda x: past_due_mapping[x[0]]))
        sorted_reminders_by_today = dict(sorted(reminders_by_today.items(), 
                                          key=lambda x: today_mapping[x[0]]))
        sorted_reminders_by_tomorrow = dict(sorted(reminders_by_tomorrow.items(), 
                                          key=lambda x: tomorrow_mapping[x[0]]))
        sorted_reminders_by_future_date = dict(sorted(reminders_by_future_date.items(), 
                                             key=lambda x: future_mapping[x[0]]))
        sorted_reminders_completed = dict(sorted(reminders_completed.items(), 
                                         key=lambda x: completed_mapping[x[0]]))
        
        context['reminders_past_due'] = sorted_reminders_past_due
        context['reminders_by_today'] = sorted_reminders_by_today
        context['reminders_by_tomorrow'] = sorted_reminders_by_tomorrow
        context['reminders_by_future_date'] = sorted_reminders_by_future_date
        context['reminders_completed'] = sorted_reminders_completed
        context['groups'] = self.request.user.groups.all()
        return context


class RemindersByGroupView(LoginRequiredMixin, ListView):
    model = Reminder
    template_name = 'reminders/reminders_by_group.html'
    context_object_name = 'reminders'

    def get_queryset(self):
        group_id = self.kwargs.get('group_id')
        self.group = get_object_or_404(Group, id=group_id)
        # Ensure user is a member of this group
        if not self.request.user.groups.filter(id=group_id).exists():
            return Reminder.objects.none()
        return Reminder.objects.filter(group=self.group).order_by(
            'completed', 'due_date', 'due_time', 'priority', '-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['group'] = self.group
        context['today'] = timezone.localtime(timezone.now()).date()
        return context


class TodayRemindersView(LoginRequiredMixin, ListView):
    model = Reminder
    template_name = 'reminders/today_reminders.html'
    context_object_name = 'reminders'

    def get_queryset(self):
        today = timezone.localtime(timezone.now()).date()
        user_groups = self.request.user.groups.all()
        return Reminder.objects.filter(
            (Q(owner=self.request.user) | Q(group__in=user_groups)),
            due_date=today
        ).order_by('completed', 'due_time', 'priority', '-created_at')

    def get_context_data(self, **kwargs):
        reminders_by_today = {}
        today = timezone.localtime(timezone.now()).date()
        #reminders by today
        reminders_processing_list = self.get_queryset().filter(
            due_date=today,
            completed=False
        ).order_by('due_time', 'priority', '-created_at')
        for reminder in reminders_processing_list:
            if reminder.due_date is None:
                date_str = 'No Date'
            else:
                # add name of day to date_str
                date_str = reminder.due_date.strftime('%m/%d/%Y %A')
            if date_str not in reminders_by_today:
                reminders_by_today[date_str] = []
            reminders_by_today[date_str].append(reminder)
        context = super().get_context_data(**kwargs)
        context['today'] = today
        context['reminders_by_today'] = reminders_by_today
        return context


class ScheduledRemindersView(LoginRequiredMixin, ListView):
    model = Reminder
    template_name = 'reminders/scheduled_reminders.html'
    context_object_name = 'reminders'

    def get_queryset(self):
        user_groups = self.request.user.groups.all()
        return Reminder.objects.filter(
            (Q(owner=self.request.user) | Q(group__in=user_groups)),
            due_date__isnull=False
        ).order_by('completed', 'due_date', 'due_time', 'priority', '-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['today'] = timezone.localtime(timezone.now()).date()
        return context


class ReminderDetailView(LoginRequiredMixin, DetailView):
    model = Reminder
    template_name = 'reminders/reminder_detail.html'
    context_object_name = 'reminder'

    def get_queryset(self):
        user_groups = self.request.user.groups.all()
        return Reminder.objects.filter(
            Q(owner=self.request.user) | Q(group__in=user_groups)
        )


class ReminderCreateView(LoginRequiredMixin, CreateView):
    model = Reminder
    template_name = 'reminders/reminder_form.html'
    fields = ['title', 'notes', 'due_date', 'due_time', 'priority', 'repeat', 'group', 'description', 'location_url', 'notify_2_hours_before', 'notify_1_hour_before', 'notify_15_minutes_before']
    success_url = reverse_lazy('reminders:reminder_list')

    def form_valid(self, form):
        # make sure a due_date is set
        if not form.cleaned_data['due_date']:
            messages.error(self.request, 'A due date is required for a reminder.')
            return super().form_invalid(form)
        # make sure a title is set
        if not form.cleaned_data['title']:
            messages.error(self.request, 'A title is required for a reminder.')
            return super().form_invalid(form)
        
        form.instance.owner = self.request.user
        form.instance.group = self.request.user.groups.first()
        
        # Save the form first
        response = super().form_valid(form)
        
        # Create notifications for the reminder
        try:
            notifications = NotificationService.create_notifications_for_reminder(form.instance)
            if notifications:
                messages.success(self.request, f'Reminder created successfully with {len(notifications)} notification(s) scheduled!')
            else:
                messages.success(self.request, 'Reminder created successfully!')
        except Exception as e:
            messages.warning(self.request, f'Reminder created but failed to schedule notifications: {str(e)}')
        
        return response

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # Limit group choices to groups the user belongs to
        form.fields['group'].queryset = self.request.user.groups.all()
        return form


class ReminderUpdateView(LoginRequiredMixin, UpdateView):
    model = Reminder
    template_name = 'reminders/reminder_form.html'
    fields = ['title', 'notes', 'due_date', 'due_time', 'priority', 'repeat', 'group', 'completed', 'description', 'location_url', 'notify_2_hours_before', 'notify_1_hour_before', 'notify_15_minutes_before']

    def get_queryset(self):
        # Allow editing reminders owned by the user or shared with the user's groups
        user_groups = self.request.user.groups.all()
        return Reminder.objects.filter(
            Q(owner=self.request.user) | Q(group__in=user_groups)
        )

    def get_success_url(self):
        return reverse_lazy('reminders:reminder_list')

    def form_valid(self, form):
        # make sure a due_date is set
        if not form.cleaned_data['due_date']:
            messages.error(self.request, 'A due date is required for a reminder.')
            return super().form_invalid(form)
        # make sure a title is set
        if not form.cleaned_data['title']:
            messages.error(self.request, 'A title is required for a reminder.')
            return super().form_invalid(form)
        
        form.instance.group = self.request.user.groups.first()
        
        # Save the form first
        response = super().form_valid(form)
        
        # Update notifications for the reminder
        try:
            notifications = NotificationService.create_notifications_for_reminder(form.instance)
            if notifications:
                messages.success(self.request, f'Reminder updated successfully with {len(notifications)} notification(s) scheduled!')
            else:
                messages.success(self.request, 'Reminder updated successfully!')
        except Exception as e:
            messages.warning(self.request, f'Reminder updated but failed to schedule notifications: {str(e)}')
        
        return response

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # Limit group choices to groups the user belongs to
        form.fields['group'].queryset = self.request.user.groups.all()
        return form


class ReminderDeleteView(LoginRequiredMixin, DeleteView):
    model = Reminder
    template_name = 'reminders/reminder_confirm_delete.html'
    success_url = reverse_lazy('reminders:reminder_list')

    def get_queryset(self):
        # Allow deleting reminders owned by the user or shared with the user's groups
        user_groups = self.request.user.groups.all()
        return Reminder.objects.filter(
            Q(owner=self.request.user) | Q(group__in=user_groups)
        )

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Reminder deleted successfully!')
        return super().delete(request, *args, **kwargs)


from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect
from django.shortcuts import redirect

@require_POST
@login_required
def toggle_reminder_completion(request, pk):
    repeat_option = None
    reminder = None
    try:
        class_type = (
            request.GET.get('class_type')
            or request.POST.get('class_type')
            or 'reminders'
        )
        if class_type == 'reminders':
            reminder = Reminder.objects.get(pk=pk)
            reminder.completed = not reminder.completed
            repeat_option = reminder.repeat
            reminder.repeat = RepeatOptions.NONE # turn off so if the user unchecks, it will not create another repeating series...
        elif class_type == 'foliar1':
            reminder = FoliarDrenchSchedule.objects.get(pk=pk)
            repeat_option = reminder.repeat
            if not reminder.actual_date:
                reminder.actual_date = timezone.localtime(timezone.now()).date()
                reminder.repeat = RepeatOptions.NONE # turn off so if the user unchecks, it will not create another repeating series...
            else:
                reminder.actual_date = None
                reminder.repeat = RepeatOptions.NONE # turn off so if the user unchecks, it will not create another repeating series...
        # removed: class_type foliar2 (house plant foliar drench)
        elif class_type == 'todotask':
            reminder = TodoTask.objects.get(pk=pk)
            if reminder.status in ["TODO", "IN_PROGRESS"]:
                reminder.status = 'COMPLETED'
            else:
                reminder.status = 'TODO'
            repeat_option = RepeatOptions.NONE
        elif class_type == 'plantingschedule':
            reminder = PlantingSchedule.objects.get(pk=pk)
            if reminder.status == 'PLANNED' and reminder.variety.variety_planting_method == 'DIRECT':
                reminder.status = 'PLANTED_OUTSIDE'
            elif reminder.status == 'PLANNED' and reminder.variety.variety_planting_method == 'TRANSPLANT':
                reminder.status = 'PLANTED'
            elif reminder.status == 'PLANTED':
                reminder.status = 'PLANTED_OUTSIDE'
            elif reminder.status == 'PLANTED_OUTSIDE':
                reminder.status = 'HARVESTED'
            repeat_option = RepeatOptions.NONE
        elif class_type == 'amendmentschedule':
            reminder = AmendmentSchedule.objects.get(pk=pk)
            reminder.applied = not reminder.applied
            repeat_option = reminder.repeat
            reminder.repeat = RepeatOptions.NONE # turn off so if the user unchecks, it will not create another repeating series...
        else:
            return JsonResponse({'success': False, 'error': 'Invalid class type'}, status=400)

        if reminder:
            reminder.save()

        if repeat_option != RepeatOptions.NONE:
            match repeat_option:
                case RepeatOptions.DAILY:
                    repeat_days = 1
                case RepeatOptions.EVERY_OTHER_DAY:
                    repeat_days = 2
                case RepeatOptions.EVERY_THIRD_DAY:
                    repeat_days = 3
                case RepeatOptions.EVERY_TENTH_DAY:
                    repeat_days = 10
                case RepeatOptions.WEEKLY:
                    repeat_days = 7
                case RepeatOptions.BI_WEEKLY:
                    repeat_days = 14
                case RepeatOptions.MONTHLY:
                    # find the same day in the next month
                    next_month = reminder.due_date.replace(day=1) + timedelta(days=31)
                    repeat_days = (next_month - reminder.due_date).days
                case RepeatOptions.YEARLY:
                    # find the same day in the next year
                    next_year = reminder.due_date.replace(year=reminder.due_date.year + 1)
                    repeat_days = (next_year - reminder.due_date).days
                case RepeatOptions.WEEKENDS:
                    # find the number of days until the next weekend    
                    today = reminder.due_date
                    next_weekend = today + timedelta(days=(5 - today.weekday()))
                    if next_weekend.weekday() >= 5:
                        next_weekend += timedelta(days=7 - next_weekend.weekday())
                    repeat_days = (next_weekend - today).days
                case RepeatOptions.WEEKDAYS:
                    # find the next day, unless it is a weekend day, then find the next monday
                    next_weekday = reminder.due_date + timedelta(days=1)
                    if next_weekday.weekday() >= 5:
                        next_weekday += timedelta(days=7 - next_weekday.weekday())
                    repeat_days = (next_weekday - reminder.due_date).days
                case RepeatOptions.FIRST_SUNDAY_OF_MONTH | RepeatOptions.FIRST_MONDAY_OF_MONTH | RepeatOptions.FIRST_TUESDAY_OF_MONTH | RepeatOptions.FIRST_WEDNESDAY_OF_MONTH | RepeatOptions.FIRST_THURSDAY_OF_MONTH | RepeatOptions.FIRST_FRIDAY_OF_MONTH | RepeatOptions.FIRST_SATURDAY_OF_MONTH | RepeatOptions.SECOND_SUNDAY_OF_MONTH | RepeatOptions.SECOND_MONDAY_OF_MONTH | RepeatOptions.SECOND_TUESDAY_OF_MONTH | RepeatOptions.SECOND_WEDNESDAY_OF_MONTH | RepeatOptions.SECOND_THURSDAY_OF_MONTH | RepeatOptions.SECOND_FRIDAY_OF_MONTH | RepeatOptions.SECOND_SATURDAY_OF_MONTH | RepeatOptions.THIRD_SUNDAY_OF_MONTH | RepeatOptions.THIRD_MONDAY_OF_MONTH | RepeatOptions.THIRD_TUESDAY_OF_MONTH | RepeatOptions.THIRD_WEDNESDAY_OF_MONTH | RepeatOptions.THIRD_THURSDAY_OF_MONTH | RepeatOptions.THIRD_FRIDAY_OF_MONTH | RepeatOptions.THIRD_SATURDAY_OF_MONTH | RepeatOptions.FOURTH_SUNDAY_OF_MONTH | RepeatOptions.FOURTH_MONDAY_OF_MONTH | RepeatOptions.FOURTH_TUESDAY_OF_MONTH | RepeatOptions.FOURTH_WEDNESDAY_OF_MONTH | RepeatOptions.FOURTH_THURSDAY_OF_MONTH | RepeatOptions.FOURTH_FRIDAY_OF_MONTH | RepeatOptions.FOURTH_SATURDAY_OF_MONTH:
                    # Parse the ordinal (FIRST, SECOND, etc.) and day of week (SUNDAY, MONDAY, etc.) from the repeat option
                    # Handle both formats: either the enum name or the actual string used in repeat field
                    if hasattr(reminder, 'repeat') and reminder.repeat:
                        repeat_parts = reminder.repeat.split('_')
                    else:
                        # If repeat doesn't exist or is empty, use the repeat_option name
                        repeat_option_name = RepeatOptions(repeat_option).name
                        repeat_parts = repeat_option_name.split('_')
                        
                    # Make sure we have enough parts before accessing them
                    if len(repeat_parts) >= 3 and repeat_parts[2].lower() == 'of' and len(repeat_parts) >= 4 and repeat_parts[3].lower() == 'month':
                        ordinal = repeat_parts[0].lower()
                        day_of_week = repeat_parts[1].lower()
                    else:
                        # Default to first Monday if parsing fails
                        ordinal = 'first'
                        day_of_week = 'monday'
                    
                    # Map day name to weekday number (0=Monday, 6=Sunday in Python's calendar)
                    day_to_num = {'monday': 0, 'tuesday': 1, 'wednesday': 2, 'thursday': 3, 'friday': 4, 'saturday': 5, 'sunday': 6}
                    target_weekday = day_to_num.get(day_of_week, 0)  # Default to Monday if not found
                    
                    # Map ordinal to week number (0-indexed)
                    ordinal_to_week = {'first': 0, 'second': 1, 'third': 2, 'fourth': 3}
                    target_week = ordinal_to_week[ordinal]
                    
                    # Get the first day of the next month
                    next_month_start = (reminder.due_date.replace(day=1) + timedelta(days=32)).replace(day=1)
                    
                    # Find the first occurrence of the target weekday in the next month
                    first_occurrence = next_month_start + timedelta(days=(target_weekday - next_month_start.weekday()) % 7)
                    
                    # Calculate the target date by adding weeks based on the ordinal
                    target_date = first_occurrence + timedelta(days=target_week * 7)
                    
                    # If target_date is in the following month, go back to the last occurrence in the correct month
                    if target_date.month != next_month_start.month:
                        target_date = target_date - timedelta(days=7)
                    
                    # Calculate the number of days to add to the current due date
                    repeat_days = (target_date - reminder.due_date).days

            if class_type == 'reminders':
                new_reminder = Reminder.objects.create(
                    owner=reminder.owner,
                    group=reminder.group,
                    title=reminder.title,
                    notes=reminder.notes,
                    due_date=reminder.due_date + timedelta(days=repeat_days),
                    due_time=reminder.due_time,
                    priority=reminder.priority,
                    notify_2_hours_before=reminder.notify_2_hours_before,
                    notify_1_hour_before=reminder.notify_1_hour_before,
                    notify_15_minutes_before=reminder.notify_15_minutes_before,
                    description=reminder.description,
                    location_url=reminder.location_url,
                    repeat=repeat_option,
                    completed=False
                )
                new_reminder.save()
            elif class_type == 'foliar1':
                new_foliar1 = FoliarDrenchSchedule.objects.create(
                    group=reminder.group,
                    year=reminder.year,
                    foliar_drench_crop=reminder.foliar_drench_crop,
                    foliar_drench_recipe=reminder.foliar_drench_recipe,
                    foliar_drench_applicator=reminder.foliar_drench_applicator,
                    water_required_for_application=reminder.water_required_for_application,
                    scheduled_date=reminder.scheduled_date + timedelta(days=repeat_days),
                    actual_date=None,
                    repeat=repeat_option
                )
                new_foliar1.save()
            # removed: class_type foliar2 creation

        return JsonResponse({'success': True})
    except Reminder.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Reminder not found'}, status=404)


@require_POST
@login_required
@csrf_protect
def quick_add_reminder(request):
    """Add a new reminder quickly from the reminder list page"""
    try:
        title = request.POST.get('title')
        due_date_str = request.POST.get('due_date')
        
        if not title or not due_date_str:
            return JsonResponse({'success': False, 'error': 'Title and due date are required'}, status=400)
        
        # Parse the date string from the format 'Day Mon D, YYYY' to a date object
        # Example: 'Thu May 2, 2025'
        from datetime import datetime
        try:
            due_date = datetime.strptime(due_date_str, '%a %b %d, %Y').date()
        except ValueError:
            return JsonResponse({'success': False, 'error': 'Invalid date format'}, status=400)
        
        # Create the reminder
        reminder = Reminder.objects.create(
            owner=request.user,
            title=title,
            due_date=due_date,
            priority=0,  # Default priority
            repeat=RepeatOptions.NONE,  # Default no repeat
            completed=False
        )
        
        # If the user belongs to any groups, assign the first one
        user_groups = request.user.groups.all()
        if user_groups.exists():
            reminder.group = user_groups.first()
            reminder.save()
        
        return JsonResponse({
            'success': True, 
            'reminder_id': reminder.id,
            'redirect': request.META.get('HTTP_REFERER', reverse_lazy('reminders:reminder_list'))
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_POST
@login_required
def move_reminder(request, pk):
    """Move a reminder to a different date via drag and drop"""
    try:
        class_type = request.POST.get('class_type', 'reminders')
        if class_type != 'reminders':
            return JsonResponse({'success': False, 'error': 'Only Reminder items can be moved'}, status=400)

        new_date_str = request.POST.get('new_date')
        if not new_date_str:
            return JsonResponse({'success': False, 'error': 'New date is required'}, status=400)

        if new_date_str == 'No Date':
            return JsonResponse({'success': False, 'error': 'Cannot move to No Date'}, status=400)

        user_groups = request.user.groups.all()
        reminder = Reminder.objects.filter(
            Q(owner=request.user) | Q(group__in=user_groups)
        ).get(pk=pk)

        from datetime import datetime
        try:
            new_date = datetime.strptime(new_date_str, '%a %b %d, %Y').date()
        except ValueError:
            return JsonResponse({'success': False, 'error': 'Invalid date format'}, status=400)

        reminder.due_date = new_date
        reminder.save()

        return JsonResponse({'success': True})
    except Reminder.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Reminder not found'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@login_required
def import_calendar_view(request):
    """
    Handle calendar file (.ics) uploads and import events as reminders
    """
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Only POST requests allowed'}, status=405)
    
    try:
        # Check if file was uploaded
        if 'calendar_file' not in request.FILES:
            return JsonResponse({'success': False, 'error': 'No calendar file provided'}, status=400)
        
        calendar_file = request.FILES['calendar_file']
        
        # Validate file extension
        if not calendar_file.name.lower().endswith('.ics'):
            return JsonResponse({'success': False, 'error': 'Please upload a valid .ics calendar file'}, status=400)
        
        # Validate file size (limit to 5MB)
        if calendar_file.size > 5 * 1024 * 1024:
            return JsonResponse({'success': False, 'error': 'File too large. Please upload files smaller than 5MB'}, status=400)
        
        # Read and decode file content
        try:
            content = calendar_file.read().decode('utf-8')
        except UnicodeDecodeError:
            try:
                content = calendar_file.read().decode('utf-8-sig')  # Try with BOM
            except UnicodeDecodeError:
                return JsonResponse({'success': False, 'error': 'Unable to read calendar file. Please ensure it is a valid text file.'}, status=400)
        
        # Parse the ICS file
        parser = ICSParser(content)
        events = parser.parse()
        
        if not events:
            return JsonResponse({'success': False, 'error': 'No events found in the calendar file'}, status=400)
        
        # Convert events to reminder data
        reminder_data_list = parser.get_reminder_data()
        
        if not reminder_data_list:
            return JsonResponse({'success': False, 'error': 'No valid events found that can be converted to reminders'}, status=400)
        
        # Create reminders from parsed data
        created_reminders = []
        failed_imports = 0
        
        for reminder_data in reminder_data_list:
            try:
                # Add user and group info
                reminder_data['owner'] = request.user
                reminder_data['group'] = request.user.groups.first()
                
                # Create the reminder
                reminder = Reminder.objects.create(**reminder_data)
                
                # Create notifications if needed (use default notification settings for imported events)
                try:
                    NotificationService.create_notifications_for_reminder(reminder)
                except Exception as e:
                    logger.warning(f"Failed to create notifications for imported reminder {reminder.id}: {e}")
                
                created_reminders.append(reminder)
                
            except Exception as e:
                logger.error(f"Failed to create reminder from calendar data: {e}")
                failed_imports += 1
                continue
        
        # Return success response
        success_count = len(created_reminders)
        
        if success_count == 0:
            return JsonResponse({'success': False, 'error': 'Failed to import any events from the calendar file'}, status=400)
        
        response_data = {
            'success': True,
            'imported_count': success_count,
            'message': f'Successfully imported {success_count} reminder(s) from calendar file'
        }
        
        if failed_imports > 0:
            response_data['warning'] = f'{failed_imports} events could not be imported'
        
        return JsonResponse(response_data)
        
    except ValueError as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)
    except Exception as e:
        logger.error(f"Error importing calendar file: {e}")
        return JsonResponse({'success': False, 'error': 'An error occurred while processing the calendar file'}, status=500)
