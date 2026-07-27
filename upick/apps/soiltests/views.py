from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.http import HttpResponseRedirect
from django.db.models import Sum, F

from .models import SoilTest, AmmendmentRecommendations, AmmendmentItem
from .forms import SoilTestForm, AmmendmentRecommendationsForm, AmmendmentItemForm
from apps.foliars.models import FoliarDrenchRecipe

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

# SoilTest Views
class SoilTestListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = SoilTest
    template_name = 'soiltests/soil_test_list.html'
    context_object_name = 'soil_tests'
    
    def get_queryset(self):
        return SoilTest.objects.filter(group=self.get_group()).order_by('-sample_date')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Soil Tests'
        return context

class SoilTestCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = SoilTest
    form_class = SoilTestForm
    template_name = 'soiltests/soil_test_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('Soil test created successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('soiltests:soil_test_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Create Soil Test'
        context['submit_text'] = 'Create'
        return context

class SoilTestUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = SoilTest
    form_class = SoilTestForm
    template_name = 'soiltests/soil_test_form.html'
    
    def get_queryset(self):
        return SoilTest.objects.filter(group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Soil test updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('soiltests:soil_test_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Update Soil Test'
        context['submit_text'] = 'Update'
        return context

class SoilTestDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = SoilTest
    template_name = 'soiltests/soil_test_confirm_delete.html'
    success_url = reverse_lazy('soiltests:soil_test_list')
    
    def get_queryset(self):
        return SoilTest.objects.filter(group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, _('Soil test deleted successfully.'))
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Delete Soil Test'
        return context

class SoilTestDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = SoilTest
    template_name = 'soiltests/soil_test_detail.html'
    context_object_name = 'soil_test'
    
    def get_queryset(self):
        return SoilTest.objects.filter(group=self.get_group())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Soil Test Details'
        context['ammendment_recommendations'] = AmmendmentRecommendations.objects.filter(
            soil_test=self.object
        )
        return context

# AmmendmentRecommendations Views
class AmmendmentRecommendationsListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = AmmendmentRecommendations
    template_name = 'soiltests/ammendment_recommendations_list.html'
    context_object_name = 'ammendment_recommendations'
    
    def get_queryset(self):
        soil_test_id = self.kwargs.get('soil_test_id')
        self.soil_test = get_object_or_404(SoilTest, id=soil_test_id, group=self.get_group())
        return AmmendmentRecommendations.objects.filter(soil_test=self.soil_test)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Ammendment Recommendations'
        context['soil_test'] = self.soil_test
        return context

class AmmendmentRecommendationsCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = AmmendmentRecommendations
    form_class = AmmendmentRecommendationsForm
    template_name = 'soiltests/ammendment_recommendations_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        soil_test_id = self.kwargs.get('soil_test_id')
        self.soil_test = get_object_or_404(SoilTest, id=soil_test_id, group=self.get_group())
        kwargs['group'] = self.get_group()
        kwargs['soil_test'] = self.soil_test
        return kwargs
    
    def form_valid(self, form):
        soil_test_id = self.kwargs.get('soil_test_id')
        form.instance.soil_test = get_object_or_404(SoilTest, id=soil_test_id, group=self.get_group())
        messages.success(self.request, _('Ammendment recommendation created successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('soiltests:soil_test_detail', kwargs={'pk': self.soil_test.id})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['foliar_drench_recipes'] = FoliarDrenchRecipe.objects.filter(group=self.get_group())
        context['title'] = 'Create Ammendment Recommendation'
        context['submit_text'] = 'Create'
        context['soil_test'] = self.soil_test
        return context

class AmmendmentRecommendationsUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = AmmendmentRecommendations
    form_class = AmmendmentRecommendationsForm
    template_name = 'soiltests/ammendment_recommendations_form.html'
    
    def get_queryset(self):
        return AmmendmentRecommendations.objects.filter(soil_test__group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        kwargs['soil_test'] = self.object.soil_test
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Ammendment recommendation updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('soiltests:soil_test_detail', kwargs={'pk': self.object.soil_test.id})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['foliar_drench_recipes'] = FoliarDrenchRecipe.objects.filter(group=self.get_group())
        context['title'] = 'Update Ammendment Recommendation'
        context['submit_text'] = 'Update'
        context['soil_test'] = self.object.soil_test
        return context

class AmmendmentRecommendationsDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = AmmendmentRecommendations
    template_name = 'soiltests/ammendment_recommendations_confirm_delete.html'
    
    def get_queryset(self):
        return AmmendmentRecommendations.objects.filter(soil_test__group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        soil_test = self.object.soil_test
        self.object.delete()
        messages.success(self.request, _('Ammendment recommendation deleted successfully.'))
        return HttpResponseRedirect(self.get_success_url())
    
    def get_success_url(self):
        return reverse('soiltests:soil_test_detail', kwargs={'pk': self.object.soil_test.id})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Delete Ammendment Recommendation'
        context['soil_test'] = self.object.soil_test
        return context

class AmmendmentRecommendationsDetailView(LoginRequiredMixin, GroupRequiredMixin, DetailView):
    model = AmmendmentRecommendations
    template_name = 'soiltests/ammendment_recommendations_detail.html'
    context_object_name = 'recommendation'
    
    def get_queryset(self):
        return AmmendmentRecommendations.objects.filter(soil_test__group=self.get_group())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Ammendment Recommendation Details'
        context['soil_test'] = self.object.soil_test
        context['ammendment_items'] = AmmendmentItem.objects.filter(ammendment_recommendation=self.object)
        return context

# AmmendmentItem Views
class AmmendmentItemListView(LoginRequiredMixin, GroupRequiredMixin, ListView):
    model = AmmendmentItem
    template_name = 'soiltests/ammendment_item_list.html'
    context_object_name = 'ammendment_items'
    
    def get_queryset(self):
        recommendation_id = self.kwargs.get('recommendation_id')
        self.recommendation = get_object_or_404(
            AmmendmentRecommendations, 
            id=recommendation_id, 
            soil_test__group=self.get_group()
        )
        return AmmendmentItem.objects.filter(ammendment_recommendation=self.recommendation)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Ammendment Items'
        context['recommendation'] = self.recommendation
        context['soil_test'] = self.recommendation.soil_test
        return context

class AmmendmentItemCreateView(LoginRequiredMixin, GroupRequiredMixin, CreateView):
    model = AmmendmentItem
    form_class = AmmendmentItemForm
    template_name = 'soiltests/ammendment_item_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        recommendation_id = self.kwargs.get('recommendation_id')
        self.recommendation = get_object_or_404(
            AmmendmentRecommendations, 
            id=recommendation_id, 
            soil_test__group=self.get_group()
        )
        kwargs['group'] = self.get_group()
        kwargs['ammendment_recommendation'] = self.recommendation
        return kwargs
    
    def form_valid(self, form):
        recommendation_id = self.kwargs.get('recommendation_id')
        form.instance.ammendment_recommendation = get_object_or_404(
            AmmendmentRecommendations, 
            id=recommendation_id, 
            soil_test__group=self.get_group()
        )
        messages.success(self.request, _('Ammendment item created successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('soiltests:ammendment_recommendations_detail', kwargs={'pk': self.recommendation.id})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Create Ammendment Item'
        context['submit_text'] = 'Create'
        context['recommendation'] = self.recommendation
        context['soil_test'] = self.recommendation.soil_test
        return context

class AmmendmentItemUpdateView(LoginRequiredMixin, GroupRequiredMixin, UpdateView):
    model = AmmendmentItem
    form_class = AmmendmentItemForm
    template_name = 'soiltests/ammendment_item_form.html'
    
    def get_queryset(self):
        return AmmendmentItem.objects.filter(ammendment_recommendation__soil_test__group=self.get_group())
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        kwargs['ammendment_recommendation'] = self.object.ammendment_recommendation
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, _('Ammendment item updated successfully.'))
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('soiltests:ammendment_recommendations_detail', kwargs={'pk': self.object.ammendment_recommendation.id})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Update Ammendment Item'
        context['submit_text'] = 'Update'
        context['recommendation'] = self.object.ammendment_recommendation
        context['soil_test'] = self.object.ammendment_recommendation.soil_test
        return context

class AmmendmentItemDeleteView(LoginRequiredMixin, GroupRequiredMixin, DeleteView):
    model = AmmendmentItem
    template_name = 'soiltests/ammendment_item_confirm_delete.html'
    
    def get_queryset(self):
        return AmmendmentItem.objects.filter(ammendment_recommendation__soil_test__group=self.get_group())
    
    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        recommendation = self.object.ammendment_recommendation
        self.object.delete()
        messages.success(self.request, _('Ammendment item deleted successfully.'))
        return HttpResponseRedirect(self.get_success_url())
    
    def get_success_url(self):
        return reverse('soiltests:ammendment_recommendations_detail', kwargs={'pk': self.object.ammendment_recommendation.id})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Delete Ammendment Item'
        context['recommendation'] = self.object.ammendment_recommendation
        context['soil_test'] = self.object.ammendment_recommendation.soil_test
        return context
