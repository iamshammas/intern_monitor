from django.contrib import admin
from django.urls import path
from django.shortcuts import redirect
from django.utils.timezone import now
from django.utils.html import format_html
from datetime import timedelta

from .models import Student, WeeklyReport
from .services import generate_weekly_data


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("name", "batch", "fetch_button")

    # ✅ Proper clickable button
    def fetch_button(self, obj):
        return format_html(
            '<a class="button" href="{}">Fetch</a>',
            f"{obj.id}/fetch/"
        )
    fetch_button.short_description = "Action"

    # ✅ Custom URL
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                "<int:student_id>/fetch/",
                self.admin_site.admin_view(self.fetch_view),
                name="student-fetch",
            ),
        ]
        return custom_urls + urls

    # ✅ THIS WAS MISSING (your error)
    def fetch_view(self, request, student_id):
        student = Student.objects.get(id=student_id)

        today = now().date()
        week_start = today - timedelta(days=today.weekday())

        data = generate_weekly_data(student, week_start)

        WeeklyReport.objects.update_or_create(
            student=student,
            week_start=week_start,
            defaults=data
        )

        self.message_user(request, "Data fetched and stored successfully")
        return redirect("../")