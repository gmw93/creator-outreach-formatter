import json
import csv
import io
import os
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = 8000
def csv_to_dict(csvData: str) -> list[dict]:
    csvRead = csv.DictReader(io.StringIO(csvData))
    return [r for r in csvRead if any(r.values())]
def get_templates() -> list[dict]:
    with open('templates.csv', mode='r', newline='', encoding='utf-8') as file:
        template_rows = csv_to_dict(file.read())
        return template_rows 
def format_handle(h):
    return f"@{(h or '').strip().lstrip('@')}"
def generate_draft(creator_rows: list[dict], template: dict, use_ai = False) -> list[dict]:
    draft = []
    for row in creator_rows:
        name = (row.get("name") or "Creator").strip()
        handle = format_handle(row.get("handle"))
        platform = (row.get("platform") or "social").strip()
        niche = (row.get("niche") or "content").strip()
        brand = (row.get("brand_match") or "a partner brand").strip()
        email = (row.get("email") or "No email listed").strip()
        try:
            views = f"{int(row.get('avg_views', 0)):,}"
        except ValueError:
            views = (row.get("avg_views") or "strong").strip()
        
        context = {
            "name": name,"email": email,"handle": handle,"platform": platform,
            "niche": niche,"views": views,"brand": brand,"hook": "",
        }
        if use_ai:
            context["hook"] = generate_ai_hook({"template_body": template["body"], "creator": context,})
        subject = template["subject"].format(**context)
        body = template["body"].replace("\\n", "\n").format(**context)
        while "\n\n\n" in body:
            body = body.replace("\n\n\n", "\n\n")
        draft_item = {
            "name": name, "email": email,"handle": f"{handle} ({platform})",
            "subject": subject,"body": body
        }
        draft.append(draft_item)
    return draft
def generate_ai_hook(data_item: dict):
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Server missing GEMINI_API_KEY.")
    SYSTEM_PROMPT = (
        "You write a tailored opening hook for an outreach email using the provided tone, "
        "subject, body, and creator details. Write strictly 2 sentences that flow naturally "
        "into the existing body without repeating what is already written."
    )
    payload = {
        "system_instruction": {
            "parts": [{"text": SYSTEM_PROMPT}]
        },
        "contents": [
            {
                "parts": [{"text": json.dumps(data_item)}]
            }
        ],
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result["candidates"][0]["content"]["parts"][0]["text"].strip()
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"AI HTTP {e.code}: {error_body}") from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"AI connection error: {e.reason}") from e
    except urllib.error.HTTPError as e:
        return f"[AI hook temporarily unavailable (HTTP {e.code}) — template draft ready]"
    except urllib.error.URLError:
        return "[AI hook offline — template draft ready]"

class OutreachHandler(BaseHTTPRequestHandler):
    def send_resp(self, status_code, contentType, body):
        self.send_response(status_code)
        self.send_header("Content-Type", contentType)
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))
    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            with open("index.html", "r", encoding="utf-8") as f:
                html_body = f.read()
            self.send_resp(200, "text/html; charset=utf-8", html_body)
        elif self.path == "/templates": 
            templates = get_templates() 
            response_data = [{"key": t["key"], "label": t["label"]} for t in templates]
            self.send_resp(200, "application/json; charset=utf-8", json.dumps(response_data))
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        if self.path == "/process":
            content_length = int(self.headers.get("Content-Length", 0))
            raw_body = self.rfile.read(content_length).decode("utf-8")
            payload = json.loads(raw_body)
            csv_txt = payload.get("csv_txt", "")
            creator_rows = csv_to_dict(csv_txt)
            selected_tone = payload.get("tone", "")
            ai_hook = payload.get("use_ai", False)
            
            templates = get_templates()
            
            drafts = []
            
            for temp in templates:
                if temp["label"] == selected_tone: 
                    drafts = (generate_draft(creator_rows, temp, ai_hook))
            print("Selected:", repr(selected_tone), "Drafts generated:", len(drafts))
            response_data = {
                "received": payload ,
                "count": len(drafts), 
                "drafts": drafts
            }
            self.send_resp(200, "application/json; charset=utf-8", json.dumps(response_data))
        else:
            self.send_error(404, "Not Found")


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", PORT), OutreachHandler)
    print(f"Server running at http://localhost:{PORT}")
    server.serve_forever()
