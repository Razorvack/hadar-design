import io
import random

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw

from portfolio.models import Project, Section

PALETTES = {
    "dia": ((196, 213, 226), (240, 236, 226), (88, 92, 96), (44, 48, 52)),
    "atardecer": ((226, 178, 138), (246, 226, 200), (120, 98, 88), (52, 44, 44)),
    "bruma": ((208, 214, 214), (232, 234, 232), (140, 150, 150), (70, 78, 80)),
    "noche": ((28, 40, 62), (86, 100, 128), (22, 24, 30), (240, 206, 130)),
}


def render(seed, palette, size=(1800, 1000), tall=False):
    """Genera una imagen abstracta de un edificio (marcador de posición)."""
    rnd = random.Random(seed)
    w, h = (1200, 1500) if tall else size
    top, bottom, wall, glass = PALETTES[palette]
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / h
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    ground = int(h * 0.82)
    d.rectangle([0, ground, w, h], fill=tuple(int(c * 0.6) for c in wall))
    x = int(w * 0.06)
    while x < w * 0.94:
        bw = rnd.randint(int(w * 0.12), int(w * 0.28))
        bh = rnd.randint(int(h * 0.3), int(h * 0.7))
        shade = rnd.randint(-18, 18)
        col = tuple(max(0, min(255, c + shade)) for c in wall)
        d.rectangle([x, ground - bh, x + bw, ground], fill=col)
        fw = max(18, bw // 9)
        for fx in range(x + fw, x + bw - fw, fw * 2):
            for fy in range(ground - bh + fw, ground - fw * 2, fw * 2):
                if rnd.random() > 0.25:
                    d.rectangle([fx, fy, fx + fw, fy + fw * 1.4], fill=glass)
        x += bw + rnd.randint(0, int(w * 0.03))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=85)
    return ContentFile(buf.getvalue())


class Command(BaseCommand):
    help = "Crea un proyecto de ejemplo con secciones e imágenes de marcador."

    def handle(self, *args, **opts):
        Project.objects.filter(slug="casa-del-olivar").delete()
        p = Project(
            title="Casa del Olivar", slug="casa-del-olivar", location="Toledo",
            year=2024, typology="Vivienda unifamiliar", order=1,
            summary="Una vivienda de dos plantas que se despliega entre olivos centenarios. "
                    "El proyecto ordena la vida cotidiana en torno a un patio central y trabaja "
                    "con materiales locales: cal, ladrillo cocido y madera de roble.",
        )
        p.cover.save("casa-olivar.jpg", render(1, "dia", (2100, 900)), save=False)
        p.save()

        def sec(order, layout, img=None, img2=None, **kw):
            s = Section(project=p, order=order, layout=layout, **kw)
            if img:
                s.image.save(f"s{order}.jpg", render(*img[:2], tall=img[2] if len(img) > 2 else False), save=False)
            if img2:
                s.image2.save(f"s{order}b.jpg", render(*img2), save=False)
            s.save()

        sec(1, "split", (10, "bruma", True), heading="El lugar",
            text="La parcela asciende suavemente hacia el norte y conserva doce olivos.\n\n"
                 "Antes de dibujar nada, se midió la sombra de cada árbol a lo largo del año. "
                 "Esa huella decidió dónde podía apoyarse la casa y dónde debía dejar paso.",
            caption="Estado inicial de la parcela")
        sec(2, "full", (20, "dia"), heading="Un patio como centro",
            text="Todas las estancias se abren al patio, que funciona como salón exterior "
                 "durante ocho meses al año. Los muros de cal reflejan la luz hacia el interior.",
            caption="Fachada sur desde el olivar")
        sec(3, "pair", (30, "atardecer"), (31, "atardecer"),
            caption="Galería de acceso (izquierda) y cocina abierta al patio (derecha)")
        sec(4, "text", heading="Materiales",
            text="Estructura de muros de carga de ladrillo cocido, forjados de madera "
                 "contralaminada y carpinterías de roble sin tratar.\n\n"
                 "La envolvente reduce la demanda de energía en un 70 % respecto a una "
                 "vivienda convencional, sin necesidad de climatización activa en verano.")
        sec(5, "split", (40, "bruma", True), heading="Luz y sombra",
            text="Las lamas de madera de la cubierta filtran el sol de mediodía y dibujan "
                 "sobre el suelo una trama que cambia con las estaciones.",
            caption="Dormitorio principal, mañana de enero")
        sec(6, "full", (50, "noche"), heading="De noche",
            text="Al caer la tarde, el patio se convierte en una linterna. "
                 "La luz cálida de las estancias se proyecta sobre los olivos.",
            caption="Vista nocturna")
        self.stdout.write(self.style.SUCCESS("Proyecto de ejemplo creado: Casa del Olivar"))
