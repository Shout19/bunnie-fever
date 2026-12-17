import QtQuick
import QtQuick.Window
import "../build"

// Shows only the look, with made-up data. Never locks, never asks PAM.
Window {
    id: w
    readonly property string shot: Qt.application.arguments.find(a => a.endsWith(".png")) || ""
    width: 1600; height: 900; visible: true; title: "bunnie-lock preview"; color: colors.base
    visibility: shot ? Window.FullScreen : Window.Windowed
    Scheme { id: colors }
    QtObject {
        id: demo
        property string user: "bunny"
        property url avatar: Qt.resolvedUrl("../build/images/star3.png")
        property date lockedSince: new Date(Date.now() - 14 * 60000)
        property string uptime: "up 1 h 12 min"
        property string message: ""
        property bool checking: false
        property int errors: 0
        property bool hasMusic: true
        property bool playing: true
        property string title: "Your song"
        property string artist: "Your player"
        property url cover: Qt.resolvedUrl("../build/images/star2.png")
        property real position: 84
        property real length: 168
    }
    LockView {
        id: view
        anchors.fill: parent; info: demo
        showAlbum: Qt.application.arguments.indexOf("album") >= 0
        onSubmit: { demo.errors++; demo.message = "Wrong password" }
        onMusic: demo.playing = !demo.playing
        onSeek: f => demo.position = f * demo.length
    }
    Timer {
        running: w.shot !== ""; interval: 2500
        onTriggered: view.grabToImage(r => { r.saveToFile(w.shot); Qt.quit() })
    }
}
