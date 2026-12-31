import QtQuick
import QtQuick.Controls.Basic

// A page that scrolls when the window is too low for it.
Flickable {
    id: f
    default property alias content: inner.data
    property real pad: Theme.px(width < Theme.px(520) ? 14 : 28)
    property real most: 100000
    property bool middle: false
    readonly property real room: Math.min(most, width - 2 * pad)
    contentWidth: width
    contentHeight: Math.max(height, inner.implicitHeight + Theme.px(20) + Theme.px(32) + Store.below)
    clip: true; boundsBehavior: Flickable.StopAtBounds
    ScrollBar.vertical: Bar1 {}
    Column { id: inner; x: f.pad; width: f.room; y: f.middle ? Math.max(Theme.px(16), (f.height - implicitHeight) / 2) : Theme.px(16) }
}
