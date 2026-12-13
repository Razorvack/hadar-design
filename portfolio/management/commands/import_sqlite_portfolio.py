import sqlite3
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.core.files.storage import default_storage
from django.db import connections

from portfolio.models import Project, Section


class Command(BaseCommand):
    help = "Import portfolio records and their media from the local SQLite database."

    def add_arguments(self, parser):
        parser.add_argument(
            "--sqlite",
            default=str(settings.BASE_DIR / "db.sqlite3"),
            help="Path to the source SQLite database (defaults to db.sqlite3 in the project root).",
        )
        parser.add_argument(
            "--media-dir",
            default=str(settings.MEDIA_ROOT),
            help="Directory containing source media files (defaults to the project's media directory).",
        )

    def handle(self, *args, **options):
        source = Path(options["sqlite"]).expanduser().resolve()
        media_root = Path(options["media_dir"]).expanduser().resolve()
        if not source.is_file():
            raise CommandError(f"SQLite database not found: {source}")
        if connections["default"].vendor != "mongodb":
            raise CommandError("Configure MONGODB_URI first; the default database must be MongoDB Atlas.")
        if not settings.USE_R2:
            raise CommandError("Configure all R2_* variables first so imported media is stored persistently.")

        with sqlite3.connect(source) as sqlite_db:
            sqlite_db.row_factory = sqlite3.Row
            try:
                projects = sqlite_db.execute("SELECT * FROM portfolio_project ORDER BY id").fetchall()
                sections = sqlite_db.execute("SELECT * FROM portfolio_section ORDER BY id").fetchall()
            except sqlite3.Error as exc:
                raise CommandError(f"Could not read portfolio tables from {source}: {exc}") from exc

        project_ids = {}
        for row in projects:
            project, _ = Project.objects.update_or_create(
                slug=row["slug"],
                defaults={
                    "title": row["title"],
                    "location": row["location"],
                    "year": row["year"],
                    "typology": row["typology"],
                    "summary": row["summary"],
                    "published": bool(row["published"]),
                    "order": row["order"],
                },
            )
            self._copy_image(project.cover, row["cover"], media_root)
            project.save()
            project_ids[row["id"]] = project

        for row in sections:
            project = project_ids.get(row["project_id"])
            if project is None:
                self.stderr.write(self.style.WARNING(
                    f"Skipping section {row['id']}: source project {row['project_id']} is missing."
                ))
                continue
            section, _ = Section.objects.update_or_create(
                legacy_source_id=row["id"],
                defaults={
                    "project": project,
                    "order": row["order"],
                    "layout": row["layout"],
                    "heading": row["heading"],
                    "text": row["text"],
                    "caption": row["caption"],
                },
            )
            for field_name in ("image", "image2"):
                self._copy_image(getattr(section, field_name), row[field_name], media_root)
            section.save()

        self.stdout.write(self.style.SUCCESS(
            f"Imported {len(projects)} projects and {len(sections)} sections; media copied to R2."
        ))

    def _copy_image(self, image_field, source_name, source_root):
        if not source_name:
            image_field.name = ""
            return
        relative_name = Path(source_name).as_posix().lstrip("/")
        source_path = (source_root / relative_name).resolve()
        try:
            source_path.relative_to(source_root.resolve())
        except ValueError as exc:
            raise CommandError(f"Image path escapes media directory: {source_name}") from exc
        if not source_path.is_file():
            raise CommandError(f"Image file not found: {source_path}")

        if not default_storage.exists(relative_name):
            with source_path.open("rb") as image_file:
                default_storage.save(relative_name, ContentFile(image_file.read()))
        image_field.name = relative_name
