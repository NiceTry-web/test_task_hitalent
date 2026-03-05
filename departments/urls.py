
from django.urls import path

from .views import (
    DepartmentCreateView,
    DepartmentUpdateView,
    EmployeeCreateView,
    DepartmentDetailView,
    DepartmentDeleteView,
)

urlpatterns = [
    path("departments/", DepartmentCreateView.as_view()),
    path("departments/<int:pk>/", DepartmentDetailView.as_view()),
    path("departments/<int:pk>/update/", DepartmentUpdateView.as_view()),
    path("departments/<int:pk>/employees/", EmployeeCreateView.as_view()),
    path("departments/<int:pk>/delete/", DepartmentDeleteView.as_view()),
]
