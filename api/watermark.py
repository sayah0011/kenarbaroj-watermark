from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from io import BytesIO
import os
import requests
from PIL import Image

LOGO_PATH = os.path.join(os.path.dirname(__file__), "..", "logo.png")

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        qs = parse_qs(urlparse(self.path).query)
        img_url = (qs.get("url") or [None])[0]

        if not img_url:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"Missing url parameter")
            return

        try:
            resp = requests.get(img_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
            resp.raise_for_status()
            base = Image.open(BytesIO(resp.content)).convert("RGBA")

            logo = Image.open(LOGO_PATH).convert("RGBA")
            target_w = max(90, int(base.width * 0.18))
            ratio = target_w / float(logo.width)
            target_h = int(logo.height * ratio)
            logo = logo.resize((target_w, target_h), Image.Resampling.LANCZOS)

            margin = max(12, int(base.width * 0.025))
            pos = (base.width - target_w - margin, base.height - target_h - margin)

            base.paste(logo, pos, logo)
            out = BytesIO()
            base.convert("RGB").save(out, format="JPEG", quality=88)
            data = out.getvalue()

            self.send_response(200)
            self.send_header("Content-Type", "image/jpeg")
            self.send_header("Cache-Control", "public, max-age=86400")
            self.end_headers()
            self.wfile.write(data)
        except Exception as e:
            self.send_response(502)
            self.end_headers()
            self.wfile.write(str(e).encode("utf-8"))
