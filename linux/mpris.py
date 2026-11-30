"""Expose the active WebKit audio element to Omarchy's media controls."""
import hashlib
import time

from gi.repository import Gio, GLib

ROOT = "org.mpris.MediaPlayer2"
PLAYER = ROOT + ".Player"
PATH = "/org/mpris/MediaPlayer2"
V = GLib.Variant
PROPERTIES = {
    ROOT: {"CanQuit":"b", "CanRaise":"b", "HasTrackList":"b", "Identity":"s", "DesktopEntry":"s", "SupportedUriSchemes":"as", "SupportedMimeTypes":"as"},
    PLAYER: {"PlaybackStatus":"s", "Rate":"d", "Metadata":"a{sv}", "Position":"x", "MinimumRate":"d", "MaximumRate":"d", "CanGoNext":"b", "CanGoPrevious":"b", "CanPlay":"b", "CanPause":"b", "CanSeek":"b", "CanControl":"b"},
}
METHODS = {
    ROOT: {"Raise": "", "Quit": ""},
    PLAYER: {"Next":"", "Previous":"", "Pause":"", "PlayPause":"", "Play":"", "Stop":"", "Seek":"x", "SetPosition":"ox"},
}


class MediaPlayer:
    def __init__(self, app):
        self.app = app
        self.bus = app.get_dbus_connection()
        self.started = time.monotonic()
        self.last = {}
        for interface, props in PROPERTIES.items():
            fields = "".join(f'<property name="{key}" type="{sig}" access="read"/>' for key, sig in props.items())
            for name, args in METHODS[interface].items():
                fields += f'<method name="{name}">' + "".join(f'<arg type="{sig}" direction="in"/>' for sig in args) + '</method>'
            if interface == PLAYER:
                fields += '<signal name="Seeked"><arg type="x"/></signal>'
            info = Gio.DBusNodeInfo.new_for_xml(f'<node><interface name="{interface}">{fields}</interface></node>')
            self.bus.register_object(PATH, info.interfaces[0], self.call, self.get, None)
        self.owner = Gio.bus_own_name_on_connection(self.bus, ROOT + ".lizhi", Gio.BusNameOwnerFlags.NONE, None, None)

    def position(self):
        state = self.app.state
        elapsed = time.monotonic() - self.started
        return int(min(state.get("duration", 0), state.get("position", 0) + elapsed * state.get("rate", 0)) * 1e6)

    def properties(self, interface):
        if interface == ROOT:
            return dict(CanQuit=True, CanRaise=True, HasTrackList=False, Identity="LiZhi", DesktopEntry="io.github.ZhaoPuEE.LiZhi", SupportedUriSchemes=[], SupportedMimeTypes=[])
        state = self.app.state
        track = state.get("track", "")
        skip = state.get("queueSize", 0) > 1
        metadata = {}
        if track:
            metadata = {"mpris:trackid":V("o", PATH + "/t" + hashlib.sha256(track.encode()).hexdigest()), "mpris:length":V("x", int(state["duration"] * 1e6)), "mpris:artUrl":V("s", state["cover"]), "xesam:title":V("s", state["title"]), "xesam:artist":V("as", ["李志"]), "xesam:album":V("s",state["album"])}
        return dict(PlaybackStatus="Playing" if state.get("playing") else "Paused" if track else "Stopped", Metadata=metadata, Rate=1., MinimumRate=1., MaximumRate=1., Position=self.position(), CanPlay=bool(track), CanPause=bool(track), CanSeek=bool(state.get("duration")), CanControl=True, CanGoPrevious=skip, CanGoNext=skip)

    def get(self, _bus, _sender, _path, interface, name):
        return V(PROPERTIES[interface][name], self.properties(interface)[name])

    def update(self):
        old_time = self.started
        self.started = time.monotonic()
        props = self.properties(PLAYER)
        pos = props.pop("Position")
        if self.last.get("Metadata") == props["Metadata"] and abs(pos - self.last_pos - (self.started-old_time)*self.last_rate*1e6) > 750000:
            self.bus.emit_signal(None, PATH, PLAYER, "Seeked", V("(x)", (pos,)))
        self.last_pos, self.last_rate = pos, self.app.state.get("rate", 0)
        changed = {k:V(PROPERTIES[PLAYER][k],v) for k,v in props.items() if self.last.get(k)!=v}
        self.last = props
        if changed:
            self.bus.emit_signal(None, PATH, "org.freedesktop.DBus.Properties", "PropertiesChanged", V("(sa{sv}as)", (PLAYER, changed, [])))

    def call(self, _bus, _sender, _path, interface, method, parameters, reply):
        state = self.app.state
        if interface == ROOT:
            (self.app.window.present if method == "Raise" else self.app.quit)()
        elif method in ("Play", "Pause", "PlayPause"):
            if method == "PlayPause" or (method == "Pause") == bool(state.get("playing")):
                self.app.command("toggle")
        elif method == "Stop":
            if state.get("playing"):
                self.app.command("toggle")
            self.app.command("seek", position=0, track=state.get("track", ""))
        elif method in ("Next", "Previous"):
            self.app.command(method.lower())
        elif method in ("Seek", "SetPosition") and state.get("duration"):
            args = parameters.unpack()
            if method == "Seek":
                self.app.command("seek", position=(self.position()+args[0])/1e6, track=state["track"])
            elif args[0] == self.properties(PLAYER)["Metadata"]["mpris:trackid"].unpack():
                self.app.command("seek", position=args[1]/1e6, track=state["track"])
        reply.return_value(None)
