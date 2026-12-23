import json

import anthropic
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import connection
from rest_framework import viewsets
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import UserRateThrottle

from .models import Application, InterviewRound
from .serializers import ApplicationSerializer, RoundSerializer


class ApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = ApplicationSerializer

    def get_queryset(self):
        # Each user sees only their own rows
        return (Application.objects.filter(user=self.request.user)
                .select_related("company").prefetch_related("rounds").order_by("-created_at"))

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class RoundViewSet(viewsets.ModelViewSet):
    serializer_class = RoundSerializer

    def get_queryset(self):
        return InterviewRound.objects.filter(application__user=self.request.user)


@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    username = str(request.data.get("username", "")).strip()
    password = str(request.data.get("password", ""))
    if not username or len(username) > 150 or User.objects.filter(username=username).exists():
        return Response({"detail": "Choose a different username."}, status=400)
    try:
        validate_password(password)
        if len(password) < 8:
            raise ValidationError("Password needs at least 8 characters.")
    except ValidationError as e:
        return Response({"detail": " ".join(e.messages)}, status=400)
    user = User.objects.create_user(username=username, password=password)  # password is hashed
    return Response({"token": Token.objects.create(user=user).key}, status=201)


@api_view(["GET"])
def stats(request):
    # Raw SQL on purpose: learn this JOIN and GROUP BY. %s prevents SQL injection.
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT c.name, COUNT(a.id)
            FROM tracker_application a
            JOIN tracker_company c ON c.id = a.company_id
            WHERE a.user_id = %s
            GROUP BY c.name
            ORDER BY COUNT(a.id) DESC
        """, [request.user.id])
        return Response([{"company": n, "count": c} for n, c in cursor.fetchall()])


SCHEMA = {
    "type": "object",
    "properties": {
        "company": {"type": "string"},
        "role": {"type": "string"},
        "skills": {"type": "array", "items": {"type": "string"}},
        "eligibility": {"type": "string"},
        "deadline": {"type": "string"},
    },
    "required": ["company", "role", "skills", "eligibility", "deadline"],
    "additionalProperties": False,
}


@api_view(["POST"])
@throttle_classes([UserRateThrottle])
def extract(request):
    """LLM feature: turns a pasted job description into structured JSON."""
    text = str(request.data.get("text", ""))[:8000]
    if not text.strip():
        return Response({"detail": "Paste a job description first."}, status=400)
    try:
        message = anthropic.Anthropic().messages.create(
            model="claude-haiku-5-5",
            max_tokens=2000,
            system="Extract details from the job description. Use an empty string if not stated.",
            messages=[{"role": "user", "content": text}],
            output_config={"format": {"type": "json_schema", "schema": SCHEMA}},
        )
        reply = next(b.text for b in message.content if b.type == "text")
        return Response(json.loads(reply))
    except Exception:
        import logging
        logging.getLogger(__name__).exception("Extraction failed")
        return Response({"detail": "Could not read it. Check the server log."}, status=502)
