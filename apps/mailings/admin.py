from django.contrib import admin

from apps.mailings.models import ImportRun, MailingMessage


@admin.register(MailingMessage)
class MailingMessageAdmin(admin.ModelAdmin):
    list_display = (
        "external_id",
        "user_id",
        "email",
        "subject",
        "status",
        "sent_at",
        "created_at",
    )
    list_filter = ("status", "created_at", "sent_at")
    search_fields = ("external_id", "email", "subject")
    readonly_fields = ("created_at", "updated_at", "sent_at")


@admin.register(ImportRun)
class ImportRunAdmin(admin.ModelAdmin):
    list_display = (
        "file_name",
        "status",
        "processed_rows",
        "created_count",
        "skipped_count",
        "error_count",
        "started_at",
        "finished_at",
    )
    list_filter = ("status", "started_at", "finished_at")
    search_fields = ("file_name",)
    readonly_fields = ("started_at", "finished_at")
