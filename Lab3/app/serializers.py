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
    class Meta(ContainersSerializer.Meta):
        fields = "__all__"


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


class ContainerItemSerializer(ContainerSerializer):
    count = serializers.SerializerMethodField()

    def get_count(self, _):
        return self.context.get("count")

    class Meta:
        model = Container
        fields = ("id", "name", "status", "weight", "image", "count")


class ContainerTransportationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContainerTransportation
        fields = "__all__"


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'username', "is_superuser")


class UserRegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'password', 'username')
        write_only_fields = ('password',)
        read_only_fields = ('id',)

    def create(self, validated_data):
        user = User.objects.create(
            email=validated_data['email'],
            username=validated_data['username']
        )

        user.set_password(validated_data['password'])
        user.save()

        return user


class UserLoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=True)
    password = serializers.CharField(required=True)
