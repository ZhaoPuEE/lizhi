#!/usr/bin/python
import json
import mimetypes
import os
from pathlib import Path
import sys
from urllib.parse import unquote, urlsplit

# WebKitGTK can present an empty DMA-BUF surface on a software-only compositor.
if not any(Path("/dev/dri").glob("renderD*")):
    os.environ.setdefault("WEBKIT_DISABLE_DMABUF_RENDERER", "1")

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("WebKit2", "4.1")
gi.require_version("AyatanaAppIndicator3", "0.1")
from gi.repository import AyatanaAppIndicator3 as Indicator, Gio, GLib, Gtk, WebKit2

SHARE = Path("/usr/share/lizhi")
WEB = SHARE / "web"
APP_ID = "io.github.ZhaoPuEE.LiZhi"
sys.path.insert(0, str(SHARE))
from mpris import MediaPlayer


def asset(request):
    path = (WEB / (unquote(urlsplit(request.get_uri()).path).lstrip("/") or "index.html")).resolve()
    if path.is_relative_to(WEB) and path.is_file():
        stream = Gio.File.new_for_path(str(path)).read(None)
        request.finish(stream, path.stat().st_size, mimetypes.guess_type(path.name)[0] or "application/octet-stream")
    else:
        request.finish_error(GLib.Error.new_literal(Gio.io_error_quark(), "Missing asset", Gio.IOErrorEnum.NOT_FOUND))


class Player(Gtk.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID)
        self.window = None
        self.state = {}

    def do_activate(self):
        if self.window is not None:
            self.window.present()
            return
        self.window = Gtk.ApplicationWindow(application=self, title="LiZhi")
        self.window.set_default_size(1200, 780)
        self.window.connect("delete-event", self.close_window)
        self.window.set_icon_name(APP_ID)
        storage = WebKit2.WebsiteDataManager(
            base_data_directory=str(Path(GLib.get_user_data_dir()) / "lizhi" / "webkit"),
            base_cache_directory=str(Path(GLib.get_user_cache_dir()) / "lizhi" / "webkit"),
        )
        context = WebKit2.WebContext.new_with_website_data_manager(storage)
        context.register_uri_scheme("tauri", asset)
        security = context.get_security_manager()
        security.register_uri_scheme_as_secure("tauri")
        security.register_uri_scheme_as_cors_enabled("tauri")
        self.view = WebKit2.WebView.new_with_context(context)
        # Native tray/media-key commands are legitimate playback gestures too.
        self.view.get_settings().set_media_playback_requires_user_gesture(False)
        # An unaccelerated Wayland compositor may have no DRM render node.
        if not any(Path("/dev/dri").glob("renderD*")):
            self.view.get_settings().set_hardware_acceleration_policy(WebKit2.HardwareAccelerationPolicy.NEVER)
        manager = self.view.get_user_content_manager()
        manager.connect("script-message-received::lizhiMenuBar", self.snapshot)
        manager.register_script_message_handler("lizhiMenuBar")
        self.view.connect("decide-policy", self.navigation)
        self.window.add(self.view)
        self.menu = Gtk.Menu()
        def item(label, callback=None):
            widget = Gtk.MenuItem(label=label)
            self.menu.append(widget)
            if callback:
                widget.connect("activate", lambda _: callback())
            else:
                widget.set_sensitive(False)
            return widget
        self.title = item("LiZhi")
        item("打开播放器", self.window.present)
        self.toggle = item("播放", lambda: self.command("toggle"))
        self.prev = item("上一首", lambda: self.command("previous"))
        self.next = item("下一首", lambda: self.command("next"))
        item("退出", self.quit)
        self.menu.show_all()
        self.indicator = Indicator.Indicator.new("lizhi", "lizhi-symbolic", Indicator.IndicatorCategory.APPLICATION_STATUS)
        self.indicator.set_menu(self.menu)
        self.indicator.set_status(Indicator.IndicatorStatus.ACTIVE)
        self.media = MediaPlayer(self)
        self.view.load_uri("tauri://localhost/index.html?from=pake")
        self.window.show_all()
        self.view.grab_focus()

    def close_window(self, window, _event):
        # Only keep playing in the background if the shell has a tray host.
        bus = self.get_dbus_connection()
        try:
            owner = bus.call_sync("org.freedesktop.DBus", "/org/freedesktop/DBus",
                                  "org.freedesktop.DBus", "NameHasOwner",
                                  GLib.Variant("(s)", ("org.kde.StatusNotifierWatcher",)),
                                  None, Gio.DBusCallFlags.NONE, 500, None)
            if owner.unpack()[0]:
                window.hide()
                return True
        except GLib.Error:
            pass
        return False

    def navigation(self, view, decision, kind):
        if kind not in (WebKit2.PolicyDecisionType.NAVIGATION_ACTION, WebKit2.PolicyDecisionType.NEW_WINDOW_ACTION):
            return False
        uri = decision.get_navigation_action().get_request().get_uri()
        parts = urlsplit(uri)
        if parts.scheme == "tauri" and parts.netloc == "localhost":
            return False
        decision.ignore()
        if parts.scheme in ("http", "https") and decision.get_navigation_action().is_user_gesture():
            Gio.AppInfo.launch_default_for_uri(uri, None)
        return True

    def snapshot(self, manager, result):
        data = json.loads(result.get_js_value().to_json(0))
        self.state = data
        self.title.set_label(data.get("title") or "LiZhi")
        self.toggle.set_label("暂停" if data.get("playing") else "播放")
        self.toggle.set_sensitive(bool(data.get("track")))
        for widget in (self.prev, self.next):
            widget.set_sensitive(data.get("queueSize", 0) > 1)
        self.media.update()

    def command(self, action, **args):
        detail = json.dumps(dict(action=action, **args))
        js = "window.dispatchEvent(new CustomEvent('lizhi:menu-bar-command',{detail:" + detail + "}))"
        self.view.evaluate_javascript(js, -1, None, None, None, None, None)


if __name__ == "__main__":
    GLib.set_prgname(APP_ID)
    GLib.set_application_name("LiZhi")
    sys.exit(Player().run(sys.argv))
