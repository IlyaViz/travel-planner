from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from .models import ProjectPlace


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
