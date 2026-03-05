
from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError


class Department(models.Model):
    """
    Модель подразделения.
    Позволяет строить иерархию через self.parent.
    """

    name = models.CharField(max_length=200)

    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="children"
    )

    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ("parent", "name")

    def clean(self):
        """
        Проверка:
        - нельзя сделать родителем самого себя
        - нельзя создать цикл в дереве
        """

        if self.parent_id == self.id:
            raise ValidationError("Department cannot be parent of itself")

        parent = self.parent

        while parent:
            if parent == self:
                raise ValidationError("Cycle detected in department tree")
            parent = parent.parent

    def save(self, *args, **kwargs):

        if self.name:
            self.name = self.name.strip()

        self.full_clean()

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Employee(models.Model):
    """
    Модель сотрудника.
    """

    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name="employees"
    )

    full_name = models.CharField(max_length=200)
    position = models.CharField(max_length=200)
    hired_at = models.DateField(null=True, blank=True)

    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.full_name
