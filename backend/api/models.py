import uuid
from decimal import Decimal

from ckeditor_uploader.fields import RichTextUploadingField
from django.db import models


class Tag(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)  # Changed to UUID
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Project(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    description = RichTextUploadingField(help_text="Full project details, including text, images, and code snippets.")
    image = models.ImageField(
        upload_to="projects/banners/",
        help_text="Main image for project preview/banner",
    )
    image_thumbnail = models.ImageField(
        upload_to="projects/banners/thumbs/",
        blank=True,
        null=True,
        help_text="Downscaled WebP copy of the banner for list/preview cards (auto-generated).",
    )
    project_url = models.URLField(blank=True, null=True)
    repo_url = models.URLField(blank=True, null=True)
    tags = models.ManyToManyField(Tag, related_name="projects", blank=True)
    display_order = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False, help_text="Select to show on homepage featured section")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["display_order", "-created_at"]
        verbose_name = "Project"
        verbose_name_plural = "Projects"

    def __str__(self):
        return self.title


# New model for additional project images (gallery)
class ProjectImage(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(Project, related_name="gallery_images", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="projects/gallery/")
    caption = models.CharField(max_length=255, blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order"]
        verbose_name = "Project Gallery Image"
        verbose_name_plural = "Project Gallery Images"

    def __str__(self):
        return f"{self.project.title} - {self.caption or self.image.name}"


class Publication(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=300)
    authors = models.CharField(max_length=500)
    conference = models.CharField(max_length=300)
    publication_url = models.URLField()
    published_date = models.DateField()
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "-published_date"]
        verbose_name = "Publication"
        verbose_name_plural = "Publications"

    def __str__(self):
        return self.title


class Certification(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    issuing_organization = models.CharField(max_length=200)
    credential_url = models.URLField(blank=True, null=True)
    issue_date = models.DateField()
    image = models.ImageField(upload_to="certifications/", blank=True, null=True)
    image_thumbnail = models.ImageField(
        upload_to="certifications/thumbs/",
        blank=True,
        null=True,
        help_text="Downscaled WebP copy of the image for list cards (auto-generated).",
    )
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "-issue_date"]
        verbose_name = "Certification"
        verbose_name_plural = "Certifications"

    def __str__(self):
        return self.name


class Achievement(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField()
    date = models.DateField()
    image = models.ImageField(upload_to="achievements/", blank=True, null=True)
    image_thumbnail = models.ImageField(
        upload_to="achievements/thumbs/",
        blank=True,
        null=True,
        help_text="Downscaled WebP copy of the image for list cards (auto-generated).",
    )
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "-date"]
        verbose_name = "Achievement"
        verbose_name_plural = "Achievements"

    def __str__(self):
        return self.title


class ContactMessage(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-sent_at"]
        verbose_name = "Contact Message"
        verbose_name_plural = "Contact Messages"

    def __str__(self):
        return f"Message from {self.name} ({self.email})"


class Resume(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    pdf_file = models.FileField(upload_to="resumes/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]
        verbose_name = "Resume"
        verbose_name_plural = "Resumes"

    def __str__(self):
        return self.title


class TotalVisitorCount(models.Model):
    """Stores the single, cumulative total of all site visitors."""

    # Use a fixed UUID to ensure only one row ever exists.
    id = models.UUIDField(primary_key=True, default=uuid.UUID("1a2b3c4d-e5f6-7890-1234-567890abcdef"), editable=False)
    count = models.PositiveIntegerField(default=0)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Total Visitor Count"
        verbose_name_plural = "Total Visitor Counts"

    def __str__(self):
        return f"Total Visitors: {self.count}"


class DailyVisitorCount(models.Model):
    """Stores the visitor count for a specific day."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField(unique=True)
    count = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["-date"]
        verbose_name = "Daily Visitor Count"
        verbose_name_plural = "Daily Visitor Counts"

    def __str__(self):
        return f"{self.date.strftime('%Y-%m-%d')}: {self.count} visitors"


class VisitorAnalytics(models.Model):
    """Stores per-visit metadata for traffic analysis in admin."""

    DEVICE_TYPE_CHOICES = (
        ("mobile", "Mobile"),
        ("tablet", "Tablet"),
        ("desktop", "Desktop/Laptop"),
        ("unknown", "Unknown"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    visitor_id = models.CharField(max_length=128, blank=True, default="", db_index=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True, db_index=True)
    country = models.CharField(max_length=120, default="Unknown", blank=True, db_index=True)
    device_type = models.CharField(max_length=20, choices=DEVICE_TYPE_CHOICES, default="unknown", db_index=True)
    user_agent = models.TextField(blank=True, default="")
    visited_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-visited_at"]
        verbose_name = "Visitor Analytics"
        verbose_name_plural = "Visitor Analytics"

    def __str__(self):
        return f"{self.ip_address or 'Unknown IP'} from {self.country} ({self.get_device_type_display()})"


class PageVisit(models.Model):
    """Stores a log of every page a visitor navigates to (does not affect counts)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    visitor_id = models.CharField(max_length=128, blank=True, default="", db_index=True)
    page = models.CharField(max_length=500)
    visited_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-visited_at"]
        verbose_name = "Page Visit"
        verbose_name_plural = "Page Visits"

    def __str__(self):
        return f"{self.page} ({self.visitor_id or 'anonymous'})"


class Experience(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company_name = models.CharField(max_length=200)
    job_title = models.CharField(max_length=200, blank=True)  # Added for resume content
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    is_current = models.BooleanField(default=False)
    work_details = models.TextField(help_text="Detailed description of responsibilities and achievements")
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["display_order", "-start_date"]
        verbose_name = "Professional Experience"
        verbose_name_plural = "Professional Experiences"

    def __str__(self):
        return f"{self.job_title} at {self.company_name}"


class ExperiencePhoto(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    experience = models.ForeignKey(Experience, related_name="photos", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="experience/memories/")
    caption = models.CharField(max_length=255, blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order"]
        verbose_name = "Experience Photo"
        verbose_name_plural = "Experience Photos"

    def __str__(self):
        return f"Photo for {self.experience.company_name} - {self.caption or self.image.name}"


class ChatSession(models.Model):
    """Represents a single, unique chat conversation."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Chat Session"
        verbose_name_plural = "Chat Sessions"

    def __str__(self):
        return f"Chat Session {self.id} on {self.created_at.strftime('%Y-%m-%d')}"


class ChatMessage(models.Model):
    """Represents a single message within a chat session."""

    SENDER_CHOICES = (
        ("user", "User"),
        ("bot", "Bot"),
    )
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(ChatSession, related_name="messages", on_delete=models.CASCADE)
    sender = models.CharField(max_length=4, choices=SENDER_CHOICES)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        verbose_name = "Chat Message"
        verbose_name_plural = "Chat Messages"

    def __str__(self):
        return f"{self.get_sender_display()} message at {self.created_at.strftime('%H:%M')}"


class LLMCostTracking(models.Model):
    """
    A single table to track LLM costs.
    It tracks the costs per chat session or background job (like index_content).
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.OneToOneField(
        ChatSession,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="cost_tracking",
        help_text="Linked for chat session costs",
    )
    job_name = models.CharField(max_length=255, null=True, blank=True, unique=True, help_text="Identifier for background jobs like index_content")

    # Operation details
    operation_type = models.CharField(max_length=50, choices=(("chat", "Chat Session"), ("embedding", "Embedding Job")), default="chat")
    model_name = models.CharField(max_length=255, default="unknown")

    # Usage for THIS session/job
    session_chat_tokens = models.PositiveIntegerField(default=0)
    session_embedding_tokens = models.PositiveIntegerField(default=0)
    session_total_tokens = models.PositiveIntegerField(default=0)

    session_chat_cost = models.DecimalField(max_digits=18, decimal_places=8, default=Decimal("0.0"))
    session_embedding_cost = models.DecimalField(max_digits=18, decimal_places=8, default=Decimal("0.0"))
    session_cost = models.DecimalField(max_digits=18, decimal_places=8, default=Decimal("0.0"))

    # Running Totals at the time of this record
    total_chat_cost = models.DecimalField(max_digits=18, decimal_places=8, default=Decimal("0.0"))
    total_embedding_cost = models.DecimalField(max_digits=18, decimal_places=8, default=Decimal("0.0"))
    total_cost = models.DecimalField(max_digits=18, decimal_places=8, default=Decimal("0.0"))

    total_chat_tokens = models.PositiveIntegerField(default=0)
    total_embedding_tokens = models.PositiveIntegerField(default=0)
    total_tokens = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        verbose_name = "LLM Cost Tracking"
        verbose_name_plural = "LLM Cost Tracking"

    def __str__(self):
        job_or_session = f"Session: {self.session.id}" if self.session else f"Job: {self.job_name}"
        return f"{self.get_operation_type_display()} | {job_or_session} | Cost: ${self.session_cost:.8f} | Total: ${self.total_cost:.8f}"
