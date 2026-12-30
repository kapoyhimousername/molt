import QtQuick

// A sheet under rows that belong together.
Rectangle {
    default property alias content: inner.data
    property real pad: 0
    color: Theme.pane
    radius: 16
    implicitHeight: inner.implicitHeight + 2 * pad
    Column { id: inner; x: parent.pad; y: parent.pad; width: parent.width - 2 * parent.pad }
    Glass { radius: parent.radius; spot: 0.045; idle: 0.18; reach: 60 }
}
