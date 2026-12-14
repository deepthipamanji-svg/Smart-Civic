from django.contrib import admin
from .models import Category, Complaint, StatusUpdate, Comment, Feedback

class Timeline(admin.TabularInline):
    model = StatusUpdate
    extra = 0
    readonly_fields = ("status", "remarks", "by", "created_at")
    can_delete = False
    def has_add_permission(self, request, obj=None):
        return False

@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "category", "area", "department", "status", "created_at")
    list_filter = ("status", "category", "department", "district", "created_at")
    search_fields = ("code", "title", "area")
    inlines = [Timeline]

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if not change or "status" in form.changed_data:
            obj.set_status(obj.status, request.user)

    def get_readonly_fields(self, request, obj=None):
        return ("citizen", "status") if obj else ("status",)

admin.site.register([Category, Comment, Feedback])
