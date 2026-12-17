from io import BytesIO

from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
from PIL import Image


@require_GET
def health(request):
    return JsonResponse({"status": "ok"})


@csrf_exempt
@require_POST
def resolution(request):
    upload = request.FILES.get("image")
    if upload is None:
        return JsonResponse({"error": "The image file is required."}, status=400)

    try:
        with Image.open(upload) as image:
            image.load()
            width, height = image.size
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        return JsonResponse(
            {"error": "The uploaded file is not a readable image."}, status=400
        )

    return JsonResponse({"width": width, "height": height})


@csrf_exempt
@require_POST
def grayscale(request):
    upload = request.FILES.get("image")
    if upload is None:
        return JsonResponse({"error": "The image file is required."}, status=400)

    try:
        with Image.open(upload) as image:
            gray = image.convert("L")
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        return JsonResponse(
            {"error": "The uploaded file is not a readable image."}, status=400
        )

    with gray, BytesIO() as output:
        gray.save(output, format="PNG")
        return HttpResponse(output.getvalue(), content_type="image/png")
