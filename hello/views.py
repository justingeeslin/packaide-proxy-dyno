import os
import requests
import json
from .models import Greeting
from django.shortcuts import render

from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt

UPSTREAM_URL = os.environ.get("UPSTREAM_URL")
UPSTREAM_API_KEY = os.environ.get("UPSTREAM_API_KEY")

# Create your views here.

def index(request):
    return render(request, "index.html")

def cors(response):
    response["Access-Control-Allow-Origin"] = "*"
    response["Access-Control-Allow-Methods"] = "GET, POST, PUT, PATCH, DELETE, OPTIONS"
    response["Access-Control-Allow-Headers"] = "Content-Type"
    return response

@csrf_exempt
def proxy_view(request):
    if not UPSTREAM_URL:
        return cors(JsonResponse({"error": "Missing upstream endpoint URL"}, status=500))
    if not UPSTREAM_API_KEY:
        return cors(JsonResponse({"error": "Missing upstream API key"}, status=500))

    headers = {
        "Authorization": f"Bearer {UPSTREAM_API_KEY}",
        "Content-Type": "application/json"
    }

    try:
        json_input = json.loads(request.body)
    except json.JSONDecodeError:
        return cors(JsonResponse(
            {"error": "Invalid JSON"}, 
            status=200
        ))
    
    try:
        resp = requests.post(
            url=UPSTREAM_URL,
            headers=headers,
            json=json_input,
        )
    except requests.RequestException as e:
        return cors(JsonResponse({"error": str(e)}, status=502))

    print(f"Endpoint returned {resp.status_code}")
    
    if resp.status_code == 404:
        print("Endpoint returned 404")

    return cors(HttpResponse(
        resp.content,
        status=resp.status_code,
        content_type=resp.headers.get("Content-Type", "application/json"),
    ))