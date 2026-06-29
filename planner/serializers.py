from rest_framework import serializers
from .models import Project, ProjectPlace


class ProjectPlaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectPlace
        fields = ["id", "project", "external_id", "notes", "is_visited"]


class ProjectPlaceNestedSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectPlace
        fields = ["id", "project", "external_id", "notes", "is_visited"]
        read_only_fields = ["project"]


class ProjectSerializer(serializers.ModelSerializer):
    places = ProjectPlaceNestedSerializer(many=True, required=False)

    class Meta:
        model = Project
        fields = [
            "id",
            "name",
            "description",
            "start_date",
            "is_completed",
            "places",
        ]
        read_only_fields = ["is_completed"]
