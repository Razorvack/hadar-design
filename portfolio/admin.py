from django.contrib import admin
from .models import Project, Section


class SectionInline(admin.StackedInline):
    model = Section
    extra = 1


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "location", "year", "published", "order")
    list_editable = ("published", "order")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [SectionInline]
