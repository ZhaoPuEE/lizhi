import QtQuick
import Quickshell
import Quickshell.Services.SystemTray

ShellRoot {
    id: root
    property var item: SystemTray.items.values.find(entry => entry.id === "lizhi") || null
    QsMenuOpener { id: opener; menu: root.item ? root.item.menu : null }
    Timer {
        running: true
        repeat: true
        interval: 200
        onTriggered: {
            if (!root.item || !String(root.item.icon).split("?")[0].endsWith("-symbolic")) return;
            const rows = opener.children.values;
            const show = rows.find(row => row.text === "打开播放器");
            if (!show || !rows.some(row => row.text === "下一首")) return;
            show.triggered();
            console.log("LIZHI_TRAY_MENU_OK", root.item.icon);
            stop();
        }
    }
}
