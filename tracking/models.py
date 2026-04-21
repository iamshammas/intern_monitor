from django.db import models

class Student(models.Model):
    name = models.CharField(max_length=100)
    # email = models.EmailField(unique=True)
    batch = models.CharField(max_length=50)

    leetcode_username = models.CharField(max_length=100)
    # linkedin_url = models.URLField()

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.batch})"

class WeeklyReport(models.Model):
    class Status(models.TextChoices):
        OK = "OK", "OK"
        NOT_OK = "NOT_OK", "Not OK"

    student = models.ForeignKey(Student, on_delete=models.CASCADE)

    week_start = models.DateField()  # Monday of the week
    total_solved = models.PositiveIntegerField(default=0)
    leetcode_count = models.PositiveIntegerField(default=0)
    # linkedin_posted = models.BooleanField(default=False)
    # linkedin_last_post_date = models.DateField(null=True, blank=True)

    status = models.CharField(max_length=10, choices=Status.choices)

    reason = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "week_start")
        indexes = [
        models.Index(fields=["week_start"]),
        ]

    def __str__(self):
        return f"{self.student.name} - {self.week_start}"