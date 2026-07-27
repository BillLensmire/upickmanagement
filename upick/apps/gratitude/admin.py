from django.contrib import admin

from .models import (
    GratitudeMoment, MomentPhoto, MomentCategory, MomentSubCategory,
    PostIdea, GratitudePost, WeeklySession, PublishLog,
)


class MomentPhotoInline(admin.TabularInline):
    model = MomentPhoto
    extra = 0
    readonly_fields = ('uploaded_at',)


class MomentSubCategoryInline(admin.TabularInline):
    model = MomentSubCategory
    extra = 1


@admin.register(MomentCategory)
class MomentCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'created_at')
    search_fields = ('name',)
    inlines = [MomentSubCategoryInline]


@admin.register(GratitudeMoment)
class GratitudeMomentAdmin(admin.ModelAdmin):
    list_display = ('date', 'user', 'used', 'bible_verse', 'created_at')
    list_filter = ('used',)
    search_fields = ('what_happened', 'why_thankful', 'bible_verse')
    filter_horizontal = ('sub_categories',)
    inlines = [MomentPhotoInline]


@admin.register(PostIdea)
class PostIdeaAdmin(admin.ModelAdmin):
    list_display = ('theme', 'user', 'used', 'scripture', 'created_at')
    list_filter = ('used',)
    search_fields = ('theme', 'notes', 'scripture')


@admin.register(GratitudePost)
class GratitudePostAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'status', 'platforms', 'scheduled_at', 'published_at')
    list_filter = ('status', 'platforms')
    search_fields = ('title', 'facebook_content', 'x_content')
    filter_horizontal = ('attached_photos',)


@admin.register(WeeklySession)
class WeeklySessionAdmin(admin.ModelAdmin):
    list_display = ('week_start', 'user', 'completed', 'created_at')
    list_filter = ('completed',)


@admin.register(PublishLog)
class PublishLogAdmin(admin.ModelAdmin):
    list_display = ('post', 'platform', 'success', 'timestamp')
    list_filter = ('platform', 'success')
