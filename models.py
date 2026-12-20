import uuid
from decimal import Decimal
from django.conf import settings
from django.db import models

class FarmSection(models.Model):
    name = models.CharField(max_length=120, unique=True)
    active = models.BooleanField(default=True)
    def __str__(self): return self.name

class UserProfile(models.Model):
    ROLE_CHOICES = [
        ("ADMIN", "Administrator"), ("SUPERVISOR", "Farm supervisor"),
        ("SALES", "Sales supervisor"), ("ACCOUNTS", "Accounts officer"),
    ]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="farm_profile")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="SUPERVISOR")
    sections = models.ManyToManyField(FarmSection, blank=True, related_name="users")
    def __str__(self): return f"{self.user.username} ({self.role})"

class Worker(models.Model):
    name = models.CharField(max_length=160)
    phone = models.CharField(max_length=30, blank=True)
    sms_opt_in = models.BooleanField(default=False, help_text="Worker has agreed to receive SMS notifications.")
    whatsapp_opt_in = models.BooleanField(default=False, help_text="Worker has agreed to receive WhatsApp notifications.")
    daily_rate = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    section = models.ForeignKey(FarmSection, on_delete=models.PROTECT, related_name="workers")
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name

class Attendance(models.Model):
    STATUS = [("PRESENT", "Present"), ("ABSENT", "Absent"), ("LEAVE", "Leave")]
    worker = models.ForeignKey(Worker, on_delete=models.PROTECT, related_name="attendance")
    work_date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS, default="PRESENT")
    daily_wage = models.DecimalField(max_digits=10, decimal_places=2)
    overtime_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    overtime_note = models.CharField(max_length=255, blank=True)
    overtime_approved = models.BooleanField(default=False)
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    device_record_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["worker", "work_date"], name="unique_worker_attendance_day")]
    @property
    def payable_total(self):
        base = self.daily_wage if self.status == "PRESENT" else Decimal("0.00")
        extra = self.overtime_amount if self.overtime_approved else Decimal("0.00")
        return base + extra

class Commodity(models.Model):
    name = models.CharField(max_length=100, unique=True)
    active = models.BooleanField(default=True)
    def __str__(self): return self.name

class Sale(models.Model):
    commodity = models.ForeignKey(Commodity, on_delete=models.PROTECT)
    sale_date = models.DateField()
    quantity = models.DecimalField(max_digits=12, decimal_places=3)
    unit = models.CharField(max_length=30, default="kg")
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    buyer = models.CharField(max_length=160, blank=True)
    section = models.ForeignKey(FarmSection, on_delete=models.PROTECT)
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    device_record_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    @property
    def total(self): return self.quantity * self.unit_price

class FarmPlan(models.Model):
    STATUS = [("PLANNED", "Planned"), ("IN_PROGRESS", "In progress"), ("DONE", "Done"), ("CANCELLED", "Cancelled")]
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    section = models.ForeignKey(FarmSection, on_delete=models.PROTECT)
    scheduled_date = models.DateField()
    assigned_to = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default="PLANNED")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_plans")


class FarmPhoto(models.Model):
    section = models.ForeignKey(FarmSection, on_delete=models.CASCADE, related_name="photos")
    image = models.ImageField(upload_to="farm_photos/%Y/%m/")
    caption = models.CharField(max_length=200, blank=True)
    captured_at = models.DateTimeField(null=True, blank=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.section.name} - {self.caption or self.image.name}"


class NotificationCampaign(models.Model):
    CHANNELS = [("SMS", "SMS"), ("WHATSAPP", "WhatsApp")]
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    message = models.TextField(max_length=1600)
    channel = models.CharField(max_length=12, choices=CHANNELS)
    created_at = models.DateTimeField(auto_now_add=True)
    recipient_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.channel} campaign #{self.pk}"


class NotificationDelivery(models.Model):
    STATUSES = [("PENDING", "Pending"), ("SENT", "Sent"), ("FAILED", "Failed"), ("SKIPPED", "Skipped")]
    campaign = models.ForeignKey(NotificationCampaign, on_delete=models.CASCADE, related_name="deliveries")
    worker = models.ForeignKey(Worker, on_delete=models.PROTECT, related_name="notification_deliveries")
    destination = models.CharField(max_length=30)
    status = models.CharField(max_length=10, choices=STATUSES, default="PENDING")
    provider_message_id = models.CharField(max_length=120, blank=True)
    error_message = models.CharField(max_length=500, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["campaign", "worker"], name="unique_worker_campaign_delivery")]

    def __str__(self):
        return f"{self.worker.name}: {self.status}"
