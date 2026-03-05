
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.core.exceptions import ValidationError

from .models import Department
from .models import Employee
from .serializers import DepartmentSerializer
from .serializers import EmployeeSerializer
from .serializers import DepartmentTreeSerializer


class DepartmentCreateView(generics.CreateAPIView):
    """
    Получить подразделение + дерево
    """

    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer


class DepartmentUpdateView(generics.UpdateAPIView):
    """
    Защита от циклов при перемещении
    """

    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    http_method_names = ["patch"]

    def perform_update(self, serializer):

        instance = serializer.instance
        new_parent = serializer.validated_data.get("parent")

        if new_parent:

            if new_parent == instance:
                raise ValidationError("Department cannot be parent of itself")

            parent = new_parent

            while parent:
                if parent == instance:
                    raise ValidationError("Cycle detected")
                parent = parent.parent

        serializer.save()


class EmployeeCreateView(generics.CreateAPIView):

    serializer_class = EmployeeSerializer

    def perform_create(self, serializer):

        department = get_object_or_404(Department, pk=self.kwargs["pk"])
        serializer.save(department=department)


class DepartmentDetailView(APIView):

    def get(self, request, pk):

        department = get_object_or_404(Department, pk=pk)

        depth = int(request.GET.get("depth", 1))
        depth = min(max(depth, 1), 5)

        include_employees = (
            request.GET.get("include_employees", "true").lower() == "true"
        )

        serializer = DepartmentTreeSerializer(
            department,
            context={
                "depth": depth,
                "current_depth": 1,
                "include_employees": include_employees,
            },
        )

        return Response(serializer.data)


class DepartmentDeleteView(APIView):

    @transaction.atomic
    def delete(self, request, pk):

        department = get_object_or_404(Department, pk=pk)

        mode = request.GET.get("mode")

        if mode == "cascade":
            department.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)

        if mode == "reassign":

            target_id = request.GET.get("reassign_to_department_id")

            if not target_id:
                return Response({"error": "reassign_to_department_id required"}, status=400)

            target = get_object_or_404(Department, pk=target_id)

            department.employees.update(department=target)

            department.delete()

            return Response(status=status.HTTP_204_NO_CONTENT)

        return Response({"error": "Invalid mode"}, status=400)
