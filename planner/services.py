from django.db import transaction
from django.db.models import Count, Q
from planner.models import Project, ProjectPlace
from .exceptions import (
    DeleteProjectWithVisitedPlaces,
    IncorrectNumberOfPlacesInProject,
    ProjectPlaceNotFound,
)
from .clients import ArticAPIClient


class ProjectService:
    @staticmethod
    def create_project(project_data):
        places_data = project_data.pop("places", [])

        if not 1 <= len(places_data) <= 10:
            raise IncorrectNumberOfPlacesInProject(
                "Cannot create a project with fewer than 1 or more than 10 places."
            )

        places_external_ids = [
            place_data.get("external_id") for place_data in places_data
        ]

        if len(ArticAPIClient.get_non_existing_places(places_external_ids)) > 0:
            raise ProjectPlaceNotFound("One or more places not found in the Artic API.")

        with transaction.atomic():
            project = Project.objects.create(**project_data)

            places_to_create = [
                ProjectPlace(project=project, **place_data)
                for place_data in places_data
            ]
            if places_to_create:
                ProjectPlace.objects.bulk_create(places_to_create)

            ProjectService.update_project_completion_status(project)

            return project

    @staticmethod
    def update_project(project: Project, project_data):
        places_data = project_data.pop("places", None)

        if places_data is not None and not 1 <= len(places_data) <= 10:
            raise IncorrectNumberOfPlacesInProject(
                "Cannot update a project with fewer than 1 or more than 10 places."
            )

        if places_data is not None:
            places_external_ids = [
                place_data.get("external_id") for place_data in places_data
            ]

            if len(ArticAPIClient.get_non_existing_places(places_external_ids)) > 0:
                raise ProjectPlaceNotFound(
                    "One or more places not found in the Artic API."
                )

        with transaction.atomic():
            locked_project = Project.objects.select_for_update().get(id=project.id)

            for attr, value in project_data.items():
                setattr(locked_project, attr, value)

            locked_project.save()

            if places_data is not None:
                existing_place_ids = {place.id for place in locked_project.places.all()}
                new_place_ids = {
                    place_data.get("id")
                    for place_data in places_data
                    if place_data.get("id")
                }

                places_to_delete = existing_place_ids - new_place_ids

                if places_to_delete:
                    ProjectPlace.objects.filter(
                        id__in=places_to_delete, project=locked_project
                    ).delete()

                places_to_create = []

                for place_data in places_data:
                    place_id = place_data.pop("id", None)

                    if place_id:
                        ProjectPlace.objects.filter(
                            id=place_id, project=locked_project
                        ).update(**place_data)
                    else:
                        places_to_create.append(
                            ProjectPlace(project=locked_project, **place_data)
                        )

                if places_to_create:
                    ProjectPlace.objects.bulk_create(places_to_create)

            ProjectService.update_project_completion_status(locked_project)

            return locked_project

    @staticmethod
    def update_project_completion_status(project: Project):
        counts = project.places.aggregate(
            total=Count("id"), visited=Count("id", filter=Q(is_visited=True))
        )

        total_places = counts["total"]
        visited_places = counts["visited"]

        if total_places > 0 and total_places == visited_places:
            project.is_completed = True
        else:
            project.is_completed = False

        project.save(update_fields=["is_completed"])

    @staticmethod
    def delete_project(project: Project):
        with transaction.atomic():
            locked_project = Project.objects.select_for_update().get(id=project.id)

            if locked_project.places.filter(is_visited=True).exists():
                raise DeleteProjectWithVisitedPlaces(
                    "Cannot delete a project with visited places. Please unmark the places as visited before deleting the project."
                )

            locked_project.delete()


class ProjectPlaceService:
    @staticmethod
    def create_project_place(place_data):
        project = place_data.pop("project")
        external_id = place_data.get("external_id")

        if len(ArticAPIClient.get_non_existing_places([external_id])) == 1:
            raise ProjectPlaceNotFound(
                f"Place with external_id {external_id} not found in the Artic API."
            )

        with transaction.atomic():
            locked_project = Project.objects.select_for_update().get(id=project.id)

            if locked_project.places.count() >= 10:
                raise IncorrectNumberOfPlacesInProject(
                    "Cannot add more than 10 places to a project."
                )

            project_place = ProjectPlace.objects.create(
                project=locked_project, **place_data
            )

            ProjectService.update_project_completion_status(locked_project)

            return project_place

    @staticmethod
    def update_project_place(project_place: ProjectPlace, place_data):
        place_data.pop("project", None)

        with transaction.atomic():
            locked_project = Project.objects.select_for_update().get(
                id=project_place.project.id
            )

            for attr, value in place_data.items():
                setattr(project_place, attr, value)

            project_place.save()

            ProjectService.update_project_completion_status(locked_project)

            return project_place

    @staticmethod
    def delete_project_place(project_place: ProjectPlace):
        with transaction.atomic():
            locked_project = Project.objects.select_for_update().get(
                id=project_place.project.id
            )

            project_place.delete()

            ProjectService.update_project_completion_status(locked_project)
