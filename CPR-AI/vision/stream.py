"""
CPR AI Vision System - Shared HTTP MJPEG Stream Broadcaster
Streams annotated OpenCV frames over HTTP (/video_feed and /snapshot.jpg)
so the web dashboard can display the live YOLO camera feed without browser webcam permissions.
"""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import cv2


class FrameBroadcaster:
    """Thread-safe holder for the latest annotated JPEG frame for HTTP MJPEG streaming."""

    def __init__(self):
        self._lock = threading.Lock()
        self._jpeg_bytes = None
        self._cond = threading.Condition(self._lock)

    def update(self, frame_bgr):
        ok, buf = cv2.imencode(".jpg", frame_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
        if ok:
            with self._cond:
                self._jpeg_bytes = buf.tobytes()
                self._cond.notify_all()

    def get_snapshot(self):
        with self._lock:
            return self._jpeg_bytes

    def wait_next(self, timeout=1.0):
        with self._cond:
            self._cond.wait(timeout=timeout)
            return self._jpeg_bytes


def start_mjpeg_server(port: int, broadcaster: FrameBroadcaster) -> ThreadingHTTPServer:
    """Starts a background HTTP MJPEG server exposing /video_feed, /snapshot.jpg, and /health."""

    class StreamHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            path = self.path.split("?")[0]
            if path == "/health":
                payload = json.dumps({
                    "status": "running",
                    "port": port,
                    "video_feed": f"/video_feed",
                    "snapshot": f"/snapshot.jpg",
                }).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(payload)
            elif path == "/":
                html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>CPR AI Vision - Stage 1 Live Camera</title>
  <style>
    body {{
      margin: 0;
      background: #09090b;
      color: #f4f4f5;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, monospace;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      min-height: 100vh;
      padding: 16px;
      box-sizing: border-box;
    }}
    .header {{
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 16px;
    }}
    .badge {{
      background: #059669;
      color: #fff;
      font-size: 11px;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 9999px;
      letter-spacing: 0.05em;
      text-transform: uppercase;
    }}
    h1 {{
      font-size: 18px;
      margin: 0;
      letter-spacing: -0.02em;
    }}
    .feed-container {{
      max-width: 960px;
      width: 100%;
      border-radius: 12px;
      overflow: hidden;
      border: 1px solid #27272a;
      box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.5);
      background: #18181b;
    }}
    img {{
      display: block;
      width: 100%;
      height: auto;
    }}
    .footer {{
      margin-top: 12px;
      font-size: 12px;
      color: #71717a;
      display: flex;
      gap: 16px;
    }}
    .footer a {{
      color: #10b981;
      text-decoration: none;
    }}
  </style>
</head>
<body>
  <div class="header">
    <span class="badge">● Live YOLO Feed</span>
    <h1>CPR Stage 1 — AI Vision Stream</h1>
  </div>
  <div class="feed-container">
    <img src="/video_feed" alt="CPR Live Camera Stream" />
  </div>
  <div class="footer">
    <span>Direct Stream: <a href="/video_feed">/video_feed</a></span>
    <span>Snapshot: <a href="/snapshot.jpg">/snapshot.jpg</a></span>
  </div>
</body>
</html>"""
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(html.encode("utf-8"))
            elif path == "/snapshot.jpg":
                jpg = broadcaster.get_snapshot()
                if not jpg:
                    self.send_error(503, "Camera frame not ready yet")
                    return
                self.send_response(200)
                self.send_header("Content-Type", "image/jpeg")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(jpg)
            elif path == "/video_feed":
                self.send_response(200)
                self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
                self.end_headers()
                try:
                    while True:
                        jpg = broadcaster.wait_next(timeout=1.5)
                        if not jpg:
                            continue
                        self.wfile.write(b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + jpg + b"\r\n")
                        self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError, OSError):
                    pass
            else:
                self.send_error(404, "Not found")

        def log_message(self, format, *args):
            pass

    server = ThreadingHTTPServer(("0.0.0.0", port), StreamHandler)
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    return server
