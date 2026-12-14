from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models, transaction
from django.utils import timezone

User = settings.AUTH_USER_MODEL

def validate_size(f):
    if f.size > 5 * 1024 * 1024:
        raise ValidationError("Choose an image smaller than 5 MB.")

IMAGE_CHECKS = [FileExtensionValidator(["jpg", "jpeg", "png"]), validate_size]

class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)
    icon = models.CharField(max_length=40, help_text="Bootstrap Icons class")
    default_department = models.ForeignKey("departments.Department", null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name

class Complaint(models.Model):
    class Status(models.TextChoices):
        SUBMITTED = "submitted", "Submitted"
        REVIEW = "review", "Under Review"
        VERIFIED = "verified", "Verified"
        ASSIGNED = "assigned", "Assigned"
        PROGRESS = "progress", "Work In Progress"
        RESOLVED = "resolved", "Resolved"
        REJECTED = "rejected", "Rejected"

    code = models.CharField(max_length=20, unique=True, null=True, editable=False)
    citizen = models.ForeignKey(User, on_delete=models.PROTECT, related_name="complaints")
    title = models.CharField(max_length=150)
    description = models.TextField()
    photo = models.ImageField(upload_to="issues/%Y/%m", validators=IMAGE_CHECKS)
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    ai_category = models.ForeignKey(Category, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    ai_confidence = models.FloatField(null=True, blank=True)
    state = models.CharField(max_length=60)
    district = models.CharField(max_length=60)
    city = models.CharField(max_length=80)
    area = models.CharField(max_length=80)
    street = models.CharField(max_length=120, blank=True)
    landmark = models.CharField(max_length=120, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.SUBMITTED)
    department = models.ForeignKey("departments.Department", null=True, blank=True, on_delete=models.SET_NULL)
    resolution_photo = models.ImageField(upload_to="resolved/%Y/%m", blank=True, validators=IMAGE_CHECKS)
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["district", "area", "category"])]

    def __str__(self):
        return f"{self.code} {self.title}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.code:
            self.code = f"SCIR-{self.created_at.year}-{self.pk:06d}"
            type(self).objects.filter(pk=self.pk).update(code=self.code)

    @transaction.atomic
    def set_status(self, status, by, remarks=""):
        """Change status, record the timeline entry and notify the citizen."""
        if status == self.Status.REJECTED and not remarks.strip():
            raise ValidationError("Give a reason for rejecting the complaint.")
        self.status = status
        self.resolved_at = (self.resolved_at or timezone.now()) if status == self.Status.RESOLVED else None
        self.save()
        self.updates.create(status=status, remarks=remarks, by=by)
        self.citizen.notifications.create(
            complaint=self, message=f"{self.code}: {self.get_status_display()}. {remarks}".strip())

class StatusUpdate(models.Model):
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, related_name="updates")
    status = models.CharField(max_length=10, choices=Complaint.Status.choices)
    remarks = models.TextField(blank=True)
    by = models.ForeignKey(User, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

class Support(models.Model):
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, related_name="supports")
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["complaint", "user"], name="one_support")]

class Comment(models.Model):
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

class Feedback(models.Model):
    complaint = models.OneToOneField(Complaint, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField(blank=True)
