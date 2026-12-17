import QtQuick

// Colors of the lock screen. build.py writes this file again for
// --scheme blue, red or black, from SCHEMES in common/fever.py.
QtObject {
    readonly property color base: "#2448cf"         // behind everything
    readonly property color box: "#1f3fc4"          // cards
    readonly property color inner: "#1c39b5"        // password field
    readonly property color soft: "#d5e0ff"         // quiet text and icons
    readonly property color error: "#ffb3cf"
    readonly property color dark: "#1d3cbd"         // icons on white buttons
    readonly property color figureLine: "#1531a6"   // frame of the album cover
}
