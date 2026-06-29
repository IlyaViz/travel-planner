from rest_framework.viewsets import ModelViewSet
from rest_framework.response import Response
from .models import Project, ProjectPlace
from .serializers import ProjectSerializer, ProjectPlaceSerializer
from .services import ProjectService, ProjectPlaceService
from .exceptions import (
    DeleteProjectWithVisitedPlaces,
    IncorrectNumberOfPlacesInProject,
    ProjectPlaceNotFound,
)


class ProjectViewSet(ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer

    filterset_fields = {
        "is_completed": ["exact"],
        "start_date": ["exact", "gte", "lte"],
        "name": ["exact", "icontains"],
        "description": ["exact", "icontains"],
    }

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            project = ProjectService.create_project(serializer.validated_data)
        except (IncorrectNumberOfPlacesInProject, ProjectPlaceNotFound) as e:
            return Response({"detail": str(e)}, status=400)

        serializer = self.get_serializer(project)

        return Response(serializer.data, status=201)

    def update(self, request, *args, **kwargs):
        return self._update_project(request, partial=False)

    def partial_update(self, request, *args, **kwargs):
        return self._update_project(request, partial=True)

    def destroy(self, request, *args, **kwargs):
        project = self.get_object()

        try:
            ProjectService.delete_project(project)
        except DeleteProjectWithVisitedPlaces as e:
            return Response({"detail": str(e)}, status=400)

        return Response(status=204)

    def _update_project(self, request, partial=False):
        project = self.get_object()

        serializer = self.get_serializer(project, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)

        try:
            updated_project = ProjectService.update_project(
                project, serializer.validated_data
            )
        except (IncorrectNumberOfPlacesInProject, ProjectPlaceNotFound) as e:
            return Response({"detail": str(e)}, status=400)

        serializer = self.get_serializer(updated_project)

        return Response(serializer.data)


class ProjectPlaceViewSet(ModelViewSet):
    queryset = ProjectPlace.objects.all()
    serializer_class = ProjectPlaceSerializer

    filterset_fields = {
        "project": ["exact"],
        "is_visited": ["exact"],
        "external_id": ["exact"],
        "notes": ["exact", "icontains"],
    }

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            place = ProjectPlaceService.create_project_place(serializer.validated_data)
        except (IncorrectNumberOfPlacesInProject, ProjectPlaceNotFound) as e:
            return Response({"detail": str(e)}, status=400)

        serializer = self.get_serializer(place)

        return Response(serializer.data, status=201)

    def update(self, request, *args, **kwargs):
        return self._update_project_place(request, partial=False)

    def partial_update(self, request, *args, **kwargs):
        return self._update_project_place(request, partial=True)

    def destroy(self, request, *args, **kwargs):
        place = self.get_object()

        ProjectPlaceService.delete_project_place(place)

        return Response(status=204)

    def _update_project_place(self, request, partial=False):
        place = self.get_object()

        serializer = self.get_serializer(place, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)

        updated_place = ProjectPlaceService.update_project_place(
            place, serializer.validated_data
        )

        serializer = self.get_serializer(updated_place)

        return Response(serializer.data)
