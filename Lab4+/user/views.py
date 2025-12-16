import uuid
import json

from django.contrib.auth import authenticate
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from app.permissions import *
from user.redis import session_storage
from .serializers import *
from .utils import identity_user

@swagger_auto_schema(method='post', request_body=UserLoginSerializer)
@api_view(["POST"])
def login(request):
    serializer = UserLoginSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_401_UNAUTHORIZED)

    user = authenticate(**serializer.data)

    if user is None:
        return Response(status=status.HTTP_401_UNAUTHORIZED)

    refresh = RefreshToken.for_user(user)
    user_data = {
        'id': user.id,
        'username': user.username,
        'is_superuser': user.is_superuser
    }

    session_storage.set(f"useractiv_{user.id}", json.dumps(user_data))

    response = Response({
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "user": UserSerializer(user).data
    },
        status=status.HTTP_200_OK
    )

    return response


@swagger_auto_schema(method='post', request_body=UserRegisterSerializer)
@api_view(["POST"])
def register(request):
    serializer = UserRegisterSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(status=status.HTTP_409_CONFLICT)

    user = serializer.save()

    refresh = RefreshToken.for_user(user)
    user_data = {
        'id': user.id,
        'username': user.username,
        'is_superuser': user.is_superuser
    }

    session_storage.set(f"useractiv_{user.id}", json.dumps(user_data))

    response = Response({
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "user": UserSerializer(user).data
    },
        status=status.HTTP_200_OK
    )

    return response


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout(request):
    user = identity_user(request)
    session_storage.delete(f"useractiv_{user.id}")
    response = Response(status=status.HTTP_200_OK)
    return response


@swagger_auto_schema(method='PUT', request_body=UserProfileSerializer)
@api_view(["PUT"])
@permission_classes([IsAuthenticated])
def update_user(request, user_id):
    if not User.objects.filter(pk=user_id).exists():
        return Response(status=status.HTTP_404_NOT_FOUND)

    user = identity_user(request)

    if user.pk != user_id:
        return Response(status=status.HTTP_404_NOT_FOUND)

    serializer = UserSerializer(user, data=request.data, partial=True)
    if not serializer.is_valid():
        return Response(status=status.HTTP_409_CONFLICT)

    serializer.save()

    password = request.data.get("password", None)
    if password is not None and not user.check_password(password):
        user.set_password(password)
        user.save()

    return Response(serializer.data, status=status.HTTP_200_OK)