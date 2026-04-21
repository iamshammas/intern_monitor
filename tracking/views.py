from django.shortcuts import render, get_object_or_404, redirect
from datetime import timedelta,date
from django.utils.timezone import now
from django.http import JsonResponse
from .models import Student, WeeklyReport
from .services import generate_weekly_data
from django.contrib import messages


def student_list(request):
    from datetime import timedelta
    from django.utils.timezone import now

    search = request.GET.get("search", "")
    batch = request.GET.get("batch", "")

    students = Student.objects.filter(is_active=True)

    if search:
        students = students.filter(name__icontains=search)

    if batch:
        students = students.filter(batch=batch)

    batches = Student.objects.values_list("batch", flat=True).distinct()

    today = now().date()
    week_start = today - timedelta(days=today.weekday())

    data = []

    for student in students:
        report = WeeklyReport.objects.filter(
            student=student,
            week_start=week_start
        ).first()

        data.append({
            "student": student,
            "report": report
        })

    return render(request, "tracking/student_list.html", {
        "data": data,
        "batches": batches,
        "selected_batch": batch,
        "search": search,
    })


def fetch_student_data(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    today = now().date()
    week_start = today - timedelta(days=today.weekday())

    data = generate_weekly_data(student, week_start)

    WeeklyReport.objects.update_or_create(
        student=student,
        week_start=week_start,
        defaults=data
    )

    return redirect("student_list")


def fetch_student_data_ajax(request, student_id):
    from datetime import timedelta
    from django.utils.timezone import now

    student = get_object_or_404(Student, id=student_id)

    today = now().date()
    week_start = today - timedelta(days=today.weekday())

    data = generate_weekly_data(student, week_start)

    report, _ = WeeklyReport.objects.update_or_create(
        student=student,
        week_start=week_start,
        defaults=data
    )

    return JsonResponse({
        "leetcode_count": report.leetcode_count,
        "linkedin_date": str(report.linkedin_last_post_date),
        "status": report.status,
        "reason": report.reason,
    })

def bulk_fetch(request):
    from datetime import timedelta
    from django.utils.timezone import now

    students = Student.objects.filter(is_active=True)

    today = now().date()
    week_start = today - timedelta(days=today.weekday())

    success_count = 0
    failed_students = []

    for student in students:
        try:
            data = generate_weekly_data(student, week_start)

            WeeklyReport.objects.update_or_create(
                student=student,
                week_start=week_start,
                defaults=data
            )

            success_count += 1

        except Exception as e:
            failed_students.append(f"{student.name} ({str(e)})")

    # ✅ messages (important for feedback)
    messages.success(request, f"{success_count} students updated successfully")

    if failed_students:
        messages.error(request, "Failed: " + ", ".join(failed_students))

    return redirect("student_list")


def defaulters_view(request):
    today = now().date()

    mode = request.GET.get("mode", "week")
    batch = request.GET.get("batch")

    students = Student.objects.filter(is_active=True)
    batches = Student.objects.values_list("batch", flat=True).distinct()

    # ✅ Always define week_start
    week_start_param = request.GET.get("week_start")

    try:
        week_start = date.fromisoformat(week_start_param) if week_start_param else None
    except:
        week_start = None

    reports = []

    # ✅ WEEK MODE (DB)
    if mode == "week":
        if not week_start:
            week_start = today - timedelta(days=today.weekday())

        qs = WeeklyReport.objects.filter(
            week_start=week_start,
            status="NOT_OK"
        ).select_related("student")

        if batch:
            qs = qs.filter(student__batch=batch)

        reports = [
            {
                "student": r.student,
                "data": {
                    "leetcode_count": r.leetcode_count,
                    "reason": r.reason,
                    "status": r.status
                }
            }
            for r in qs
        ]

    # ✅ 7 DAYS MODE (RECOMPUTE)
    else:
        start_date = today - timedelta(days=7)
        week_start = start_date  # for UI

        for student in students:
            if batch and student.batch != batch:
                continue

            try:
                data = generate_weekly_data(student, start_date)

                if data["status"] == "NOT_OK":
                    reports.append({
                        "student": student,
                        "data": data
                    })

            except Exception as e:
                # skip failed students (optional: log later)
                continue

    return render(request, "tracking/defaulters.html", {
        "reports": reports,
        "batches": batches,
        "selected_batch": batch,
        "selected_week": week_start,
        "mode": mode
    })

def dashboard_view(request):
    from datetime import timedelta
    from django.utils.timezone import now

    today = now().date()
    week_start = today - timedelta(days=today.weekday())

    reports = WeeklyReport.objects.filter(week_start=week_start).select_related("student")

    total = reports.count()
    ok_count = reports.filter(status="OK").count()
    not_ok_count = reports.filter(status="NOT_OK").count()

    # ✅ Top performers logic
    top_performers = reports.filter(
        leetcode_count__gte=3
    ).order_by(
        "-leetcode_count",
        "-total_solved"
    )[:5]

    return render(request, "tracking/dashboard.html", {
        "total": total,
        "ok_count": ok_count,
        "not_ok_count": not_ok_count,
        "week_start": week_start,
        "top_performers": top_performers
    })