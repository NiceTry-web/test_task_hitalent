
from rest_framework import serializers
from .models import Department, Employee


class EmployeeSerializer(serializers.ModelSerializer):

    class Meta:
        model = Employee
        fields = (
            "id",
            "full_name",
            "position",
            "hired_at",
            "created_at",
        )


class DepartmentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Department
        fields = (
            "id",
            "name",
            "parent",
            "created_at",
        )


class DepartmentTreeSerializer(serializers.ModelSerializer):
    """
    Сериализатор дерева подразделений
    """

    employees = serializers.SerializerMethodField()
    children = serializers.SerializerMethodField()

    class Meta:
        model = Department
        fields = (
            "id",
            "name",
            "created_at",
            "employees",
            "children",
        )

    def get_employees(self, obj):

        include = self.context.get("include_employees", True)

        if not include:
            return []

        employees = obj.employees.all().order_by("full_name")

        return EmployeeSerializer(employees, many=True).data

    def get_children(self, obj):

        depth = self.context.get("depth", 1)
        current_depth = self.context.get("current_depth", 1)

        if current_depth >= depth:
            return []

        children = obj.children.all()

        serializer = DepartmentTreeSerializer(
            children,
            many=True,
            context={
                "depth": depth,
                "current_depth": current_depth + 1,
                "include_employees": self.context.get("include_employees", True),
            },
        )

        return serializer.data
