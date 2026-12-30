import QtQuick

// A choice from a longer list.
Press {
    id: p
    property var options: []
    property int index: -1
    property string none: "Not set"
    signal picked(int i)
    readonly property string now: index >= 0 ? options[index] : none
    height: Theme.px(34); radius: 11; fill: Theme.well
    width: Math.min(Theme.px(210), txt.implicitWidth + Theme.px(48))
    T { id: txt; x: Theme.px(12); width: parent.width - Theme.px(40); anchors.verticalCenter: parent.verticalCenter; text: p.now; size: 13.5; w: 550; elide: Text.ElideRight }
    Glyph { anchors { right: parent.right; rightMargin: Theme.px(10); verticalCenter: parent.verticalCenter } name: "down"; size: Theme.px(15); color: Theme.tx2; stroke: 2.4; rotation: menu.opened ? 180 : 0; Behavior on rotation { NumberAnimation { duration: Motion.normal } } }
    onClicked: menu.opened ? menu.close() : menu.open()
    Float {
        id: menu
        y: p.height + 6; x: p.width - width
        width: Math.max(p.width, Theme.px(200))
        contentItem: ListView {
            implicitHeight: Math.min(contentHeight, Theme.px(320)); model: p.options; clip: true; boundsBehavior: Flickable.StopAtBounds
            delegate: Press {
                required property int index; required property string modelData
                width: ListView.view.width; height: Theme.px(36); radius: 10; label: modelData; fill: index === p.index ? Qt.alpha(Theme.blue, 0.18) : "transparent"
                T { x: Theme.px(12); width: parent.width - 2 * x; anchors.verticalCenter: parent.verticalCenter; text: parent.modelData; w: parent.index === p.index ? 650 : 450; elide: Text.ElideRight }
                onClicked: { menu.close(); if (index !== p.index) p.picked(index) }
            }
        }
    }
}
