from django.db import models


class Project(models.Model):
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=500, null=True, blank=True)
    start_date = models.DateField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class ProjectPlace(models.Model):
    project = models.ForeignKey(
        Project, on_delete=models.CASCADE, related_name="places"
    )
    external_id = models.IntegerField()
    notes = models.CharField(max_length=500, null=True, blank=True)
    is_visited = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["project", "external_id"], name="unique_project_place"
            )
        ]

    def __str__(self):
        return f"{self.project.name} - {self.external_id}"
