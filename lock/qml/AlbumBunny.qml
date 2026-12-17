import QtQuick

// The third bunny. It holds the cover of the current song and sways to the
// music. Without music it sits still.
Item {
    id: bunny
    property QtObject info
    readonly property Scheme scheme: Scheme {}
    property alias columns: book.columns
    property alias frames: book.frames
    property alias fps: book.fps
    property real albumX                // center of the cover
    property real albumY
    property real albumSize
    property real albumTurn
    readonly property bool dancing: info !== null && info.playing
    property real wave: 0
    rotation: wave * 2.2
    transform: Translate { y: bunny.wave * 7 }
    SequentialAnimation on wave {
        running: bunny.visible; paused: running && !bunny.dancing; loops: Animation.Infinite
        NumberAnimation { to: 1;  duration: 1400; easing.type: Easing.InOutSine }
        NumberAnimation { to: -1; duration: 1400; easing.type: Easing.InOutSine }
    }
    Flipbook { id: book; anchors.fill: parent; name: "cover"; playing: bunny.dancing }
    RoundImage {
        x: bunny.albumX - width / 2; y: bunny.albumY - height / 2
        width: bunny.albumSize; height: width; radius: 14
        rotation: bunny.albumTurn - bunny.wave * 2
        source: bunny.info && bunny.info.hasMusic ? bunny.info.cover : ""
        borderColor: bunny.scheme.figureLine; borderWidth: 6; fallback: 0xEAFC
    }
}
