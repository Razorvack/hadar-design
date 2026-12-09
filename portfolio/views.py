from django.shortcuts import get_object_or_404, render
from .models import Project


def project_list(request):
    projects = Project.objects.filter(published=True)
    return render(request, "portfolio/project_list.html", {"projects": projects})


def project_detail(request, slug):
    project = get_object_or_404(Project.objects.prefetch_related("sections"), slug=slug, published=True)
    return render(request, "portfolio/project_detail.html", {"project": project})
