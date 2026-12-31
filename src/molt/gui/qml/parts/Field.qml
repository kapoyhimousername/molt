import QtQuick

// A text field, with a clear button when it is a search.
Item {
    id: f
    property alias text: input.text
    property string hint: ""
    property string brief: ""               // the hint where the long one does not fit
    property string icon: ""
    property real radius: 12
    property color fill: Theme.well
    property real size: 14
    property bool mono: false
    property alias input: input
    signal edited(string text)
    signal accepted()
    implicitHeight: Theme.px(36); implicitWidth: Theme.px(200)
    Rectangle { anchors.fill: parent; radius: f.radius; color: f.fill }
    Glass { radius: f.radius; tint: Qt.alpha(Theme.blue, 0.4); spot: 0.07 }
    Rectangle { anchors.fill: parent; radius: f.radius; color: "transparent"; border.width: 2; border.color: Theme.blue; opacity: input.activeFocus ? 1 : 0; Behavior on opacity { NumberAnimation { duration: Motion.quick } } }
    Glyph { id: g; visible: f.icon !== ""; name: f.icon; size: Theme.px(17); color: Theme.tx3; x: Theme.px(11); anchors.verticalCenter: parent.verticalCenter }
    TextInput {
        id: input
        anchors { left: g.visible ? g.right : parent.left; right: clear.visible ? clear.left : parent.right; verticalCenter: parent.verticalCenter; leftMargin: Theme.px(g.visible ? 8 : 12); rightMargin: Theme.px(8) }
        font.family: f.mono ? "Google Sans Code" : "Google Sans Flex"; font.pixelSize: Theme.px(f.size); font.variableAxes: ({ wght: 400 })
        color: Theme.tx; selectionColor: Theme.act; selectedTextColor: "white"
        clip: true; selectByMouse: true; activeFocusOnTab: true
        Accessible.name: f.hint
        onTextEdited: f.edited(text)
        onAccepted: f.accepted()
        T { id: whole; visible: false; text: f.hint; size: f.size }
        T { visible: input.text === "" && !input.preeditText; text: f.brief !== "" && whole.implicitWidth > width ? f.brief : f.hint; size: f.size; tone: Theme.tx3; anchors.verticalCenter: parent.verticalCenter; width: parent.width; elide: Text.ElideRight }
    }
    Press { id: clear; visible: input.text !== "" && f.icon === "find"; width: Theme.px(26); height: width; radius: 8; anchors { right: parent.right; rightMargin: 5; verticalCenter: parent.verticalCenter } label: "Clear"; onClicked: { input.text = ""; f.edited("") } Glyph { anchors.centerIn: parent; name: "close"; size: Theme.px(14); color: Theme.tx3 } }
    HoverHandler { cursorShape: Qt.IBeamCursor }
}
