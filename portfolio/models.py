from django.db import models
from django.urls import reverse


class Project(models.Model):
    title = models.CharField("título", max_length=200)
    slug = models.SlugField(unique=True)
    location = models.CharField("ubicación", max_length=120, blank=True)
    year = models.PositiveSmallIntegerField("año", null=True, blank=True)
    typology = models.CharField("tipología", max_length=80, blank=True)
    summary = models.TextField("resumen", blank=True)
    cover = models.ImageField("portada", upload_to="covers/")
    published = models.BooleanField("publicado", default=True)
    order = models.PositiveIntegerField("orden", default=0)

    class Meta:
        ordering = ["order", "-year"]
        verbose_name = "proyecto"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("project_detail", args=[self.slug])


class Section(models.Model):
    class Layout(models.TextChoices):
        FULL = "full", "Imagen a todo ancho"
        SPLIT = "split", "Imagen y texto en dos columnas"
        TEXT = "text", "Solo texto"
        PAIR = "pair", "Dos imágenes"

    project = models.ForeignKey(Project, related_name="sections", on_delete=models.CASCADE)
    order = models.PositiveIntegerField("orden", default=0)
    layout = models.CharField("composición", max_length=10, choices=Layout.choices, default=Layout.FULL)
    heading = models.CharField("título", max_length=200, blank=True)
    text = models.TextField("texto", blank=True)
    image = models.ImageField("imagen", upload_to="sections/", blank=True)
    image2 = models.ImageField("segunda imagen", upload_to="sections/", blank=True)
    caption = models.CharField("pie de foto", max_length=200, blank=True)
    legacy_source_id = models.PositiveIntegerField(null=True, blank=True, unique=True, editable=False)

    class Meta:
        ordering = ["order"]
        verbose_name = "sección"
        verbose_name_plural = "secciones"

    def __str__(self):
        return self.heading or f"Sección {self.order}"
