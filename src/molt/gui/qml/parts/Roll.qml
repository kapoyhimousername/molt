import QtQuick

// A number whose digits roll like a counter.
Row {
    id: r
    property int value: 0
    property real size: 44
    readonly property string digits: String(Math.max(0, value))
    Accessible.role: Accessible.StaticText
    Accessible.name: digits
    Repeater {
        model: 3
        Item {
            id: slot
            required property int index
            readonly property int back: 2 - index
            readonly property bool used: back < r.digits.length
            readonly property int num: used ? Number(r.digits[r.digits.length - 1 - back]) : 0
            height: Theme.px(r.size * 1.3); clip: true
            width: used ? Theme.px(r.size * 0.61) : 0
            Behavior on width { enabled: Motion.on; NumberAnimation { duration: 360; easing.type: Easing.OutCubic } }
            Column {
                y: -slot.num * slot.height
                Behavior on y { enabled: Motion.on; SpringAnimation { spring: 4.5; damping: 0.40; epsilon: 0.2 } }
                Repeater { model: 10; T { required property int index; text: index; size: r.size; w: 640; lineHeight: 1; width: Theme.px(r.size * 0.61); height: slot.height; horizontalAlignment: Text.AlignHCenter } }
            }
        }
    }
}
