import QtQuick

Rectangle {
    id: button
    property int code
    property bool filled: false
    readonly property alias hovered: mouse.containsMouse
    signal pressed()
    readonly property Scheme scheme: Scheme {}
    width: 45; height: 45; radius: 23
    color: filled ? "white" : mouse.containsMouse ? "#22ffffff" : "transparent"
    border { width: 2; color: filled ? "white" : "#44ffffff" }
    Icon { anchors.centerIn: parent; code: button.code; color: button.filled ? button.scheme.dark : button.scheme.soft; font.pixelSize: 21 }
    MouseArea { id: mouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: button.pressed() }
}
