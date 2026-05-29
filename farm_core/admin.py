from django.contrib import admin
from .models import Goat, OperationalTask, LiveAlert, Breeding, HealthRecord, Expense, Sales

@admin.register(Goat)
class GoatAdmin(admin.ModelAdmin):
    list_display = ('tag_id', 'name', 'breed', 'weight', 'is_pregnant', 'gestation_days_remaining')
    list_filter = ('breed', 'is_pregnant')
    search_fields = ('tag_id', 'name')

@admin.register(OperationalTask)
class OperationalTaskAdmin(admin.ModelAdmin):
    list_display = ('task_title', 'is_done', 'assigned_to', 'created_at')
    list_filter = ('is_done',)

@admin.register(LiveAlert)
class LiveAlertAdmin(admin.ModelAdmin):
    list_display = ('display_message', 'is_active', 'created_at')

# --- NEW ADMINISTRATIVE REGISTRATIONS ---

@admin.register(Breeding)
class BreedingAdmin(admin.ModelAdmin):
    list_display = ('mother', 'father_tag_id', 'breeding_date', 'expected_birth', 'kids_born')
    list_filter = ('breeding_date', 'expected_birth')

@admin.register(HealthRecord)
class HealthRecordAdmin(admin.ModelAdmin):
    list_display = ('goat', 'treatment', 'date_administered')
    search_fields = ('goat__tag_id', 'treatment')

@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('title', 'amount', 'category', 'date')
    list_filter = ('category', 'date')

@admin.register(Sales)
class SalesAdmin(admin.ModelAdmin):
    list_display = ('goat', 'buyer_name', 'amount_received', 'payment_method', 'date_sold')
    list_filter = ('payment_method', 'date_sold')
    search_fields = ('buyer_name', 'goat__tag_id')