from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase
from PIL import Image


class HealthTests(SimpleTestCase):
    def test_get_health_returns_ok(self):
        response = self.client.get("/health/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})


class ResolutionTests(SimpleTestCase):
    def test_returns_pixel_dimensions(self):
        buffer = BytesIO()
        with Image.new("RGB", (12, 7)) as image:
            image.save(buffer, format="PNG")
        upload = SimpleUploadedFile("sample.png", buffer.getvalue(), "image/png")

        response = self.client.post("/get/resolution", {"image": upload})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"width": 12, "height": 7})

    def test_rejects_missing_image(self):
        response = self.client.post("/get/resolution", {})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"error": "The image file is required."})

    def test_rejects_invalid_image(self):
        upload = SimpleUploadedFile("sample.png", b"not an image", "image/png")

        response = self.client.post("/get/resolution", {"image": upload})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json(), {"error": "The uploaded file is not a readable image."}
        )

    def test_rejects_get(self):
        response = self.client.get("/get/resolution")

        self.assertEqual(response.status_code, 405)
        self.assertEqual(response.headers["Allow"], "POST")


class GrayscaleTests(SimpleTestCase):
    def test_returns_grayscale_png_with_original_dimensions(self):
        with BytesIO() as buffer, Image.new("RGB", (3, 1)) as original:
            original.putdata([(255, 0, 0), (0, 255, 0), (0, 0, 255)])
            original.save(buffer, format="PNG")
            upload = SimpleUploadedFile("colors.png", buffer.getvalue(), "image/png")

        response = self.client.post("/convert/grayscale", {"image": upload})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["Content-Type"], "image/png")
        with Image.open(BytesIO(response.content)) as converted:
            self.assertEqual(converted.format, "PNG")
            self.assertEqual(converted.mode, "L")
            self.assertEqual(converted.size, (3, 1))
            self.assertEqual(
                [converted.getpixel((x, 0)) for x in range(3)], [76, 150, 29]
            )

    def test_rejects_missing_image(self):
        response = self.client.post("/convert/grayscale", {})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"error": "The image file is required."})

    def test_rejects_invalid_image(self):
        upload = SimpleUploadedFile("sample.png", b"not an image", "image/png")

        response = self.client.post("/convert/grayscale", {"image": upload})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json(), {"error": "The uploaded file is not a readable image."}
        )

    def test_rejects_get(self):
        response = self.client.get("/convert/grayscale")

        self.assertEqual(response.status_code, 405)
        self.assertEqual(response.headers["Allow"], "POST")
