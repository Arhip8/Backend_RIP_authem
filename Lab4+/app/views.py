import random

from django.utils import timezone
from django.utils.dateparse import parse_datetime
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .permissions import *
from .serializers import *
from user.utils import identity_user


def get_draft_transportation(request):
    user = identity_user(request)

    if user is None:
        return None

    transportation = Transportation.objects.filter(owner=user).filter(status=1).first()

    return transportation

@swagger_auto_schema(
    method='get',
    manual_parameters=[
        openapi.Parameter(
            'status',
            openapi.IN_QUERY,
            type=openapi.TYPE_NUMBER
        ),
        openapi.Parameter(
            'date_formation_start',
            openapi.IN_QUERY,
            type=openapi.TYPE_STRING
        ),
        openapi.Parameter(
            'date_formation_end',
            openapi.IN_QUERY,
            type=openapi.TYPE_STRING
        )
    ]
)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def search_transportations(request):
    status_id = int(request.GET.get("status", 0))
    date_formation_start = request.GET.get("date_formation_start")
    date_formation_end = request.GET.get("date_formation_end")

    transportations = Transportation.objects.exclude(status__in=[1, 5]) # TODO проверить почему статус 1 исключается

    user = identity_user(request)
    if not user.is_superuser:
        transportations = transportations.filter(owner=user)

    if status_id > 0:
        transportations = transportations.filter(status=status_id)

    if date_formation_start and parse_datetime(date_formation_start):
        transportations = transportations.filter(date_formation__gte=parse_datetime(date_formation_start))

    if date_formation_end and parse_datetime(date_formation_end):
        transportations = transportations.filter(date_formation__lt=parse_datetime(date_formation_end))

    serializer = TransportationsSerializer(transportations, many=True)

    return Response(serializer.data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_transportation_by_id(request, transportation_id):
    user = identity_user(request)

    if not Transportation.objects.filter(pk=transportation_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)

    transportation = Transportation.objects.get(pk=transportation_id)

    if not user.is_superuser and transportation.owner != user:
        return Response(status=status.HTTP_404_NOT_FOUND)

    serializer = TransportationSerializer(transportation)

    return Response(serializer.data)


@swagger_auto_schema(method='put', request_body=TransportationSerializer)
@api_view(["PUT"])
@permission_classes([IsAuthenticated])
def update_transportation(request, transportation_id):
    user = identity_user(request)

    if not Transportation.objects.filter(pk=transportation_id, owner=user).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)

    transportation = Transportation.objects.get(pk=transportation_id)
    serializer = TransportationSerializer(transportation, data=request.data, partial=True)

    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)


@api_view(["PUT"])
@permission_classes([IsAuthenticated])
def update_status_user(request, transportation_id):
    user = identity_user(request)

    if not Transportation.objects.filter(pk=transportation_id, owner=user).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)

    transportation = Transportation.objects.get(pk=transportation_id)

    if transportation.status != 1:
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    transportation.status = 2
    transportation.date_formation = timezone.now()
    transportation.save()

    serializer = TransportationSerializer(transportation)

    return Response(serializer.data)


@swagger_auto_schema(method='put', request_body=UpdateTransportationStatusAdminSerializer)
@api_view(["PUT"])
@permission_classes([IsModerator])
def update_status_admin(request, transportation_id):
    if not Transportation.objects.filter(pk=transportation_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)

    request_status = int(request.data["status"])

    if request_status not in [3, 4]:
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    transportation = Transportation.objects.get(pk=transportation_id)

    if transportation.status != 2:
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    if request_status == 3:
        transportation.date = random.randint(1, 10)

    transportation.status = request_status
    transportation.date_complete = timezone.now()
    transportation.moderator = identity_user(request)
    transportation.save()

    serializer = TransportationSerializer(transportation)

    return Response(serializer.data)


@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def delete_transportation(request, transportation_id):
    user = identity_user(request)

    if not Transportation.objects.filter(pk=transportation_id, owner=user).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)

    transportation = Transportation.objects.get(pk=transportation_id)

    if transportation.status != 1:
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    transportation.status = 5
    transportation.save()

    return Response(status=status.HTTP_200_OK)


@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def delete_container_from_transportation(request, transportation_id, container_id):
    user = identity_user(request)

    if not Transportation.objects.filter(pk=transportation_id, owner=user).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)

    if not ContainerTransportation.objects.filter(transportation_id=transportation_id, container_id=container_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)

    item = ContainerTransportation.objects.get(transportation_id=transportation_id, container_id=container_id)
    item.delete()

    transportation = Transportation.objects.get(pk=transportation_id)

    serializer = TransportationSerializer(transportation)
    containers = serializer.data["containers"]

    return Response(containers)


@swagger_auto_schema(method='PUT', request_body=ContainerTransportationSerializer)
@api_view(["PUT"])
@permission_classes([IsAuthenticated])
def update_container_in_transportation(request, transportation_id, container_id):
    user = identity_user(request)

    if not Transportation.objects.filter(pk=transportation_id, owner=user).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)

    if not ContainerTransportation.objects.filter(container_id=container_id, transportation_id=transportation_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)

    item = ContainerTransportation.objects.get(container_id=container_id, transportation_id=transportation_id)

    serializer = ContainerTransportationSerializer(item, data=request.data, partial=True)

    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)
