from rest_framework import serializers

from .models import *


class ContainersSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    def get_image(self, container):
        if container.image:
            return container.image.url.replace("minio", "localhost", 1)

        return "http://localhost:9000/images/default.png"

    class Meta:
        model = Container
        fields = ("id", "name", "status", "weight", "image")


class ContainerSerializer(ContainersSerializer):
    class Meta:
        model = Container
        fields = "__all__"


class ContainerAddSerializer(serializers.ModelSerializer):
    class Meta:
        model = Container
        fields = ("name", "description", "weight", "image")

class ContainerItemSerializer(ContainerSerializer):
    count = serializers.SerializerMethodField()

    def get_count(self, _):
        return self.context.get("count")

    class Meta:
        model = Container
        fields = ("id", "name", "status", "weight", "image", "count")