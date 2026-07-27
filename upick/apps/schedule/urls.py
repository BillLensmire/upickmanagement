from django.urls import path
from . import views
from .views import update_planting_dates, update_planting_dates_per_plan

app_name = 'schedule'

urlpatterns = [
    # Garden Bed URLs
    path('garden-beds/', views.GardenBedListView.as_view(), name='garden_bed_list'),
    path('garden-beds/create/', views.GardenBedCreateView.as_view(), name='garden_bed_create'),
    path('garden-beds/<int:pk>/', views.GardenBedDetailView.as_view(), name='garden_bed_detail'),
    path('garden-beds/<int:pk>/edit/', views.GardenBedUpdateView.as_view(), name='garden_bed_edit'),
    path('garden-beds/<int:pk>/delete/', views.GardenBedDeleteView.as_view(), name='garden_bed_delete'),
    
    # Todo Task URLs
    path('todo-tasks/', views.TodoTaskListView.as_view(), name='todo_task_list'),
    path('todo-tasks/create/', views.TodoTaskCreateView.as_view(), name='todo_task_create'),
    path('todo-tasks/<int:tasklist_id>/create/', views.TodoTaskCreateView.as_view(), name='todo_task_create'),
    path('todo-tasks/<int:pk>/', views.TodoTaskDetailView.as_view(), name='todo_task_detail'),
    path('todo-tasks/<int:pk>/edit/', views.TodoTaskUpdateView.as_view(), name='todo_task_update'),
    path('todo-tasks/<int:pk>/delete/', views.TodoTaskDeleteView.as_view(), name='todo_task_delete'),
    path('todo-tasks/<int:pk>/markcomplete/', views.TodoTaskMarkComplete, name='todo_task_mark_complete'),
    
    # Todo List URLs
    path('todo-lists/', views.TodoListListView.as_view(), name='todo_list_list'),
    path('todo-lists/create/', views.TodoListCreateView.as_view(), name='todo_list_create'),
    path('todo-lists/<int:pk>/', views.TodoListDetailView.as_view(), name='todo_list_detail'),
    path('todo-lists/<int:pk>/edit/', views.TodoListUpdateView.as_view(), name='todo_list_update'),
    path('todo-lists/<int:pk>/delete/', views.TodoListDeleteView.as_view(), name='todo_list_delete'),
    
    # Planting Schedule URLs
    path('', views.schedule_list, name='list'),
    path('<int:pk>/viewplanningschedule/', views.ViewPlantingScheduleView.as_view(), name='view_planning_schedule'),
    path('<int:pk>/viewplanningschedulebybed/', views.ViewPlantingScheduleByBedView.as_view(), name='view_planning_schedule_by_bed'),
    path('create/', views.ScheduleCreateView.as_view(), name='create'),
    path('<int:schedule_id>/', views.ScheduleDetailView.as_view(), name='detail'),
    path('<int:schedule_id>/edit/', views.ScheduleUpdateView.as_view(), name='edit'),
    path('<int:schedule_id>/duplicate/', views.schedule_duplicate, name='duplicate'),
    path('<int:pk>/delete/', views.ScheduleDeleteView.as_view(), name='delete'),
    path('planting-schedule/<int:schedule_id>/update-planting-date/', views.update_planting_date, name='update_planting_date'),
    path('update-planting-dates/<int:produceplan_id>', views.update_planting_dates, name='update_planting_dates'),
    path('update-planting-dates-per-plan/<int:produceplan_id>', views.update_planting_dates_per_plan, name='update_planting_dates_per_plan'),
    path('calendar/', views.calendar_view, name='calendar'),
    path('api/events/', views.get_calendar_events, name='calendar_events'),
    path('calendar/export/', views.export_calendar_pdf, name='export_calendar'),
    path('change-bed/', views.change_bed, name='change_bed'),

    # Soil Amendment Type URLs
    path('soil-amendment-types/', views.SoilAmendmentTypeListView.as_view(), name='soil_amendment_type_list'),
    path('soil-amendment-types/create/', views.SoilAmendmentTypeCreateView.as_view(), name='soil_amendment_type_create'),
    path('soil-amendment-types/<int:pk>/edit/', views.SoilAmendmentTypeUpdateView.as_view(), name='soil_amendment_type_edit'),
    path('soil-amendment-types/<int:pk>/delete/', views.SoilAmendmentTypeDeleteView.as_view(), name='soil_amendment_type_delete'),
    path('soil-amendment-types/import-predefined-classes/', views.import_predefined_amendment_classes, name='soil_amendment_type_import_predefined_classes'),
    path('<int:schedule_id>/amendment-detail', views.AmendmentScheduleDetailView.as_view(), name='amendmentschedule_detail'),
    path('<int:schedule_id>/amendment-mark-applied/', views.amendment_schedule_mark_applied, name='amendment_schedule_mark_applied'),
    path('<int:schedule_id>/amendment-edit/', views.AmendmentScheduleUpdateView.as_view(), name='amendment_schedule_edit'),

    # Predefined Amendment Class URLs
    path('predefined-amendment-classes/', views.PredefinedAmendmentClassListView.as_view(), name='predefined_amendment_class_list'),
    path('predefined-amendment-classes/create/', views.PredefinedAmendmentClassCreateView.as_view(), name='predefined_amendment_class_create'),
    path('predefined-amendment-classes/<int:pk>/edit/', views.PredefinedAmendmentClassUpdateView.as_view(), name='predefined_amendment_class_edit'),
    path('predefined-amendment-classes/<int:pk>/delete/', views.PredefinedAmendmentClassDeleteView.as_view(), name='predefined_amendment_class_delete'),

    # Growth Stage URLs
    path('growth-stages/', views.GrowthStageListView.as_view(), name='growth_stage_list'),
    path('growth-stages/create/', views.GrowthStageCreateView.as_view(), name='growth_stage_create'),
    path('growth-stages/import/', views.GrowthStageImportView.as_view(), name='growth_stage_import'),
    path('growth-stages/<int:pk>/edit/', views.GrowthStageUpdateView.as_view(), name='growth_stage_edit'),
    path('growth-stages/<int:pk>/delete/', views.GrowthStageDeleteView.as_view(), name='growth_stage_delete'),

    # Soil Amendment Schedule URLs (scoped to a produce plan planning schedule page)
    path('plan/<int:produceplan_id>/soil-amendment-schedules/create/', views.SoilAmendmentSchedulePlanCreateView.as_view(), name='soil_amendment_schedule_plan_create'),
    path('plan/<int:produceplan_id>/soil-amendment-schedules/<int:pk>/edit/', views.SoilAmendmentSchedulePlanUpdateView.as_view(), name='soil_amendment_schedule_plan_edit'),
    path('plan/<int:produceplan_id>/soil-amendment-schedules/<int:pk>/delete/', views.SoilAmendmentSchedulePlanDeleteView.as_view(), name='soil_amendment_schedule_plan_delete'),
]