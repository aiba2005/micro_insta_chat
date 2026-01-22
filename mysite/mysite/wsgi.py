from urllib.parse import parse_qs
from django.contrib.auth.models import AnonymousUser
from channels.middleware import BaseMiddleware
from rest_framework_simplejwt.tokens import UntypedToken
from rest_framework_simplejwt.backends import TokenBackend
from rest_framework_simplejwt.settings import api_settings
from django.conf import settings

class WSUser:
    def __init__(self, user_id: int):
        self.id = user_id
        self.is_authenticated = True

class JWTAuthMiddleware(BaseMiddleware):
    async def __call__(self, scope, receive, send):
        token = None

        qs = parse_qs(scope.get("query_string", b"").decode())
        if "token" in qs and qs["token"]:
            token = qs["token"][0]

        if not token:
            headers = dict(scope.get("headers", []))
            auth = headers.get(b"authorization", b"").decode()
            if auth.lower().startswith("bearer "):
                token = auth.split(" ", 1)[1].strip()

        if token:
            try:
                UntypedToken(token)
                backend = TokenBackend(
                    algorithm="HS256",
                    signing_key=settings.SECRET_KEY
                )
                decoded = backend.decode(token, verify=True)
                user_id = decoded.get(api_settings.USER_ID_CLAIM)
                scope["user"] = WSUser(int(user_id))
            except Exception:
                scope["user"] = AnonymousUser()
        else:
            scope["user"] = AnonymousUser()

        return await super().__call__(scope, receive, send)
