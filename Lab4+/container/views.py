from django.utils import timezone
from django.db.models import F
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response

from app.permissions import * # 
from .serializers import *
from app.serializers import TransportationSerializer
from user.utils import identity_user
from app.models import ContainerTransportation, Transportation
from app.views import get_draft_transportation

@swagger_auto_schema(
    method='get',
    manual_parameters=[
        openapi.Parameter(
            'container_name',
            openapi.IN_QUERY,
            type=openapi.TYPE_STRING
        )
    ]
)
@api_view(["GET"])
def search_containers(request):
    container_name = request.GET.get("container_name", "")

    containers = Container.objects.filter(status=1)

    if container_name:
        containers = containers.filter(name__icontains=container_name)

    serializer = ContainersSerializer(containers, many=True)

    draft_transportation = get_draft_transportation(request)

    resp = {
        "containers": serializer.data,
        "containers_count": ContainerTransportation.objects.filter(transportation=draft_transportation).count() if draft_transportation else None,
        "draft_transportation_id": draft_transportation.pk if draft_transportation else None
    }

    return Response(resp)

@swagger_auto_schema(
    method='get',
    manual_parameters=[
        openapi.Parameter(
            'container_id', 
            openapi.IN_PATH, 
            description="ID контейнера",
            type=openapi.TYPE_INTEGER
        )
    ],
    responses={
        200: ContainerSerializer,
        404: 'Контейнер не найден'
    }
)
@api_view(["GET"])
def get_container_by_id(request, container_id):
    if not Container.objects.filter(pk=container_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)

    container = Container.objects.get(pk=container_id)
    serializer = ContainerSerializer(container)

    return Response(serializer.data)


@swagger_auto_schema(method='put', request_body=ContainerSerializer)
@api_view(["PUT"])
@permission_classes([IsModerator])
def update_container(request, container_id):
    if not Container.objects.filter(pk=container_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)

    container = Container.objects.get(pk=container_id)

    serializer = ContainerSerializer(container, data=request.data)

    if serializer.is_valid(raise_exception=True):
        serializer.save()

    return Response(serializer.data)


@swagger_auto_schema(method='POST', request_body=ContainerAddSerializer)
@api_view(["POST"])
@permission_classes([IsModerator])
@parser_classes((MultiPartParser,))
def create_container(request):
    serializer = ContainerAddSerializer(data=request.data)

    serializer.is_valid(raise_exception=True)

    Container.objects.create(**serializer.validated_data)

    containers = Container.objects.filter(status=1)
    serializer = ContainersSerializer(containers, many=True)

    return Response(serializer.data)


@api_view(["DELETE"])
@permission_classes([IsModerator])
def delete_container(request, container_id):
    if not Container.objects.filter(pk=container_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)

    container = Container.objects.get(pk=container_id)
    container.status = 2
    container.save()

    container = Container.objects.filter(status=1)
    serializer = ContainerSerializer(container, many=True)

    return Response(serializer.data)

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def add_container_to_transportation(request, container_id):
    if not Container.objects.filter(pk=container_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)

    container = Container.objects.get(pk=container_id)

    draft_transportation = get_draft_transportation(request)

    if draft_transportation is None:
        draft_transportation = Transportation.objects.create()
        draft_transportation.date_created = timezone.now()
        draft_transportation.owner = identity_user(request)
        draft_transportation.save()

    item = ContainerTransportation.objects.filter(transportation=draft_transportation, container=container)
    if item.exists():
        item.update(count = F('count') + 1)

    else:
        item = ContainerTransportation.objects.create()
        item.transportation = draft_transportation
        item.container = container
        item.count = 1
        item.save()

    serializer = TransportationSerializer(draft_transportation)
    return Response(serializer.data["containers"])


@swagger_auto_schema(
    method='post',
    manual_parameters=[
        openapi.Parameter('image', openapi.IN_FORM, type=openapi.TYPE_FILE),
    ]
)
@api_view(["POST"])
@permission_classes([IsModerator])
@parser_classes((MultiPartParser,))
def update_container_image(request, container_id):
    if not Container.objects.filter(pk=container_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)

    container = Container.objects.get(pk=container_id)

    image = request.data.get("image")

    if image is None:
        return Response(status.HTTP_400_BAD_REQUEST)

    container.image = image
    container.save()

    serializer = ContainerSerializer(container)

    return Response(serializer.data)