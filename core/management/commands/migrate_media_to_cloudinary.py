import os
from pathlib import Path

from django.conf import settings
from django.core.exceptions import SuspiciousFileOperation
from django.core.files import File
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand, CommandError
from django.utils._os import safe_join

from core.models import Submit


class Command(BaseCommand):
    help = "Copy existing local item images to Cloudinary."

    def handle(self, *args, **options):
        if not settings.USE_CLOUDINARY or not os.environ.get("CLOUDINARY_URL"):
            raise CommandError("Set CLOUDINARY_URL before migrating media.")

        migrated = 0
        missing = []

        for item in Submit.objects.exclude(profile_pic="").iterator():
            name = item.profile_pic.name
            if default_storage.exists(name):
                continue

            try:
                source_path = Path(safe_join(settings.MEDIA_ROOT, name))
            except SuspiciousFileOperation as exc:
                raise CommandError(f"Invalid media path in database: {name}") from exc

            if not source_path.is_file():
                missing.append(name)
                continue

            with source_path.open("rb") as source:
                saved_name = default_storage.save(name, File(source, name=name))

            item.profile_pic.name = saved_name
            item.save(update_fields=["profile_pic"])
            migrated += 1

        self.stdout.write(f"Migrated {migrated} image(s) to Cloudinary.")
        if missing:
            missing_list = ", ".join(missing)
            raise CommandError(f"Local files were not found for: {missing_list}")
