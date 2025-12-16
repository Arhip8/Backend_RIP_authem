from rest_framework import serializers

from .models import *
from container.serializers import ContainerItemSerializer


class TransportationsSerializer(serializers.ModelSerializer):
    owner = serializers.StringRelatedField(read_only=True)
    moderator = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Transportation
        fields = "__all__"


class TransportationSerializer(TransportationsSerializer):
    containers = serializers.SerializerMethodField()

    def get_containers(self, transportation):
        items = ContainerTransportation.objects.filter(transportation=transportation)
        return [ContainerItemSerializer(item.container, context={"count": item.count}).data for item in items]


class ContainerTransportationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContainerTransportation
        fields = "__all__"


class UpdateTransportationStatusAdminSerializer(serializers.Serializer):
    status = serializers.IntegerField(required=True)