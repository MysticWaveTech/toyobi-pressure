import json, time, random, threading
from http.server import HTTPServer, SimpleHTTPRequestHandler

STATE_FILE = "visual_nodes.json"
PORT = 8000
UPDATE_INTERVAL = 3

# Minimal random Toyobi engine
engine_state = {"tokens":["root"], "nodes":{"root":{"value":random.randint(1,5),"children":[]}}}

def propagate(node_id, depth=0, max_depth=5):
    node = engine_state["nodes"][node_id]
    if depth > max_depth: return

    # Random chance to create a child node
    if random.random() < 0.7:
        child_id = f"{node_id}_{depth}_{random.randint(0,99)}"
        child_value = max(0, node["value"] - random.randint(0,2))
        engine_state["nodes"][child_id] = {"value":child_value, "children":[]}
        node["children"].append(child_id)
        propagate(child_id, depth+1, max_depth)

def update_loop():
    while True:
        for token_id in engine_state["tokens"]:
            propagate(token_id)
        with open(STATE_FILE,"w") as f:
            json.dump([{"name":"root","value":engine_state["nodes"]["root"]["value"],
                        "children":[build_tree(c) for c in engine_state["nodes"]["root"]["children"]]}], f)
        time.sleep(UPDATE_INTERVAL)

def build_tree(node_id):
    node = engine_state["nodes"][node_id]
    return {"name":node_id,"value":node["value"],
            "children":[build_tree(c) for c in node["children"]]}

# Start engine loop in background
threading.Thread(target=update_loop, daemon=True).start()

# Serve visualize.html
handler = SimpleHTTPRequestHandler
httpd = HTTPServer(("", PORT), handler)
print(f"Serving at http://localhost:{PORT}/visualize.html")
httpd.serve_forever()