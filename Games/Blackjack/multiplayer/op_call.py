"""Calls OpenPencil's MCP server over HTTP, and always closes its session (the server keeps
only a few). Usage: op.py <calls.json>  where the file is a list of {"tool": ..., "args": {...}};
an arg value {"file": path} is replaced by that file's text. Prints each result (cut short)."""
import json, sys, urllib.request

URL = "http://127.0.0.1:7600/mcp"

def post(body, session=None):
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if session:
        headers["Mcp-Session-Id"] = session
    req = urllib.request.Request(URL, json.dumps(body).encode(), headers)
    with urllib.request.urlopen(req, timeout=180) as r:
        text = r.read().decode()
        sid = r.headers.get("Mcp-Session-Id")
    data = None
    for line in text.splitlines():
        if line.startswith("data:"):
            data = json.loads(line[5:])
    if data is None and text.strip():
        data = json.loads(text)
    return data, sid

def main():
    calls = json.load(open(sys.argv[1]))
    session = None
    try:
        _, session = post({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
            "protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "mockup-import", "version": "1"}}})
        post({"jsonrpc": "2.0", "method": "notifications/initialized"}, session)
        for i, call in enumerate(calls):
            args = {k: (open(v["file"]).read() if isinstance(v, dict) and "file" in v else v) for k, v in call["args"].items()}
            data, _ = post({"jsonrpc": "2.0", "id": 10 + i, "method": "tools/call", "params": {"name": call["tool"], "arguments": args}}, session)
            out = json.dumps(data.get("result", data.get("error")))
            print(call["tool"], call.get("note", ""), "->", out[:400])
    finally:
        if session:
            req = urllib.request.Request(URL, method="DELETE", headers={"Mcp-Session-Id": session})
            try:
                urllib.request.urlopen(req, timeout=20).read()
                print("session closed")
            except Exception as e:
                print("closing failed:", e)

main()
