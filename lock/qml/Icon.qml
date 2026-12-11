import QtQuick

Text {                                // Tabler icons, bundled in font/
    property int code
    text: String.fromCharCode(code)
    font.family: tabler.name
    color: "#d5e0ff"
    horizontalAlignment: Text.AlignHCenter
    verticalAlignment: Text.AlignVCenter
    FontLoader { id: tabler; source: "font/tabler.ttf" }
}
