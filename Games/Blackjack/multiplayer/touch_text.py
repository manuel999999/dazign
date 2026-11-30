"""After reopening black-jack.fig, OpenPencil shows scrambled letters in text nodes until each
is touched (see CLAUDE.md, OpenPencil trap 2). This touches every text node on one page.
Usage: touch_text.py <document_id> <page_id>     e.g. touch_text.py tab-3 0:12
It closes its server session when done (the server keeps only a few)."""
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


def call(session, n, tool, args):
    data, _ = post({"jsonrpc": "2.0", "id": n, "method": "tools/call", "params": {"name": tool, "arguments": args}}, session)
    return json.loads(data["result"]["content"][0]["text"])


def text_ids(node, found):
    if node.get("type") == "TEXT":
        found.append(node["id"])
    for child in node.get("children", []):
        text_ids(child, found)


document, page = sys.argv[1], sys.argv[2]
session = None
try:
    _, session = post({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "touch-text", "version": "1"}}})
    post({"jsonrpc": "2.0", "method": "notifications/initialized"}, session)
    tree = call(session, 2, "get_page_tree", {"document_id": document, "page_id": page, "node_types": ["TEXT"]})
    ids = []
    text_ids(tree, ids)
    operations = [{"id": i, "props": {"auto_resize": "WIDTH_AND_HEIGHT"}} for i in ids]
    result = call(session, 3, "batch_update", {"document_id": document, "page_id": page, "operations": json.dumps(operations)})
    print(tree.get("page"), "- text nodes:", len(ids), "- touched:", result.get("updated"))
finally:
    if session:
        try:
            urllib.request.urlopen(urllib.request.Request(URL, method="DELETE", headers={"Mcp-Session-Id": session}), timeout=20).read()
            print("session closed")
        except Exception as e:
            print("closing failed:", e)
