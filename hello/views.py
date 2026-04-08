from django.shortcuts import render

from .models import Greeting

import os
from urllib.parse import urljoin

import requests
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt

UPSTREAM_BASE_URL = os.environ.get("UPSTREAM_BASE_URL", "").rstrip("/") + "/"
UPSTREAM_API_KEY = os.environ.get("UPSTREAM_API_KEY", "")

# Create your views here.

def index(request):
    return render(request, "index.html")

@csrf_exempt
def proxy_view(request, path=""):
    if request.method == "OPTIONS":
        response = HttpResponse(status=204)
        response["Access-Control-Allow-Origin"] = os.environ.get("ALLOWED_ORIGIN", "*")
        response["Access-Control-Allow-Methods"] = "GET, POST, PUT, PATCH, DELETE, OPTIONS"
        response["Access-Control-Allow-Headers"] = "Content-Type"
        return response

    if not UPSTREAM_BASE_URL or not UPSTREAM_API_KEY:
        return JsonResponse({"error": "Missing upstream configuration"}, status=500)

    upstream_url = urljoin(UPSTREAM_BASE_URL, path)

    headers = {
        "Authorization": f"Bearer {UPSTREAM_API_KEY}",
    }

    content_type = request.headers.get("Content-Type")
    if content_type:
        headers["Content-Type"] = content_type

    try:
        upstream_response = requests.request(
            method=request.method,
            url=upstream_url,
            params=request.GET,
            headers=headers,
            data=request.body,
            timeout=60,
        )
    except requests.RequestException as exc:
        return JsonResponse(
            {"error": "Upstream request failed", "details": str(exc)},
            status=502,
        )

    response = HttpResponse(
        upstream_response.content,
        status=upstream_response.status_code,
        content_type=upstream_response.headers.get("Content-Type", "application/octet-stream"),
    )

    response["Access-Control-Allow-Origin"] = os.environ.get("ALLOWED_ORIGIN", "*")

    return response