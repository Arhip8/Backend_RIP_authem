import random
from datetime import datetime, timedelta
 
from django.contrib.auth import authenticate
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
 
from .serializers import *
 
def get_draft_transportation():
    return Transportation.objects.filter(status=1).first()
 
def get_user():
    return User.objects.filter(is_superuser=False).first()
 
def get_moderator():
    return User.objects.filter(is_superuser=True).first()
 
@api_view(["GET"])
def search_containers(request):
    container_name = request.GET.get("container_name", "")
 
    containers = Container.objects.filter(status=1)
 
    if container_name:
        containers = containers.filter(name__icontains=container_name)
 
    serializer = ContainersSerializer(containers, many=True)
    
    draft_transportation = get_draft_transportation()
 
    resp = {
        "containers": serializer.data,
        "containers_count": ContainerTransportation.objects.filter(transportation=draft_transportation).count() if draft_transportation else None,
        "draft_transportation": draft_transportation.pk if draft_transportation else None
    }
 
    return Response(resp)
 
@api_view(["GET"])
def get_container_by_id(request, container_id):
    if not Container.objects.filter(pk=container_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)
 
    container = Container.objects.get(pk=container_id)
    serializer = ContainerSerializer(container)
 
    return Response(serializer.data)
 
@api_view(["PUT"])
def update_container(request, container_id):
    if not Container.objects.filter(pk=container_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)
 
    container = Container.objects.get(pk=container_id)
 
    serializer = ContainerSerializer(container, data=request.data, partial=True)
 
    if serializer.is_valid(raise_exception=True):
        serializer.save()
 
    return Response(serializer.data)
 
@api_view(["POST"])
def create_container(request):
    serializer = ContainerSerializer(data=request.data, partial=False)
 
    serializer.is_valid(raise_exception=True)
 
    Container.objects.create(**serializer.validated_data)
 
    containers = Container.objects.filter(status=1)
    serializer = ContainerSerializer(containers, many=True)
 
    return Response(serializer.data)
 
@api_view(["DELETE"])
def delete_container(request, container_id):
    if not Container.objects.filter(pk=container_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)
 
    container = Container.objects.get(pk=container_id)
    container.status = 2
    container.save()
 
    containers = Container.objects.filter(status=1)
    serializer = ContainerSerializer(containers, many=True)
 
    return Response(serializer.data)
 
@api_view(["POST"])
def add_container_to_transportation(request, container_id):
    if not Container.objects.filter(pk=container_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)
 
    container = Container.objects.get(pk=container_id)
 
    draft_transportation = get_draft_transportation()
 
    if draft_transportation is None:
        draft_transportation = Transportation.objects.create()
        draft_transportation.owner = get_user()
        draft_transportation.date_created = timezone.now()
        draft_transportation.save()
 
    if ContainerTransportation.objects.filter(transportation=draft_transportation, container=container).exists():
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)
        
    item = ContainerTransportation.objects.create()
    item.transportation = draft_transportation
    item.container = container
    item.save()
 
    serializer = TransportationSerializer(draft_transportation)
    return Response(serializer.data["containers"])
 
@api_view(["POST"])
def update_container_image(request, container_id):
    if not Container.objects.filter(pk=container_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)
 
    container = Container.objects.get(pk=container_id)
 
    image = request.data.get("image")
    if image is not None:
        container.image = image
        container.save()
 
    serializer = ContainerSerializer(container)
 
    return Response(serializer.data)
 
@api_view(["GET"])
def search_transportations(request):
    status = int(request.GET.get("status", 0))
    date_formation_start = request.GET.get("date_formation_start")
    date_formation_end = request.GET.get("date_formation_end")
 
    transportations = Transportation.objects.exclude(status__in=[1, 5])
 
    if status > 0:
        transportations = transportations.filter(status=status)
 
    if date_formation_start and parse_datetime(date_formation_start):
        transportations = transportations.filter(date_formation__gte=parse_datetime(date_formation_start))
 
    if date_formation_end and parse_datetime(date_formation_end):
        transportations = transportations.filter(date_formation__lt=parse_datetime(date_formation_end))
 
    serializer = TransportationsSerializer(transportations, many=True)
 
    return Response(serializer.data)
 
@api_view(["GET"])
def get_transportation_by_id(request, transportation_id):
    if not Transportation.objects.filter(pk=transportation_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)
 
    transportation = Transportation.objects.get(pk=transportation_id)
    serializer = TransportationSerializer(transportation, many=False)
 
    return Response(serializer.data)
 
@api_view(["PUT"])
def update_transportation(request, transportation_id):
    if not Transportation.objects.filter(pk=transportation_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)
 
    transportation = Transportation.objects.get(pk=transportation_id)
    serializer = TransportationSerializer(transportation, data=request.data, partial=True)
 
    if serializer.is_valid():
        serializer.save()
 
    return Response(serializer.data)
 
@api_view(["PUT"])
def update_status_user(request, transportation_id):
    if not Transportation.objects.filter(pk=transportation_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)
 
    transportation = Transportation.objects.get(pk=transportation_id)
 
    if transportation.status != 1:
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)
 
    transportation.status = 2
    transportation.date_formation = timezone.now()
    transportation.save()
 
    serializer = TransportationSerializer(transportation, many=False)
 
    return Response(serializer.data)
 
def random_date():
    now = datetime.now(tz=timezone.utc)
    return now + timedelta(random.uniform(-1, 0) * 100)
 
@api_view(["PUT"])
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
        transportation.date = random_date().date()
 
    transportation.date_complete = timezone.now()
    transportation.status = request_status
    transportation.moderator = get_moderator()
    transportation.save()
 
    return Response(status=status.HTTP_200_OK)
 
@api_view(["DELETE"])
def delete_transportation(request, transportation_id):
    if not Transportation.objects.filter(pk=transportation_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)
 
    transportation = Transportation.objects.get(pk=transportation_id)
 
    if transportation.status != 1:
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)
 
    transportation.status = 5
    transportation.save()
 
    serializer = TransportationSerializer(transportation, many=False)
 
    return Response(serializer.data)
 
@api_view(["DELETE"])
def delete_container_from_transportation(request, transportation_id, container_id):
    if not ContainerTransportation.objects.filter(transportation_id=transportation_id, container_id=container_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)
 
    item = ContainerTransportation.objects.get(transportation_id=transportation_id, container_id=container_id)
    item.delete()
 
    items = ContainerTransportation.objects.filter(transportation_id=transportation_id)
    data = [ContainerItemSerializer(item.container, context={"count": item.count}).data for item in items]
 
    return Response(data, status=status.HTTP_200_OK)
 
@api_view(["PUT"])
def update_container_in_transportation(request, transportation_id, container_id):
    if not ContainerTransportation.objects.filter(container_id=container_id, transportation_id=transportation_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)
 
    item = ContainerTransportation.objects.get(container_id=container_id, transportation_id=transportation_id)
 
    serializer = ContainerTransportationSerializer(item, data=request.data,  partial=True)
 
    if serializer.is_valid():
        serializer.save()
 
    return Response(serializer.data)
 
@api_view(["POST"])
def register(request):
    serializer = UserRegisterSerializer(data=request.data)
 
    if not serializer.is_valid():
        return Response(status=status.HTTP_409_CONFLICT)
 
    user = serializer.save()
 
    serializer = UserSerializer(user)
 
    return Response(serializer.data, status=status.HTTP_201_CREATED)
 
@api_view(["POST"])
def login(request):
    serializer = UserLoginSerializer(data=request.data)
 
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_401_UNAUTHORIZED)
 
    user = authenticate(**serializer.data)
    if user is None:
        return Response(status=status.HTTP_401_UNAUTHORIZED)
 
    serializer = UserSerializer(user)
 
    return Response(serializer.data, status=status.HTTP_200_OK)
 
@api_view(["POST"])
def logout(request):
    return Response(status=status.HTTP_200_OK)
 
@api_view(["PUT"])
def update_user(request, user_id):
    if not User.objects.filter(pk=user_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)
 
    user = User.objects.get(pk=user_id)
    serializer = UserSerializer(user, data=request.data, partial=True)
 
    if not serializer.is_valid():
        return Response(status=status.HTTP_409_CONFLICT)
 
    serializer.save()
 
    return Response(serializer.data)