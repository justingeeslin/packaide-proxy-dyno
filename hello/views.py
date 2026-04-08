import os
import requests

from .models import Greeting
from django.shortcuts import render

from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt

UPSTREAM_URL = os.environ.get("UPSTREAM_URL")
UPSTREAM_API_KEY = os.environ.get("UPSTREAM_API_KEY")

# Create your views here.

def index(request):
    return render(request, "index.html")

@csrf_exempt
def proxy_view(request):
    if not UPSTREAM_URL:
        return JsonResponse({"error": "Missing upstream endpoint URL"}, status=500)
    if not UPSTREAM_API_KEY:
        return JsonResponse({"error": "Missing upstream API key"}, status=500)

    headers = {
        "Authorization": f"Bearer {UPSTREAM_API_KEY}",
        "Content-Type": request.headers.get("Content-Type", "application/json"),
    }

    try:
        resp = requests.request(
            method=request.method,
            url=UPSTREAM_URL,
            headers=headers,
            params=request.GET,
            data=request.body,
            timeout=60,
        )
    except requests.RequestException as e:
        return JsonResponse({"error": str(e)}, status=502)

    return HttpResponse(
        resp.content,
        status=resp.status_code,
        content_type=resp.headers.get("Content-Type", "application/json"),
    )