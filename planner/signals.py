from django.db.models.signals import post_save, post_delete, pre_delete
from django.dispatch import receiver
from django.core.exceptions import PermissionDenied

from .models import ProjectPlace, Project


@receiver([post_save, post_delete], sender=ProjectPlace)
def update_project_completion_status(sender, instance, **kwargs):
    project = instance.project

    total_places_count = project.places.count()
    unvisited_places_count = project.places.filter(is_visited=False).count()

    if total_places_count > 0 and unvisited_places_count == 0:
        project.is_completed = True
    else:
        project.is_completed = False

    project.save()


@receiver(pre_delete, sender=Project)
def forbid_deletion_if_any_place_visited(sender, instance, **kwargs):
    if instance.places.filter(is_visited=True).exists():
        raise PermissionDenied(
            "Cannot delete a project with visited places. Please unmark the places as visited before deleting the project."
        )
