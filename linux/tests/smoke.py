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
    if key == "Ctrl+k":
        subprocess.Popen(["wtype", "-M", "ctrl", "-k", "k", "-m", "ctrl"])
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
