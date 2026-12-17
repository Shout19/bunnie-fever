import QtQuick

Text {                                // Tabler icons, bundled in font/
    property int code
    readonly property Scheme scheme: Scheme {}
    text: String.fromCharCode(code)
    font.family: tabler.name
    color: scheme.soft
    horizontalAlignment: Text.AlignHCenter
    verticalAlignment: Text.AlignVCenter
    FontLoader { id: tabler; source: "font/tabler.ttf" }
}
