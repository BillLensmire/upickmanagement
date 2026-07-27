from __future__ import annotations

import json
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, UpdateView, RedirectView,
)

from .forms import (
    GratitudeMomentForm, GratitudePostForm, PostIdeaForm,
    MomentCategoryForm, MomentSubCategoryForm,
)
from .models import (
    GratitudeMoment, MomentCategory, MomentSubCategory, MomentPhoto,
    GratitudePost, PostIdea, WeeklySession,
)


# ── Dashboard ────────────────────────────────────────────────────────────────

class DashboardView(LoginRequiredMixin, View):
    template_name = 'gratitude/dashboard.html'

    def get(self, request):
        user = request.user
        today = timezone.localdate()
        iso_week_start = today - timedelta(days=today.weekday())

        session_this_week = WeeklySession.objects.filter(
            user=user, week_start=iso_week_start
        ).first()

        upcoming = GratitudePost.objects.filter(
            user=user, status='SCHEDULED', scheduled_at__gte=timezone.now()
        ).order_by('scheduled_at')[:10]

        failed = GratitudePost.objects.filter(user=user, status='FAILED').order_by('-updated_at')
        drafts = GratitudePost.objects.filter(user=user, status='DRAFT').order_by('-created_at')[:5]
        published = GratitudePost.objects.filter(user=user, status='PUBLISHED').order_by('-published_at')[:10]

        streak = _calculate_streak(user)

        context = {
            'session_this_week': session_this_week,
            'iso_week_start': iso_week_start,
            'upcoming': upcoming,
            'failed': failed,
            'drafts': drafts,
            'published': published,
            'streak': streak,
        }
        return render(request, self.template_name, context)


def _calculate_streak(user) -> int:
    today = timezone.localdate()
    monday = today - timedelta(days=today.weekday())
    streak = 0
    check = monday
    for _ in range(52):
        if WeeklySession.objects.filter(user=user, week_start=check, completed=True).exists():
            streak += 1
            check -= timedelta(weeks=1)
        else:
            break
    return streak


# ── Capture redirect (PWA shortcut /gratitude/capture/ → moment_create) ─────

class CaptureRedirectView(LoginRequiredMixin, RedirectView):
    pattern_name = 'gratitude:moment_create'


# ── Moments Notebook ─────────────────────────────────────────────────────────

class MomentListView(LoginRequiredMixin, ListView):
    model = GratitudeMoment
    template_name = 'gratitude/moment_list.html'
    context_object_name = 'moments'
    paginate_by = 20

    def get_queryset(self):
        qs = GratitudeMoment.objects.filter(user=self.request.user).prefetch_related('photos', 'sub_categories__category')
        bucket_pk = self.request.GET.get('bucket')
        if bucket_pk:
            qs = qs.filter(sub_categories__category__pk=bucket_pk).distinct()
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = MomentCategory.objects.filter(user=self.request.user)
        context['active_bucket'] = self.request.GET.get('bucket')
        return context


class MomentCreateView(LoginRequiredMixin, CreateView):
    model = GratitudeMoment
    form_class = GratitudeMomentForm
    template_name = 'gratitude/moment_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_initial(self):
        initial = super().get_initial()
        initial['date'] = timezone.localdate()
        return initial

    def form_valid(self, form):
        form.instance.user = self.request.user
        response = super().form_valid(form)
        for photo in self.request.FILES.getlist('photos'):
            MomentPhoto.objects.create(moment=self.object, file=photo)
        return response

    def get_success_url(self):
        return reverse_lazy('gratitude:moment_detail', kwargs={'pk': self.object.pk})


class MomentDetailView(LoginRequiredMixin, DetailView):
    model = GratitudeMoment
    template_name = 'gratitude/moment_detail.html'
    context_object_name = 'moment'

    def get_queryset(self):
        return GratitudeMoment.objects.filter(user=self.request.user).prefetch_related('photos')


class MomentUpdateView(LoginRequiredMixin, UpdateView):
    model = GratitudeMoment
    form_class = GratitudeMomentForm
    template_name = 'gratitude/moment_form.html'

    def get_queryset(self):
        return GratitudeMoment.objects.filter(user=self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        response = super().form_valid(form)
        for photo in self.request.FILES.getlist('photos'):
            MomentPhoto.objects.create(moment=self.object, file=photo)
        return response

    def get_success_url(self):
        return reverse_lazy('gratitude:moment_detail', kwargs={'pk': self.object.pk})


class MomentDeleteView(LoginRequiredMixin, DeleteView):
    model = GratitudeMoment
    template_name = 'gratitude/moment_confirm_delete.html'
    success_url = reverse_lazy('gratitude:moment_list')

    def get_queryset(self):
        return GratitudeMoment.objects.filter(user=self.request.user)


class MomentPhotoDeleteView(LoginRequiredMixin, View):
    """Delete a single photo from a moment."""

    def post(self, request, pk):
        photo = get_object_or_404(MomentPhoto, pk=pk, moment__user=request.user)
        moment_pk = photo.moment_id
        photo.file.delete(save=False)
        photo.delete()
        return redirect('gratitude:moment_detail', pk=moment_pk)


# ── Post Ideas ───────────────────────────────────────────────────────────────

class PostIdeaListView(LoginRequiredMixin, ListView):
    model = PostIdea
    template_name = 'gratitude/idea_list.html'
    context_object_name = 'ideas'

    def get_queryset(self):
        return PostIdea.objects.filter(user=self.request.user)


class PostIdeaCreateView(LoginRequiredMixin, CreateView):
    model = PostIdea
    form_class = PostIdeaForm
    template_name = 'gratitude/idea_form.html'
    success_url = reverse_lazy('gratitude:idea_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_initial(self):
        initial = super().get_initial()
        moment_pk = self.request.GET.get('moment')
        if moment_pk:
            try:
                moment = GratitudeMoment.objects.get(pk=moment_pk, user=self.request.user)
                initial['notes'] = moment.why_thankful
                initial['theme'] = moment.what_happened[:200]
                if moment.bible_verse:
                    initial['scripture'] = moment.bible_verse
            except GratitudeMoment.DoesNotExist:
                pass
        return initial

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        moment_pk = self.request.GET.get('moment')
        if moment_pk:
            try:
                context['source_moment'] = GratitudeMoment.objects.get(pk=moment_pk, user=self.request.user)
            except GratitudeMoment.DoesNotExist:
                pass
        return context

    def form_valid(self, form):
        form.instance.user = self.request.user
        moment_pk = self.request.GET.get('moment')
        if moment_pk:
            try:
                form.instance.source_moment = GratitudeMoment.objects.get(pk=moment_pk, user=self.request.user)
            except GratitudeMoment.DoesNotExist:
                pass
        return super().form_valid(form)


class PostIdeaUpdateView(LoginRequiredMixin, UpdateView):
    model = PostIdea
    form_class = PostIdeaForm
    template_name = 'gratitude/idea_form.html'
    success_url = reverse_lazy('gratitude:idea_list')

    def get_queryset(self):
        return PostIdea.objects.filter(user=self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object.source_moment:
            context['source_moment'] = self.object.source_moment
        return context


class PostIdeaDeleteView(LoginRequiredMixin, DeleteView):
    model = PostIdea
    template_name = 'gratitude/idea_confirm_delete.html'
    success_url = reverse_lazy('gratitude:idea_list')

    def get_queryset(self):
        return PostIdea.objects.filter(user=self.request.user)


# ── Gratitude Posts ──────────────────────────────────────────────────────────

class GratitudePostListView(LoginRequiredMixin, ListView):
    model = GratitudePost
    template_name = 'gratitude/post_list.html'
    context_object_name = 'posts'

    def get_queryset(self):
        return GratitudePost.objects.filter(user=self.request.user)


class GratitudePostCreateView(LoginRequiredMixin, CreateView):
    model = GratitudePost
    form_class = GratitudePostForm
    template_name = 'gratitude/post_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_initial(self):
        initial = super().get_initial()
        idea_pk = self.request.GET.get('idea')
        if idea_pk:
            try:
                idea = PostIdea.objects.get(pk=idea_pk, user=self.request.user)
                initial['title'] = idea.theme
                initial['facebook_content'] = idea.notes
            except Exception:
                pass
        return initial

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        idea_pk = self.request.GET.get('idea')
        if idea_pk:
            try:
                context['idea'] = PostIdea.objects.get(pk=idea_pk, user=self.request.user)
            except Exception:
                pass
        return context

    def form_valid(self, form):
        form.instance.user = self.request.user
        idea_pk = self.request.GET.get('idea')
        if idea_pk:
            try:
                form.instance.idea = PostIdea.objects.get(pk=idea_pk, user=self.request.user)
            except Exception:
                pass
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('gratitude:post_detail', kwargs={'pk': self.object.pk})


class GratitudePostDetailView(LoginRequiredMixin, DetailView):
    model = GratitudePost
    template_name = 'gratitude/post_detail.html'
    context_object_name = 'post'

    def get_queryset(self):
        return GratitudePost.objects.filter(user=self.request.user)


class GratitudePostUpdateView(LoginRequiredMixin, UpdateView):
    model = GratitudePost
    form_class = GratitudePostForm
    template_name = 'gratitude/post_form.html'

    def get_queryset(self):
        return GratitudePost.objects.filter(user=self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_success_url(self):
        return reverse_lazy('gratitude:post_detail', kwargs={'pk': self.object.pk})


class GratitudePostDeleteView(LoginRequiredMixin, DeleteView):
    model = GratitudePost
    template_name = 'gratitude/post_confirm_delete.html'
    success_url = reverse_lazy('gratitude:dashboard')

    def get_queryset(self):
        return GratitudePost.objects.filter(user=self.request.user)


# ── Retry Failed Post ────────────────────────────────────────────────────────

class RetryPostView(LoginRequiredMixin, View):
    def post(self, request, pk):
        post = get_object_or_404(GratitudePost, pk=pk, user=request.user, status='FAILED')
        post.status = 'SCHEDULED'
        post.save(update_fields=['status', 'updated_at'])
        messages.success(request, f'"{post.title}" re-queued for publishing.')
        return redirect('gratitude:dashboard')


# ── Category Management ──────────────────────────────────────────────────────

class CategoryListView(LoginRequiredMixin, View):
    template_name = 'gratitude/category_list.html'

    def get(self, request):
        categories = MomentCategory.objects.filter(
            user=request.user
        ).prefetch_related('sub_categories')
        form = MomentCategoryForm()
        return render(request, self.template_name, {'categories': categories, 'form': form})


class CategoryCreateView(LoginRequiredMixin, View):
    def post(self, request):
        form = MomentCategoryForm(request.POST)
        if form.is_valid():
            cat = form.save(commit=False)
            cat.user = request.user
            cat.save()
        return redirect('gratitude:category_list')


class CategoryUpdateView(LoginRequiredMixin, View):
    template_name = 'gratitude/category_form.html'

    def get(self, request, pk):
        cat = get_object_or_404(MomentCategory, pk=pk, user=request.user)
        form = MomentCategoryForm(instance=cat)
        return render(request, self.template_name, {'form': form, 'object': cat})

    def post(self, request, pk):
        cat = get_object_or_404(MomentCategory, pk=pk, user=request.user)
        form = MomentCategoryForm(request.POST, instance=cat)
        if form.is_valid():
            form.save()
        return redirect('gratitude:category_list')


class CategoryDeleteView(LoginRequiredMixin, DeleteView):
    model = MomentCategory
    template_name = 'gratitude/category_confirm_delete.html'
    success_url = reverse_lazy('gratitude:category_list')

    def get_queryset(self):
        return MomentCategory.objects.filter(user=self.request.user)


class SubCategoryCreateView(LoginRequiredMixin, View):
    def post(self, request, pk):
        cat = get_object_or_404(MomentCategory, pk=pk, user=request.user)
        form = MomentSubCategoryForm(request.POST)
        if form.is_valid():
            sub = form.save(commit=False)
            sub.category = cat
            sub.save()
        return redirect('gratitude:category_list')


class SubCategoryUpdateView(LoginRequiredMixin, View):
    template_name = 'gratitude/subcategory_form.html'

    def get(self, request, pk, spk):
        cat = get_object_or_404(MomentCategory, pk=pk, user=request.user)
        sub = get_object_or_404(MomentSubCategory, pk=spk, category=cat)
        form = MomentSubCategoryForm(instance=sub)
        return render(request, self.template_name, {'form': form, 'sub': sub, 'category': cat})

    def post(self, request, pk, spk):
        cat = get_object_or_404(MomentCategory, pk=pk, user=request.user)
        sub = get_object_or_404(MomentSubCategory, pk=spk, category=cat)
        form = MomentSubCategoryForm(request.POST, instance=sub)
        if form.is_valid():
            form.save()
        return redirect('gratitude:category_list')


class SubCategoryDeleteView(LoginRequiredMixin, View):
    def post(self, request, pk, spk):
        cat = get_object_or_404(MomentCategory, pk=pk, user=request.user)
        sub = get_object_or_404(MomentSubCategory, pk=spk, category=cat)
        sub.delete()
        return redirect('gratitude:category_list')


# ── AI Generate (AJAX) ───────────────────────────────────────────────────────

@login_required
def generate_post_ajax(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    try:
        data = json.loads(request.body)
    except Exception:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    from .ai_service import generate_posts
    result = generate_posts(
        theme=data.get('theme', ''),
        scripture=data.get('scripture', ''),
        notes=data.get('notes', ''),
        tone=data.get('tone', 'encouraging'),
    )
    return JsonResponse(result)


# ── Weekly Session ───────────────────────────────────────────────────────────

class WeeklySessionView(LoginRequiredMixin, View):
    template_name = 'gratitude/weekly_session.html'

    def get(self, request):
        today = timezone.localdate()
        iso_week_start = today - timedelta(days=today.weekday())
        session, _ = WeeklySession.objects.get_or_create(user=request.user, week_start=iso_week_start)

        moments_qs = GratitudeMoment.objects.filter(
            user=request.user,
            used=False,
        ).prefetch_related('photos', 'sub_categories__category').order_by('-date')

        bucket_pk = request.GET.get('bucket')
        if bucket_pk:
            moments_qs = moments_qs.filter(sub_categories__category__pk=bucket_pk).distinct()

        unused_moments = moments_qs[:20]

        categories = MomentCategory.objects.filter(user=request.user)

        drafts = GratitudePost.objects.filter(user=request.user, status='DRAFT').order_by('-created_at')
        scheduled = GratitudePost.objects.filter(
            user=request.user,
            status='SCHEDULED',
            scheduled_at__date__gte=today,
            scheduled_at__date__lte=today + timedelta(days=6),
        ).order_by('scheduled_at')

        week_days = [iso_week_start + timedelta(days=i) for i in range(7)]

        context = {
            'session': session,
            'iso_week_start': iso_week_start,
            'unused_moments': unused_moments,
            'categories': categories,
            'active_session_bucket': bucket_pk,
            'drafts': drafts,
            'scheduled': scheduled,
            'week_days': week_days,
        }
        return render(request, self.template_name, context)

    def post(self, request):
        today = timezone.localdate()
        iso_week_start = today - timedelta(days=today.weekday())
        session, _ = WeeklySession.objects.get_or_create(user=request.user, week_start=iso_week_start)
        session.completed = True
        session.notes = request.POST.get('session_notes', '')
        session.save()

        used_idea_pks = request.POST.getlist('used_ideas')
        if used_idea_pks:
            PostIdea.objects.filter(pk__in=used_idea_pks, user=request.user).update(used=True)

        messages.success(request, 'Weekly session completed! Your posts are scheduled.')
        return redirect('gratitude:dashboard')
