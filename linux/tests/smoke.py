"""Exercise the installed launcher and WebKit in a native headless Wayland session."""
import json
from pathlib import Path
import runpy
import subprocess
import sys

mod = runpy.run_path("/usr/bin/lizhi", run_name="lizhi_test_app")
Player, Gtk, GLib, WebKit2 = (mod[k] for k in ("Player","Gtk","GLib","WebKit2"))
script = Path("linux/tests/smoke.js").read_text()
app = Player()
passed = False

def finish(manager, result):
    global passed
    msg = result.get_js_value().to_string()
    print(msg, flush=True)
    passed = msg == "PASS"
    app.quit()

def keyboard(manager, result):
    key = result.get_js_value().to_string()
    if key.startswith("click:"):
        _, x, y = key.split(":")
        rect = app.window.get_allocation()
        assert 0 < float(x) < rect.width and 0 < float(y) < rect.height
        tree = json.loads(subprocess.check_output(["swaymsg", "-t", "get_tree"]))
        def window(node):
            if node.get("app_id") and node.get("name") == "LiZhi":
                return node
            return next((found for child in node["nodes"] + node["floating_nodes"] if (found := window(child))), None)
        leaf = window(tree)
        left, top = (leaf["rect"][k] + leaf["window_rect"][k] for k in ("x", "y"))
        offset_x, offset_y = app.view.translate_coordinates(app.window, 0, 0)
        print("click", leaf["rect"], leaf["window_rect"], (x,y), (offset_x,offset_y), flush=True)
        subprocess.run(["xdotool","mousemove",str(round(left+offset_x+float(x))),str(round(top+offset_y+float(y))),"click","1"],check=True)
    elif key == "Ctrl+k":
        subprocess.Popen(["xdotool", "key", "ctrl+k"])
    elif key in ("now-playing", "search"):
        capture = subprocess.Popen(["grim", "/tmp/lizhi-session/" + key + ".png"])
        def captured():
            if capture.poll() is None:
                return True
            app.view.evaluate_javascript("window.captured = " + json.dumps(key), -1, None, None, None, None, None)
            return False
        GLib.timeout_add(50, captured)
    elif key == "Pause":
        subprocess.Popen(["playerctl", "-p", "lizhi", "pause"])

def start(*_):
    view = app.view
    mgr = view.get_user_content_manager()
    for name, callback in [("finish",finish),("nativeTest",keyboard),("trace",lambda _, r: print(r.get_js_value().to_string(),flush=True))]:
        mgr.register_script_message_handler(name)
        mgr.connect("script-message-received::" + name, callback)
    def loaded(view, event):
        if event == WebKit2.LoadEvent.FINISHED:
            view.evaluate_javascript("(async()=>{" + script + "})().then(()=>window.webkit.messageHandlers.finish.postMessage('PASS')).catch(e=>window.webkit.messageHandlers.finish.postMessage(String(e)))", -1,None,None,None,None,None)
    view.connect("load-changed", loaded)

app.connect_after("activate",start)
app.run([])
sys.exit(0 if passed else 1)
