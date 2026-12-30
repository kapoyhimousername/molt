import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Effects

// A small sheet that floats over the window.
Popup {
    id: p
    padding: Theme.px(8)
    margins: 8
    transformOrigin: Popup.Top
    enter: Transition { ParallelAnimation { NumberAnimation { property: "opacity"; from: 0; to: 1; duration: Motion.quick } NumberAnimation { property: "scale"; from: 0.92; to: 1; duration: Motion.on ? 300 : 0; easing.type: Easing.OutBack; easing.overshoot: 1.4 } } }
    exit: Transition { ParallelAnimation { NumberAnimation { property: "opacity"; to: 0; duration: Motion.quick } NumberAnimation { property: "scale"; to: 0.96; duration: Motion.quick } } }
    background: Item {
        RectangularShadow { anchors.fill: parent; radius: 18; blur: 40; offset.y: 14; color: Theme.drop }
        Rectangle { anchors.fill: parent; radius: 18; color: Theme.up }
        Glass { radius: 18; idle: 0.6; reach: 60; spot: 0.06 }
    }
}
