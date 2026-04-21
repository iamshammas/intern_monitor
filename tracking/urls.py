from django.urls import path
from . import views

urlpatterns = [
    path("", views.student_list, name="student_list"),
    path("fetch/<int:student_id>/", views.fetch_student_data, name="fetch_student"),
    path("ajax/fetch/<int:student_id>/", views.fetch_student_data_ajax, name="fetch_student_ajax"),
    path("bulk-fetch/", views.bulk_fetch, name="bulk_fetch"),
    path("defaulters/", views.defaulters_view, name="defaulters"),
    path("dashboard/", views.dashboard_view, name="dashboard"),
]