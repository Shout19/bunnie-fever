import QtQuick

// Plays a sheet of frames. The big sheet loads in the background, until then
// the first frame is shown. That way the lock screen is ready at once.
Item {
    id: book
    property string name              // file in images/ without extension
    property int columns: 1
    property int frames: 1
    property real fps: 12
    property int frame: 0
    property bool playing: true
    property real start: Date.now()
    onPlayingChanged: if (playing) start = Date.now() - frame / fps * 1000        // go on where it stopped
    clip: true

    Image {
        source: "images/" + book.name + "-first.png"
        visible: sheet.status !== Image.Ready
    }
    Image {
        id: sheet
        source: "images/" + book.name + ".png"
        asynchronous: true
        x: -(book.frame % book.columns) * book.width
        y: -Math.floor(book.frame / book.columns) * book.height
        onStatusChanged: if (status === Image.Ready) book.start = Date.now()
    }
    Timer {
        running: book.playing && book.visible && book.frames > 1 && sheet.status === Image.Ready
        interval: 500 / book.fps; repeat: true
        onTriggered: book.frame = Math.floor((Date.now() - book.start) / 1000 * book.fps) % book.frames
    }
}
