from django.contrib import admin
from django.utils.html import format_html
from unfold.admin import ModelAdmin  # <--- Professional modern base class
from .models import (
    Goat, OperationalTask, LiveAlert, Breeding, HealthRecord,
    Expense, Sales, PasswordResetOTP, ChatMessage
)

# Custom Brand Headers
admin.site.site_header = "Kwagala Farm Admin"
admin.site.site_title = "Kwagala Farm"
admin.site.index_title = "Farm Management Portal"


@admin.register(Goat)
class GoatAdmin(ModelAdmin):
    list_display = ('tag_id', 'name', 'breed', 'weight', 'pregnancy_badge', 'gestation_days_remaining', 'date_added')
    list_filter = ('breed', 'is_pregnant', 'health_status')
    search_fields = ('tag_id', 'name')
    readonly_fields = ('gestation_days_remaining', 'date_added')

    @admin.display(description="Pregnancy Status")
    def pregnancy_badge(self, obj):
        if obj.is_pregnant:
            return format_html('<span class="px-2 py-1 text-xs font-semibold rounded-full bg-purple-100 text-purple-800 dark:bg-purple-900 dark:text-purple-200">Pregnant</span>')
        return format_html('<span class="px-2 py-1 text-xs font-semibold rounded-full bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-400">Open</span>')


@admin.register(OperationalTask)
class OperationalTaskAdmin(ModelAdmin):
    list_display = ('task_title', 'status_badge', 'assigned_to', 'created_at')
    list_filter = ('is_done', 'priority', 'created_at')
    search_fields = ('task_title', 'description')
    actions = ['mark_done']

    @admin.display(description="Status")
    def status_badge(self, obj):
        if obj.is_done:
            return format_html('<span class="px-2 py-1 text-xs font-medium rounded bg-emerald-100 text-emerald-800 dark:bg-emerald-900 dark:text-emerald-200">Completed</span>')
        return format_html('<span class="px-2 py-1 text-xs font-medium rounded bg-amber-100 text-amber-800 dark:bg-amber-900 dark:text-amber-200">Pending</span>')

    @admin.action(description='Mark selected tasks as done')
    def mark_done(self, request, queryset):
        updated = queryset.update(is_done=True)
        self.message_user(request, f"{updated} task(s) marked as done")


@admin.register(LiveAlert)
class LiveAlertAdmin(ModelAdmin):
    list_display = ('severity_badge', 'short_message', 'corresponding_task_title', 'active_badge', 'created_at')
    list_filter = ('is_active', 'severity', 'created_at')
    search_fields = ('display_message', 'corresponding_task_title')
    actions = ['convert_to_task']

    def short_message(self, obj):
        return (obj.display_message[:75] + '...') if len(obj.display_message) > 75 else obj.display_message
    short_message.short_description = 'Message'

    @admin.display(description="Severity")
    def severity_badge(self, obj):
        # Color codes based on your app's live alert urgency level
        severity = str(obj.severity).lower()
        if 'high' in severity or 'critical' in severity:
            return format_html('<span class="px-2 py-0.5 text-xs font-bold rounded bg-rose-100 text-rose-800 dark:bg-rose-950 dark:text-rose-300">CRITICAL</span>')
        elif 'warning' in severity or 'medium' in severity:
            return format_html('<span class="px-2 py-0.5 text-xs font-bold rounded bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300">WARNING</span>')
        return format_html('<span class="px-2 py-0.5 text-xs font-bold rounded bg-blue-100 text-blue-800 dark:bg-blue-950 dark:text-blue-300">INFO</span>')

    @admin.display(description="State")
    def active_badge(self, obj):
        if obj.is_active:
            return format_html('<span class="relative flex h-2 w-2 ml-3"><span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-rose-400 opacity-75"></span><span class="relative inline-flex rounded-full h-2 w-2 bg-rose-500"></span></span>')
        return format_html('<span class="text-xs text-slate-400 dark:text-slate-600">Cleared</span>')

    @admin.action(description='Convert selected alerts into Operational Tasks')
    def convert_to_task(self, request, queryset):
        created = 0
        for alert in queryset:
            OperationalTask.objects.create(
                task_title=alert.corresponding_task_title or (alert.display_message[:80]),
                description=alert.display_message,
            )
            alert.is_active = False
            alert.save()
            created += 1
        self.message_user(request, f"Converted {created} alert(s) into tasks and deactivated them")


@admin.register(Breeding)
class BreedingAdmin(ModelAdmin):
    list_display = ('mother', 'father_tag_id', 'breeding_date', 'expected_birth', 'kids_born')
    list_filter = ('breeding_date', 'expected_birth')
    search_fields = ('mother__tag_id', 'father_tag_id')


@admin.register(HealthRecord)
class HealthRecordAdmin(ModelAdmin):
    list_display = ('goat', 'treatment', 'date_administered')
    search_fields = ('goat__tag_id', 'treatment')


@admin.register(Expense)
class ExpenseAdmin(ModelAdmin):
    list_display = ('title', 'formatted_amount', 'category', 'date')
    list_filter = ('category', 'date')
    search_fields = ('title',)

    @admin.display(description="Amount")
    def formatted_amount(self, obj):
        return format_html('<span class="font-mono font-semibold text-rose-600 dark:text-rose-400">-{:,} UGX</span>', obj.amount)


@admin.register(Sales)
class SalesAdmin(ModelAdmin):
    list_display = ('goat', 'buyer_name', 'formatted_revenue', 'payment_method', 'date_sold')
    list_filter = ('payment_method', 'date_sold')
    search_fields = ('buyer_name', 'goat__tag_id')

    @admin.display(description="Revenue")
    def formatted_revenue(self, obj):
        return format_html('<span class="font-mono font-semibold text-emerald-600 dark:text-emerald-400">+{:,} UGX</span>', obj.amount_received)


@admin.register(PasswordResetOTP)
class PasswordResetOTPAdmin(ModelAdmin):
    list_display = ('user', 'formatted_otp', 'created_at', 'verification_status')
    list_filter = ('is_verified', 'created_at')
    readonly_fields = ('created_at',)

    @admin.display(description="Security PIN")
    def formatted_otp(self, obj):
        return format_html('<code class="bg-slate-100 dark:bg-slate-800 px-2 py-0.5 rounded text-sm tracking-widest font-mono text-indigo-600 dark:text-indigo-400">{}</code>', obj.otp_code)

    @admin.display(description="Status")
    def verification_status(self, obj):
        if obj.is_verified:
            return format_html('<span class="text-xs text-emerald-600 font-medium">✓ Verified</span>')
        return format_html('<span class="text-xs text-amber-500 font-medium">◌ Pending</span>')


@admin.register(ChatMessage)
class ChatMessageAdmin(ModelAdmin):
    list_display = ('sender', 'short_text', 'created_at')
    search_fields = ('sender__username', 'text')

    def short_text(self, obj):
        return (obj.text[:75] + '...') if len(obj.text) > 75 else obj.text
    short_text.short_description = 'Message'


    # Add this to the bottom of your admin.py file
from django.db.models import Sum
from datetime import datetime

def dashboard_callback(request, context):
    """
    Supplies the custom template variables needed to power the cards 
    and graphical analysis inside the upgraded admin portal dashboard.
    """
    # 1. Metric Cards Stats
    active_alerts_count = LiveAlert.objects.filter(is_active=True).count()
    pregnant_goats_count = Goat.objects.filter(is_pregnant=True).count()
    pending_tasks_count = OperationalTask.objects.filter(is_done=False).count()
    
    total_sales = Sales.objects.aggregate(total=Sum('amount_received'))['total'] or 0
    total_expenses = Expense.objects.aggregate(total=Sum('amount'))['total'] or 0
    net_profit = total_sales - total_expenses

    # 2. Activity Feed Content (Right side column)
    recent_activity = LiveAlert.objects.order_by('-created_at')[:5]

    # 3. Chart Data (Last 5 sales points for the line graph illustration)
    sales_records = Sales.objects.order_by('-date_sold')[:5]
    chart_labels = [sale.date_sold.strftime('%b %d') for sale in reversed(sales_records)] or ["No Data"]
    chart_data = [float(sale.amount_received) for sale in reversed(sales_records)] or [0]

    # Package data to inject directly into the HTML index file
    context.update({
        "kpis": {
            "alerts": active_alerts_count,
            "pregnant_goats": pregnant_goats_count,
            "pending_tasks": pending_tasks_count,
            "profit": f"{net_profit:,} UGX",
        },
        "recent_activity": recent_activity,
        "chart_labels": chart_labels,
        "chart_data": chart_data,
    })
    return context