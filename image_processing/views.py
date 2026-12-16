from django.http import JsonResponse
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
