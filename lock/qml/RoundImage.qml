import QtQuick
import QtQuick.Effects

Item {
    id: round
    property url source
    property real radius: 0
    property color borderColor: "white"
    property int borderWidth: 2
    property int fallback: 0          // icon while there is no image
    readonly property Scheme scheme: Scheme {}
    Rectangle { anchors.fill: parent; radius: round.radius; color: round.scheme.inner }
    Icon { anchors.centerIn: parent; visible: img.status !== Image.Ready && round.fallback > 0; code: round.fallback; font.pixelSize: round.width * .4 }
    Image { id: img; anchors.fill: parent; source: round.source; asynchronous: true; fillMode: Image.PreserveAspectCrop; sourceSize.width: 320; visible: false }
    Rectangle { id: shape; anchors.fill: parent; radius: round.radius; visible: false; layer.enabled: true }
    MultiEffect { anchors.fill: parent; source: img; visible: img.status === Image.Ready; maskEnabled: true; maskSource: shape; maskThresholdMin: .5; maskSpreadAtMin: 1 }
    Rectangle { anchors.fill: parent; radius: round.radius; color: "transparent"; antialiasing: true; border { width: round.borderWidth; color: round.borderColor } }
}
