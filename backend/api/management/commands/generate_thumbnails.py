from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand, CommandError

from api.models import Achievement, Certification, Project
from api.utils import generate_image_thumbnail_bytes, thumbnail_name_for

# (model, image field, thumbnail field) triples covered by this command.
TARGETS = [
    (Project, "image", "image_thumbnail"),
    (Certification, "image", "image_thumbnail"),
    (Achievement, "image", "image_thumbnail"),
]


class Command(BaseCommand):
    help = (
        "Generate downscaled WebP thumbnails (image_thumbnail) for models that "
        "have both an image and an image_thumbnail field. Skips instances that "
        "already have a thumbnail unless --regenerate is given."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--apply",
            action="store_true",
            help="Apply changes. Without this flag, the command runs in dry-run mode.",
        )
        parser.add_argument(
            "--regenerate",
            action="store_true",
            help="Recreate thumbnails even when one already exists (requires --apply).",
        )
        parser.add_argument(
            "--max-dimension",
            type=int,
            default=640,
            help="Longest side of the generated thumbnail in pixels. Default: 640.",
        )
        parser.add_argument(
            "--quality",
            type=int,
            default=80,
            help="WebP quality (1-100). Default: 80.",
        )

    def handle(self, *args, **options):
        apply_changes = options["apply"]
        regenerate = options["regenerate"]
        max_dimension = options["max_dimension"]
        quality = options["quality"]

        if max_dimension < 16:
            raise CommandError("--max-dimension must be at least 16")
        if quality < 1 or quality > 100:
            raise CommandError("--quality must be between 1 and 100")
        if regenerate and not apply_changes:
            raise CommandError("--regenerate requires --apply")

        mode_label = "APPLY" if apply_changes else "DRY-RUN"
        self.stdout.write(self.style.WARNING(f"Generating thumbnails in {mode_label} mode..."))

        stats = {"checked": 0, "no_image": 0, "missing_file": 0, "already_thumbed": 0, "would_generate": 0, "generated": 0, "errors": 0}

        for model, image_field, thumb_field in TARGETS:
            self.stdout.write(self.style.NOTICE(f"Processing model: {model.__name__}"))

            for instance in model.objects.exclude(**{f"{image_field}__isnull": True}).exclude(**{image_field: ""}).iterator():
                stats["checked"] += 1
                image_name = getattr(instance, image_field).name
                if not image_name:
                    stats["no_image"] += 1
                    continue

                existing_thumb = getattr(instance, thumb_field)
                if existing_thumb and existing_thumb.name and not regenerate:
                    stats["already_thumbed"] += 1
                    continue

                thumb_name = thumbnail_name_for(image_name)
                if existing_thumb and existing_thumb.name and existing_thumb.name != thumb_name:
                    # Keep the existing thumbnail location instead of leaving a stray file behind.
                    thumb_name = existing_thumb.name

                if not default_storage.exists(image_name):
                    stats["missing_file"] += 1
                    self.stdout.write(self.style.WARNING(f"Missing source file (skipped): {image_name}"))
                    continue

                if not apply_changes:
                    stats["would_generate"] += 1
                    continue

                try:
                    with default_storage.open(image_name, "rb") as source_file:
                        thumb_bytes = generate_image_thumbnail_bytes(source_file, max_dimension=max_dimension, quality=quality)

                    saved_name = default_storage.save(thumb_name, ContentFile(thumb_bytes))
                    model.objects.filter(pk=instance.pk).update(**{thumb_field: saved_name})
                    stats["generated"] += 1
                except Exception as exc:
                    stats["errors"] += 1
                    self.stdout.write(self.style.ERROR(f"Failed for {model.__name__}.{image_field} ({instance.pk}): {image_name} ({exc})"))

        self.stdout.write(self.style.SUCCESS("\nThumbnail summary:"))
        for key, value in stats.items():
            self.stdout.write(f"- {key}: {value}")

        if not apply_changes:
            self.stdout.write(self.style.WARNING("Dry-run complete. Re-run with --apply to execute changes."))
