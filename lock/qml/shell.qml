//@ pragma ShellId bunnie-lock
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import Quickshell.Services.Pam
import Quickshell.Services.Mpris

// The actual lock. The look is in LockView.qml.
// PAM is only asked after Enter, so closing the lock screen without typing
// anything does not count as a failed login.
ShellRoot {
    id: root
    Component.onCompleted: Quickshell.watchFiles = false     // never reload while locked
    readonly property string pamService: Quickshell.env("BUNNIE_LOCK_PAM") || "login"
    readonly property var player: {
        const all = Mpris.players.values
        return all.find(p => p.isPlaying && p.identity === "Spotify") || all.find(p => p.isPlaying)
            || all.find(p => p.identity === "Spotify") || all[0] || null
    }

    Scheme { id: lockColors }

    QtObject {
        id: lockInfo
        property string user: Quickshell.env("USER")
        property url avatar: Quickshell.env("BUNNIE_LOCK_AVATAR") ? "file://" + Quickshell.env("BUNNIE_LOCK_AVATAR") : "file:///var/lib/AccountsService/icons/" + Quickshell.env("USER")
        property date lockedSince: new Date()
        property string uptime: ""
        property string message: ""
        property bool checking: false
        property int errors: 0
        readonly property bool hasMusic: root.player !== null && title !== ""
        readonly property bool playing: root.player ? root.player.isPlaying : false
        readonly property string title: root.player ? root.player.trackTitle || "" : ""
        readonly property string artist: root.player ? root.player.trackArtist || "" : ""
        readonly property url cover: root.player ? root.player.trackArtUrl || "" : ""
        readonly property real length: root.player && root.player.lengthSupported ? root.player.length : 0
        property real position: 0
    }

    Timer {
        interval: 500; running: true; repeat: true; triggeredOnStart: true
        onTriggered: lockInfo.position = root.player ? root.player.position : 0
    }
    Timer { interval: 60000; running: true; repeat: true; triggeredOnStart: true; onTriggered: uptimeFile.reload() }
    FileView {
        id: uptimeFile
        path: "/proc/uptime"
        onLoaded: {
            const m = Math.floor(parseFloat(text()) / 60)
            lockInfo.uptime = m < 60 ? "up " + m + " min" : "up " + Math.floor(m / 60) + " h " + (m % 60) + " min"
        }
    }

    property string password: ""
    property bool allowed: false      // only true after PAM accepted the password
    PamContext {
        id: pam
        config: root.pamService
        user: Quickshell.env("USER")
        onPamMessage: {
            if (responseRequired) { respond(root.password); root.password = "" }
            else if (messageIsError || message.indexOf("locked") >= 0) lockInfo.message = message
        }
        onCompleted: result => {
            root.password = ""; lockInfo.checking = false
            if (result === PamResult.Success) { root.allowed = true; root.sayGoodbye(); return }
            if (lockInfo.message === "") lockInfo.message = result === PamResult.MaxTries ? "Too many attempts" : "Wrong password"
            lockInfo.errors++
        }
        onError: { root.password = ""; lockInfo.checking = false; lockInfo.message = "Password check failed, try again"; lockInfo.errors++ }
    }

    // ── Transition when locking ───────────────────────────────
    // The screen is locked at once. On top lies a photo of the desktop that
    // fades out. bunnie-lock takes it before. Without a photo there is no fade.
    readonly property string photoDir: Quickshell.env("BUNNIE_LOCK_PHOTO") || ""
    property bool fadeIn: false
    property bool hasPhoto: photoDir !== ""
    Timer { id: fadeInStart; interval: 60; onTriggered: root.fadeIn = true }
    Timer { interval: 600; running: true; onTriggered: root.fadeIn = true }             // in case the confirmation never comes
    Timer { interval: root.fadeTime + 1000; running: true; onTriggered: root.hasPhoto = false } // remove the photo for sure

    // ── Transition when unlocking ─────────────────────────────
    // A picture of the lock screen already covers the desktop when the lock
    // opens, then it fades out. Mouse and keyboard go through it.
    // If the picture fails, "failsafe" unlocks anyway, just without the fade.
    readonly property int fadeTime: 700        // milliseconds, change this
    property var captures: ({})                // screen name -> picture
    property bool fading: false
    signal capture()
    function sayGoodbye() { failsafe.start(); capture() }
    function captured(name, r) {
        const next = Object.assign({}, captures); next[name] = r; captures = next
        if (Object.keys(next).length >= Quickshell.screens.length) ready.start()
    }
    function unlock() {
        if (!lock.locked) return
        failsafe.stop(); ready.stop()
        lock.locked = false; fading = true; finish.start()
    }
    Timer { id: ready; interval: 120; onTriggered: root.unlock() }     // the picture is in place by then
    Timer { id: failsafe; interval: 800; onTriggered: root.unlock() }
    Timer { id: finish; interval: root.fadeTime + 150; onTriggered: Qt.quit() }
    Variants {
        model: Quickshell.screens
        PanelWindow {
            id: veil
            required property var modelData
            screen: modelData
            visible: picture.status === Image.Ready       // show it only when the picture is loaded
            color: "transparent"
            anchors { top: true; bottom: true; left: true; right: true }
            exclusionMode: ExclusionMode.Ignore
            mask: Region {}
            WlrLayershell.layer: WlrLayer.Overlay
            WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
            WlrLayershell.namespace: "bunnie-lock-fade"
            Image {
                id: picture
                anchors.fill: parent
                cache: false; smooth: true
                source: { const r = root.captures[veil.modelData.name]; return r ? r.url : "" }
                states: State { when: root.fading; PropertyChanges { target: picture; opacity: 0; scale: 1.04 } }
                transitions: Transition {
                    NumberAnimation { property: "opacity"; duration: root.fadeTime; easing.type: Easing.InOutQuad }
                    NumberAnimation { property: "scale";   duration: root.fadeTime; easing.type: Easing.InOutQuad }
                }
            }
        }
    }

    Process { id: runner }

    WlSessionLock {
        id: lock
        locked: true
        onSecureChanged: if (secure) { console.info("LOCK: locked"); fadeInStart.start() }
        // the compositor refused or ended the lock without a correct password
        onLockedChanged: if (!locked && !root.allowed) { console.error("LOCK: refused"); Qt.exit(3) }
        WlSessionLockSurface {
            id: surface
            color: lockColors.base
            Connections {
                target: root
                function onCapture() { const n = surface.screen.name; view.grabToImage(r => root.captured(n, r)) }
            }
            LockView {
                id: view
                anchors.fill: parent
                info: lockInfo
                showAlbum: Quickshell.env("BUNNIE_LOCK_ALBUM") === "1"
                onSubmit: pw => {
                    if (pam.active) return
                    lockInfo.message = ""; root.password = pw; lockInfo.checking = true
                    if (!pam.start()) { root.password = ""; lockInfo.checking = false; lockInfo.message = "Password check failed, try again"; lockInfo.errors++ }
                }
                onMusic: b => {
                    const p = root.player; if (!p) return
                    if (b === "play") p.togglePlaying(); else if (b === "next") p.next(); else p.previous()
                }
                onSeek: a => { if (root.player && root.player.canSeek) root.player.position = a * lockInfo.length }
                onPower: b => runner.exec(["systemctl", b])
            }
            Image {
                id: photo
                anchors.fill: parent
                visible: root.hasPhoto && status === Image.Ready
                cache: false; smooth: true
                source: root.hasPhoto && surface.screen ? "file://" + root.photoDir + "/" + surface.screen.name + ".ppm" : ""
                states: State { when: root.fadeIn; PropertyChanges { target: photo; opacity: 0; scale: 1.04 } }
                transitions: Transition {
                    NumberAnimation { property: "opacity"; duration: root.fadeTime; easing.type: Easing.InOutQuad }
                    NumberAnimation { property: "scale";   duration: root.fadeTime; easing.type: Easing.InOutQuad }
                }
            }
        }
    }
}
