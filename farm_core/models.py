from django.db import models
from django.contrib.auth.models import User

# 1. GOAT PROFILE MODEL
class Goat(models.Model):
    BREED_CHOICES = [
        ('Boer', 'Boer'),
        ('Kalahari', 'Kalahari'),
        ('Local', 'Local'),
        ('Savanna', 'Savanna'),
    ]

    tag_id = models.CharField(max_length=50, unique=True, help_text="RFID or physical ear tag string")
    name = models.CharField(max_length=100, blank=True)
    breed = models.CharField(max_length=50, choices=BREED_CHOICES, default='Local')
    weight = models.DecimalField(max_digits=5, decimal_places=2, help_text="Weight in kilograms (kg)")
    is_pregnant = models.BooleanField(default=False)
    breeding_date = models.DateField(null=True, blank=True, help_text="Required if pregnant to calculate gestation")
    gender = models.CharField(max_length=10, choices=[('Female', 'Female'), ('Male', 'Male')], default='Female')
    age = models.CharField(max_length=50, default='12 months')
    health_status = models.CharField(max_length=50, choices=[('Healthy', 'Healthy'), ('Stable', 'Stable'), ('Sick', 'Sick'), ('Under Treatment', 'Under Treatment')], default='Healthy')
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.tag_id} - {self.name if self.name else 'Unnamed'}"

    # Custom model property to calculate days remaining dynamically
    @property
    def gestation_days_remaining(self):
        if self.is_pregnant and self.breeding_date:
            import datetime
            gestation_period = datetime.timedelta(days=150) # Average goat gestation
            due_date = self.breeding_date + gestation_period
            remaining = (due_date - datetime.date.today()).days
            return max(0, remaining)
        return None


# 2. OPERATIONAL TASK MODEL
class OperationalTask(models.Model):
    task_title = models.CharField(max_length=255)
    is_done = models.BooleanField(default=False)
    description = models.TextField(blank=True, default='')
    priority = models.CharField(max_length=20, default='medium')
    created_at = models.DateTimeField(auto_now_add=True)
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, help_text="Worker account assigned to this task")

    def __str__(self):
        return f"{'[✓]' if self.is_done else '[ ]'} {self.task_title}"


# 3. LIVE ALERT TICKER MODEL
class LiveAlert(models.Model):
    display_message = models.TextField(help_text="The text that scrolls across the worker application")
    corresponding_task_title = models.CharField(max_length=255, help_text="The task generated if a worker clicks 'Convert to Task'")
    is_active = models.BooleanField(default=True, help_text="Toggle off to remove from the worker live feed ticker")
    severity = models.CharField(max_length=20, choices=[('critical', 'Critical'), ('warning', 'Warning'), ('info', 'Info')], default='info')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Alert: {self.display_message[:30]}..."
    
# 4. BREEDING LOG MODEL
class Breeding(models.Model):
    # Links directly to your Goat profile table
    mother = models.ForeignKey(Goat, on_delete=models.CASCADE, related_name="matings_as_mother")
    father_tag_id = models.CharField(max_length=50, help_text="Sire ear tag identifier")
    breeding_date = models.DateField()
    expected_birth = models.DateField(blank=True, null=True)
    kids_born = models.IntegerField(default=0)

    def save(self, *args, **kwargs):
        # Automatically calculate the expected birth date based on average 150-day gestation period!
        if self.breeding_date and not self.expected_birth:
            import datetime
            self.expected_birth = self.breeding_date + datetime.timedelta(days=150)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Mating: Dam {self.mother.tag_id} x Sire {self.father_tag_id}"


# 5. HEALTH AND MEDICAL LEDGER RECORD MODEL
class HealthRecord(models.Model):
    goat = models.ForeignKey(Goat, on_delete=models.CASCADE, related_name="health_history")
    treatment = models.CharField(max_length=255, help_text="e.g., Dewormer, Booster Vaccination")
    date_administered = models.DateField(auto_now_add=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"Medical: {self.treatment} for Goat {self.goat.tag_id}"


# 6. FARM EXPENSE TRACKER MODEL
class Expense(models.Model):
    CATEGORY_CHOICES = [
        ('FEED', 'Feed & Nutrition'),
        ('VET', 'Medical & Veterinary'),
        ('UPKEEP', 'Infrastructure & Upkeep'),
        ('UTILITIES', 'Water & Utilities'),
    ]
    title = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=12, decimal_places=2, help_text="Amount in UGX")
    date = models.DateField(auto_now_add=True)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='FEED')

    def __str__(self):
        return f"{self.title} - {self.amount} UGX"    
    
    # 7. FARM SALES AND REVENUE TRACKER MODEL
class Sales(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ('CASH', 'Cash Payment'),
        ('MOBILE_MONEY', 'Mobile Money (MTN/Airtel)'),
        ('BANK_TRANSFER', 'Bank Transfer'),
    ]
    
    # Links directly to the specific goat profile being sold
    goat = models.ForeignKey(Goat, on_delete=models.SET_NULL, null=True, blank=True, related_name="sale_record")
    buyer_name = models.CharField(max_length=255, blank=True, help_text="Name of the customer or purchasing entity")
    amount_received = models.DecimalField(max_digits=12, decimal_places=2, help_text="Sale price in UGX")
    payment_method = models.CharField(max_length=50, choices=PAYMENT_METHOD_CHOICES, default='CASH')
    date_sold = models.DateField(auto_now_add=True)
    notes = models.TextField(blank=True, help_text="Details regarding transportation or weight at sale window")

    def __str__(self):
        goat_tag = self.goat.tag_id if self.goat else "Batch/Other"
        return f"Sale: {goat_tag} - {self.amount_received} UGX"

import random
from django.utils import timezone
from datetime import timedelta

# 8. PASSWORD RESET OTP MODEL
class PasswordResetOTP(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reset_otps")
    otp_code = models.CharField(max_length=4)
    created_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)

    def is_valid(self):
        # The PIN is valid for exactly 15 minutes
        return timezone.now() < self.created_at + timedelta(minutes=15)

    @classmethod
    def generate_for_user(cls, user):
        # Clear out any old unused PINs for this user first
        cls.objects.filter(user=user).delete()
        # Generate a secure 4-digit numeric string code
        code = str(random.randint(1000, 9999))
        return cls.objects.create(user=user, otp_code=code)

    def __str__(self):
        return f"OTP for {self.user.email}: {self.otp_code}"        


# 9. PERSISTENT WORKSPACE CHAT MESSAGE MODEL
class ChatMessage(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name="chat_messages")
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender.username}: {self.text[:30]}"