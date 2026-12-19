
from http.server import BaseHTTPRequestHandler, HTTPServer
import json

from handler import lambda_handler
import storage


class WarmWatchAPI(BaseHTTPRequestHandler):

    def send_json(self, status, data):
        response = json.dumps(data).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()
        self.wfile.write(response)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()

    def do_GET(self):
        if self.path == "/health":
            self.send_json(200, {"status": "healthy"})
            return

        if self.path == "/data":
            self.send_json(200, storage.get_all_data())
            return

        self.send_json(404, {"error": "Endpoint not found"})

    
    def do_POST(self):
        if self.path not in ["/analyze", "/checkin", "/alert-status"]:
            self.send_json(404, {"error": "Endpoint not found"})
            return

        try:
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length).decode("utf-8")
            request_data = json.loads(body)

            if self.path == "/alert-status":
                alert = storage.update_alert_status(
                    request_data.get("alert_id"),
                    request_data.get("status")
                )

                self.send_json(200, {
                    "message": "Alert status updated",
                    "alert": alert
                })
                return

            if self.path == "/checkin":
                request_data["record_checkin"] = True
                body = json.dumps(request_data)

            result = lambda_handler({"body": body}, None)

            response_data = json.loads(result["body"])
            self.send_json(result["statusCode"], response_data)

        except (ValueError, KeyError) as error:
            self.send_json(400, {"error": str(error)})

        except Exception as error:
            self.send_json(500, {"error": str(error)})


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), WarmWatchAPI)

    print("WarmWatch API running at http://127.0.0.1:8000")
    print("GET  /health")
    print("GET  /data")
    print("POST /analyze")
    print("POST /checkin")

    server.serve_forever()
