from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy, reverse
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from .models import (
    ResearchCategory, ResearchSource, ResearchEntry, ResearchFile, ResearchImage,
    ResearchTag, ResearchAuthor, ResearchTranscript, ResearchKnowledgeSynthesis
)
import os
from django.conf import settings
from django.http import HttpResponse, FileResponse, JsonResponse, Http404
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.contrib.auth.decorators import login_required
from django.utils.text import get_valid_filename
from django.views.decorators.clickjacking import xframe_options_exempt
from .forms import (
    ResearchCategoryForm, ResearchSourceForm, ResearchEntryForm, ResearchFileForm, ResearchImageForm,
    ResearchTagForm, ResearchAuthorForm, ResearchTranscriptForm, ResearchKnowledgeSynthesisForm
)
from .forms_pdf_search import PDFSearchForm
from apps.common.utils_image import resize_image

# PDF Search & Attach View
class PDFSearchAttachView(LoginRequiredMixin, View):
    def get(self, request, entry_id):
        form = PDFSearchForm(request.GET or None)
        entry = get_object_or_404(ResearchEntry, pk=entry_id)
        pdf_list = []
        already_attached = set(f.file.name for f in entry.files.all())
        if form.is_valid():
            folder = form.cleaned_data['folder']
            partial = form.cleaned_data['partial_filename']
            abs_folder = os.path.abspath(os.path.join(settings.MEDIA_ROOT, folder))
            if os.path.isdir(abs_folder):
                for root, dirs, files in os.walk(abs_folder):
                    for fname in files:
                        if fname.lower().endswith('.pdf') and (not partial or partial.lower() in fname.lower()):
                            rel_path = os.path.relpath(os.path.join(root, fname), settings.MEDIA_ROOT)
                            if rel_path not in already_attached:
                                pdf_list.append({
                                    'filename': fname,
                                    'rel_path': rel_path
                                })
        return render(request, 'research/pdf_search_page.html', {
            'form': form,
            'pdf_list': pdf_list,
            'entry': entry,
        })

    def post(self, request, entry_id):
        form = PDFSearchForm(request.POST)
        entry = get_object_or_404(ResearchEntry, pk=entry_id)
        if form.is_valid():
            rel_path = request.POST.get('selected_pdf')
            abs_path = os.path.join(settings.MEDIA_ROOT, rel_path)
            if os.path.isfile(abs_path) and abs_path.lower().endswith('.pdf'):
                # Attach file to ResearchFile
                from django.core.files import File
                with open(abs_path, 'rb') as f:
                    django_file = File(f)
                    title = os.path.basename(abs_path)
                    # Save to ResearchFile (copy file to user dir)
                    from apps.common.utils import get_file_user_dir
                    upload_path = get_file_user_dir('research_files', title)
                    from django.core.files.storage import default_storage
                    saved_path = default_storage.save(upload_path, django_file)
                    rf = ResearchFile.objects.create(
                        research_entry=entry,
                        file=saved_path,
                        title=title,
                        file_type='pdf',
                        description='Imported via PDF Search'
                    )
                return JsonResponse({'success': True, 'file_id': rf.pk, 'file_title': rf.title})
        return JsonResponse({'success': False, 'error': 'Invalid form or file'})

# Secure PDF preview endpoint
@method_decorator(xframe_options_exempt, name='dispatch')
class PDFPreviewView(LoginRequiredMixin, View):
    def get(self, request):
        rel_path = request.GET.get('rel_path')
        if not rel_path:
            raise Http404()
        abs_path = os.path.join(settings.MEDIA_ROOT, rel_path)
        if not os.path.isfile(abs_path) or not abs_path.lower().endswith('.pdf'):
            raise Http404()
        return FileResponse(open(abs_path, 'rb'), content_type='application/pdf')

# Helper function to get user group
def get_user_group(request):
    """Get the user's active group or return None if user has no groups.
    Also adds an error message if the user has no groups.
    """
    if not request.user.groups.exists():
        messages.error(request, 'You must be a member of at least one group to perform this action. Please contact your administrator.')
        return None
    return request.user.groups.first()

# Research Category Views
class ResearchCategoryListView(LoginRequiredMixin, ListView):
    model = ResearchCategory
    template_name = 'research/category_list.html'
    context_object_name = 'categories'

    def get_queryset(self):
        return ResearchCategory.objects.all().order_by('name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'category'
        context['page_action'] = 'list'
        return context

class ResearchCategoryDetailView(LoginRequiredMixin, DetailView):
    model = ResearchCategory
    template_name = 'research/category_detail.html'
    context_object_name = 'category'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        category = self.get_object()
        context['research_entries'] = category.research_entries.all()
        context['subcategories'] = category.subcategories.all()
        context['page_app'] = 'research'
        context['page_name'] = 'category'
        context['page_action'] = 'detail'
        return context

class ResearchCategoryCreateView(LoginRequiredMixin, CreateView):
    model = ResearchCategory
    form_class = ResearchCategoryForm
    template_name = 'research/category_form.html'

    def get_success_url(self):
        return reverse('research:category_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'category'
        context['page_action'] = 'form'
        return context

class ResearchCategoryUpdateView(LoginRequiredMixin, UpdateView):
    model = ResearchCategory
    form_class = ResearchCategoryForm
    template_name = 'research/category_form.html'

    def get_success_url(self):
        return reverse('research:category_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'category'
        context['page_action'] = 'form'
        return context

class ResearchCategoryDeleteView(LoginRequiredMixin, DeleteView):
    model = ResearchCategory
    template_name = 'research/category_confirm_delete.html'
    success_url = reverse_lazy('research:category_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Research category deleted successfully.')
        return super().delete(request, *args, **kwargs)

# Research Source Views
class ResearchSourceListView(LoginRequiredMixin, ListView):
    model = ResearchSource
    template_name = 'research/source_list.html'
    context_object_name = 'sources'

    def get_queryset(self):
        return ResearchSource.objects.all().order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'source'
        context['page_action'] = 'list'
        context['source_types'] = dict(ResearchSource.SOURCE_TYPES)
        return context

class ResearchSourceDetailView(LoginRequiredMixin, DetailView):
    model = ResearchSource
    template_name = 'research/source_detail.html'
    context_object_name = 'source'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        source = self.get_object()
        context['research_entries'] = source.research_entries.all()
        context['page_app'] = 'research'
        context['page_name'] = 'source'
        context['page_action'] = 'detail'
        return context

class ResearchSourceCreateView(LoginRequiredMixin, CreateView):
    model = ResearchSource
    form_class = ResearchSourceForm
    template_name = 'research/source_form.html'

    def get_success_url(self):
        return reverse('research:source_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'source'
        context['page_action'] = 'form'
        return context

class ResearchSourceUpdateView(LoginRequiredMixin, UpdateView):
    model = ResearchSource
    form_class = ResearchSourceForm
    template_name = 'research/source_form.html'

    def get_success_url(self):
        return reverse('research:source_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'source'
        context['page_action'] = 'form'
        return context

class ResearchSourceDeleteView(LoginRequiredMixin, DeleteView):
    model = ResearchSource
    template_name = 'research/source_confirm_delete.html'
    success_url = reverse_lazy('research:source_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Research source deleted successfully.')
        return super().delete(request, *args, **kwargs)

# Research Entry Views
class ResearchEntryListView(LoginRequiredMixin, ListView):
    model = ResearchEntry
    template_name = 'research/entry_list.html'
    context_object_name = 'entries'

    def get_queryset(self):
        return ResearchEntry.objects.all().order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'entry'
        context['page_action'] = 'list'
        context['categories'] = ResearchCategory.objects.all()
        return context

class ResearchEntryDetailView(LoginRequiredMixin, DetailView):
    model = ResearchEntry
    template_name = 'research/entry_detail.html'
    context_object_name = 'entry'

    def get_queryset(self):
        return ResearchEntry.objects.all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        entry = self.get_object()
        context['files'] = entry.files.all()
        context['images'] = entry.images.all()
        context['page_app'] = 'research'
        context['page_name'] = 'entry'
        context['page_action'] = 'detail'
        context['categories'] = ResearchCategory.objects.all()
        return context

class ResearchEntryCreateView(LoginRequiredMixin, CreateView):
    model = ResearchEntry
    form_class = ResearchEntryForm
    template_name = 'research/entry_form.html'

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, 'Research entry created successfully!')
        return response

    def get_success_url(self):
        return reverse('research:entry_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        help_url = reverse('help:markdown_latex_help')
        context['help_url'] = help_url
        context['page_app'] = 'research'
        context['page_name'] = 'entry'
        context['page_action'] = 'form'
        context['categories'] = ResearchCategory.objects.all()
        return context

class ResearchEntryUpdateView(LoginRequiredMixin, UpdateView):
    model = ResearchEntry
    form_class = ResearchEntryForm
    template_name = 'research/entry_form.html'

    def form_valid(self, form):
        response = super().form_valid(form)        
        messages.success(self.request, 'Research entry updated successfully!')
        return response

    def get_success_url(self):
        return reverse('research:entry_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        help_url = reverse('help:markdown_latex_help')
        context['help_url'] = help_url
        context['page_app'] = 'research'
        context['page_name'] = 'entry'
        context['page_action'] = 'form'
        context['categories'] = ResearchCategory.objects.all()
        return context

class ResearchEntryDeleteView(LoginRequiredMixin, DeleteView):
    model = ResearchEntry
    template_name = 'research/entry_confirm_delete.html'
    success_url = reverse_lazy('research:entry_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Research entry deleted successfully.')
        return super().delete(request, *args, **kwargs)

class ResearchEntrySearchView(LoginRequiredMixin, ListView):
    model = ResearchEntry
    template_name = 'research/entry_list.html'
    context_object_name = 'entries'

    def get_queryset(self):
        queryset = ResearchEntry.objects.all()
        q = self.request.GET.get('q')
        category = self.request.GET.get('category')
        source = self.request.GET.get('source')
        
        if q:
            queryset = queryset.filter(
                Q(title__icontains=q) |
                Q(content__icontains=q) |
                Q(summary__icontains=q) |
                Q(key_takeaways__icontains=q)
            )
        
        if category:
            queryset = queryset.filter(categories__id=category)
            
        if source:
            queryset = queryset.filter(source__id=source)
            
        return queryset.distinct().order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'entry'
        context['page_action'] = 'list'
        context['categories'] = ResearchCategory.objects.all()
        context['sources'] = ResearchSource.objects.all()
        context['search_query'] = self.request.GET.get('q', '')
        context['selected_category'] = self.request.GET.get('category', '')
        context['selected_source'] = self.request.GET.get('source', '')
        return context

# Research File Views
class ResearchFileCreateView(LoginRequiredMixin, CreateView):
    model = ResearchFile
    form_class = ResearchFileForm
    template_name = 'research/file_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        #bgl kwargs['research_entry_id'] = self.kwargs.get('entry_id')
        return kwargs

    def form_valid(self, form):
        form.instance.research_entry_id = self.kwargs.get('entry_id')
        response = super().form_valid(form)
        messages.success(self.request, 'File uploaded successfully!')
        return response

    def get_success_url(self):
        entryid = self.kwargs.get('entry_id', self.object.research_entry.pk)
        return reverse('research:entry_detail', kwargs={'pk': entryid})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        #bgl entryid = self.kwargs.get('entry_id', self.object.research_entry.pk)
        context['research_entry'] = get_object_or_404(ResearchEntry, pk=self.kwargs.get('entry_id'))
        context['page_app'] = 'research'
        context['page_name'] = 'file'
        context['page_action'] = 'form'
        return context

class ResearchFileUpdateView(LoginRequiredMixin, UpdateView):
    model = ResearchFile
    form_class = ResearchFileForm
    template_name = 'research/file_form.html'

    def get_success_url(self):
        entryid = self.kwargs.get('entry_id', self.object.research_entry.pk)
        return reverse('research:entry_detail', kwargs={'pk': entryid})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        entryid = self.kwargs.get('entry_id', self.object.research_entry.pk)
        context['research_entry'] = get_object_or_404(ResearchEntry, pk=entryid)
        context['page_app'] = 'research'
        context['page_name'] = 'file'
        context['page_action'] = 'form'
        return context

class ResearchFileDeleteView(LoginRequiredMixin, DeleteView):
    model = ResearchFile
    template_name = 'research/file_confirm_delete.html'

    def get_success_url(self):
        # delete the file from the harddrive
        self.object.file.delete()
        entryid = self.kwargs.get('entry_id', self.object.research_entry.pk)
        return reverse('research:entry_detail', kwargs={'pk': entryid})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        entryid = self.kwargs.get('entry_id', self.object.research_entry.pk)
        context['research_entry'] = get_object_or_404(ResearchEntry, pk=entryid)
        context['page_app'] = 'research'
        context['page_name'] = 'file'
        context['page_action'] = 'delete'
        return context
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'File deleted successfully.')
        return super().delete(request, *args, **kwargs)

# Research Image Views
class ResearchImageCreateView(LoginRequiredMixin, CreateView):
    model = ResearchImage
    form_class = ResearchImageForm
    template_name = 'research/image_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        #bgl kwargs['research_entry_id'] = self.kwargs.get('entry_id')
        return kwargs

    def form_valid(self, form):
        if form.instance.image:
            form.instance.image = resize_image(form.instance.image)
        form.instance.research_entry_id = self.kwargs.get('entry_id')
        response = super().form_valid(form)
        messages.success(self.request, 'Image uploaded successfully!')
        return response

    def get_success_url(self):
        return reverse('research:entry_detail', kwargs={'pk': self.kwargs.get('entry_id')})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['research_entry'] = get_object_or_404(ResearchEntry, pk=self.kwargs.get('entry_id'))
        context['page_app'] = 'research'
        context['page_name'] = 'image'
        context['page_action'] = 'form'
        return context

# Research Image Views
class ResearchImageUpdateView(LoginRequiredMixin, UpdateView):
    model = ResearchImage
    form_class = ResearchImageForm
    template_name = 'research/image_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['entry_id'] = self.kwargs.get('entry_id')
        return kwargs

    def get_success_url(self):
        entryid = self.kwargs.get('entry_id', self.object.research_entry.pk)
        return reverse('research:entry_detail', kwargs={'pk': entryid})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        entryid = self.kwargs.get('entry_id', self.object.research_entry.pk)
        context['research_entry'] = get_object_or_404(ResearchEntry, pk=entryid)
        context['page_app'] = 'research'
        context['page_name'] = 'image'
        context['page_action'] = 'form'
        return context

    def form_valid(self, form):
        if form.instance.image:
            form.instance.image = resize_image(form.instance.image)
        form.instance.entry_id = self.kwargs.get('entry_id')
        response = super().form_valid(form)
        messages.success(self.request, 'Image uploaded successfully!')
        return response


class ResearchImageDeleteView(LoginRequiredMixin, DeleteView):
    model = ResearchImage
    template_name = 'research/image_confirm_delete.html'

    def get_success_url(self):
        # delete the image from the harddrive
        self.object.image.delete()
        entryid = self.kwargs.get('entry_id', self.object.research_entry.pk)
        return reverse('research:entry_detail', kwargs={'pk': entryid})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        entryid = self.kwargs.get('entry_id', self.object.research_entry.pk)
        context['research_entry'] = get_object_or_404(ResearchEntry, pk=entryid)
        context['page_app'] = 'research'
        context['page_name'] = 'image'
        context['page_action'] = 'delete'
        return context

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Image deleted successfully.')
        return super().delete(request, *args, **kwargs)


class ResearchHelpGuideView(LoginRequiredMixin, TemplateView):
    template_name = 'research/help_guide.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'help'
        context['page_action'] = 'view'
        return context


class ResearchDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'research/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['recent_entries'] = ResearchEntry.objects.all().order_by('-created_at')[:5]
        context['categories'] = ResearchCategory.objects.all()[:10]
        context['sources'] = ResearchSource.objects.all()[:10]
        context['tags'] = ResearchTag.objects.all()[:10]
        context['authors'] = ResearchAuthor.objects.filter(is_favorite=True)[:5]
        context['transcripts'] = ResearchTranscript.objects.all().order_by('-created_at')[:5]
        context['syntheses'] = ResearchKnowledgeSynthesis.objects.filter(is_published=True).order_by('-updated_at')[:5]
        context['page_app'] = 'research'
        context['page_name'] = 'dashboard'
        context['page_action'] = 'view'
        return context


# Research Tag Views
class ResearchTagListView(LoginRequiredMixin, ListView):
    model = ResearchTag
    template_name = 'research/tag_list.html'
    context_object_name = 'tags'

    def get_queryset(self):
        return ResearchTag.objects.all().order_by('tag_type', 'name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'tag'
        context['page_action'] = 'list'
        return context


class ResearchTagCreateView(LoginRequiredMixin, CreateView):
    model = ResearchTag
    form_class = ResearchTagForm
    template_name = 'research/tag_form.html'
    success_url = reverse_lazy('research:tag_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Tag created successfully!')
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'tag'
        context['page_action'] = 'form'
        return context


class ResearchTagUpdateView(LoginRequiredMixin, UpdateView):
    model = ResearchTag
    form_class = ResearchTagForm
    template_name = 'research/tag_form.html'
    success_url = reverse_lazy('research:tag_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Tag updated successfully!')
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'tag'
        context['page_action'] = 'form'
        return context


class ResearchTagDeleteView(LoginRequiredMixin, DeleteView):
    model = ResearchTag
    template_name = 'research/tag_confirm_delete.html'
    success_url = reverse_lazy('research:tag_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Tag deleted successfully.')
        return super().delete(request, *args, **kwargs)


# Research Author Views
class ResearchAuthorListView(LoginRequiredMixin, ListView):
    model = ResearchAuthor
    template_name = 'research/author_list.html'
    context_object_name = 'authors'

    def get_queryset(self):
        return ResearchAuthor.objects.all().order_by('-is_favorite', 'name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'author'
        context['page_action'] = 'list'
        return context


class ResearchAuthorDetailView(LoginRequiredMixin, DetailView):
    model = ResearchAuthor
    template_name = 'research/author_detail.html'
    context_object_name = 'author'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        author = self.get_object()
        context['sources'] = author.sources.all()
        context['page_app'] = 'research'
        context['page_name'] = 'author'
        context['page_action'] = 'detail'
        return context


class ResearchAuthorCreateView(LoginRequiredMixin, CreateView):
    model = ResearchAuthor
    form_class = ResearchAuthorForm
    template_name = 'research/author_form.html'

    def get_success_url(self):
        return reverse('research:author_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Author created successfully!')
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'author'
        context['page_action'] = 'form'
        return context


class ResearchAuthorUpdateView(LoginRequiredMixin, UpdateView):
    model = ResearchAuthor
    form_class = ResearchAuthorForm
    template_name = 'research/author_form.html'

    def get_success_url(self):
        return reverse('research:author_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Author updated successfully!')
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'author'
        context['page_action'] = 'form'
        return context


class ResearchAuthorDeleteView(LoginRequiredMixin, DeleteView):
    model = ResearchAuthor
    template_name = 'research/author_confirm_delete.html'
    success_url = reverse_lazy('research:author_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Author deleted successfully.')
        return super().delete(request, *args, **kwargs)


# Research Transcript Views
class ResearchTranscriptListView(LoginRequiredMixin, ListView):
    model = ResearchTranscript
    template_name = 'research/transcript_list.html'
    context_object_name = 'transcripts'

    def get_queryset(self):
        return ResearchTranscript.objects.all().order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'transcript'
        context['page_action'] = 'list'
        return context


class ResearchTranscriptDetailView(LoginRequiredMixin, DetailView):
    model = ResearchTranscript
    template_name = 'research/transcript_detail.html'
    context_object_name = 'transcript'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'transcript'
        context['page_action'] = 'detail'
        return context


class ResearchTranscriptCreateView(LoginRequiredMixin, CreateView):
    model = ResearchTranscript
    form_class = ResearchTranscriptForm
    template_name = 'research/transcript_form.html'

    def get_success_url(self):
        return reverse('research:transcript_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Transcript created successfully!')
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'transcript'
        context['page_action'] = 'form'
        return context


class ResearchTranscriptUpdateView(LoginRequiredMixin, UpdateView):
    model = ResearchTranscript
    form_class = ResearchTranscriptForm
    template_name = 'research/transcript_form.html'

    def get_success_url(self):
        return reverse('research:transcript_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Transcript updated successfully!')
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'transcript'
        context['page_action'] = 'form'
        return context


class ResearchTranscriptDeleteView(LoginRequiredMixin, DeleteView):
    model = ResearchTranscript
    template_name = 'research/transcript_confirm_delete.html'
    success_url = reverse_lazy('research:transcript_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Transcript deleted successfully.')
        return super().delete(request, *args, **kwargs)


# Research Knowledge Synthesis Views
class ResearchKnowledgeSynthesisListView(LoginRequiredMixin, ListView):
    model = ResearchKnowledgeSynthesis
    template_name = 'research/synthesis_list.html'
    context_object_name = 'syntheses'

    def get_queryset(self):
        return ResearchKnowledgeSynthesis.objects.all().order_by('-updated_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'synthesis'
        context['page_action'] = 'list'
        return context


class ResearchKnowledgeSynthesisDetailView(LoginRequiredMixin, DetailView):
    model = ResearchKnowledgeSynthesis
    template_name = 'research/synthesis_detail.html'
    context_object_name = 'synthesis'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        synthesis = self.get_object()
        context['source_entries'] = synthesis.source_entries.all()
        context['plants'] = synthesis.plants.all()
        context['perennial_plants'] = synthesis.perennial_plants.all()
        context['cpoi_stages'] = synthesis.cpoi_stages.all()
        context['page_app'] = 'research'
        context['page_name'] = 'synthesis'
        context['page_action'] = 'detail'
        return context


class ResearchKnowledgeSynthesisCreateView(LoginRequiredMixin, CreateView):
    model = ResearchKnowledgeSynthesis
    form_class = ResearchKnowledgeSynthesisForm
    template_name = 'research/synthesis_form.html'

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, 'Knowledge synthesis created successfully!')
        return response

    def get_success_url(self):
        return reverse('research:synthesis_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'synthesis'
        context['page_action'] = 'form'
        return context


class ResearchKnowledgeSynthesisUpdateView(LoginRequiredMixin, UpdateView):
    model = ResearchKnowledgeSynthesis
    form_class = ResearchKnowledgeSynthesisForm
    template_name = 'research/synthesis_form.html'

    def get_success_url(self):
        return reverse('research:synthesis_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Knowledge synthesis updated successfully!')
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_app'] = 'research'
        context['page_name'] = 'synthesis'
        context['page_action'] = 'form'
        return context


class ResearchKnowledgeSynthesisDeleteView(LoginRequiredMixin, DeleteView):
    model = ResearchKnowledgeSynthesis
    template_name = 'research/synthesis_confirm_delete.html'
    success_url = reverse_lazy('research:synthesis_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Knowledge synthesis deleted successfully.')
        return super().delete(request, *args, **kwargs)
