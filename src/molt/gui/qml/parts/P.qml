import QtQuick

// A paragraph. Each sentence of "lines" starts on its own line. *word* is a name on the screen of the device.
T {
    property var lines: []
    property color strong: Theme.tx
    tone: Theme.tx2
    wrapMode: Text.Wrap
    lineHeight: 1.18
    textFormat: Text.StyledText
    function safe(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;") }
    text: lines.map(l => safe(l).replace(/\*([^*]+)\*/g, "<font color=\"" + strong + "\"><b>$1</b></font>")).join("<br>")
}
