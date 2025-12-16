import json

from user.redis import session_storage
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import AccessToken


def identity_user(request):
    auth_header = request.headers.get('Authorization', '')

    if not auth_header.startswith('Bearer'):
        return None

    token_str = auth_header.split(" ")[1]

    try:
        access_stoken = AccessToken(token_str)
        user_id = access_stoken['user_id']
        user_data = session_storage.get(f"useractiv_{user_id}")
        if user_data:
            user_dict = json.loads(user_data)
            user = User(**user_dict)
            return user
    except Exception:

        return None