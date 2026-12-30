pragma Singleton
import QtQuick

// The timing of the window. "on" is false when Windows turns animation effects off, or for pictures and layout checks.
QtObject {
    property bool on: true
    property bool rich: true                    // refraction and rings: off without a graphics card or on battery saver
    readonly property int quick: on ? 170 : 0
    readonly property int normal: on ? 280 : 0
    readonly property int slow: on ? 460 : 0
    readonly property int wave: on ? 32 : 0     // between two rows that change together
    readonly property var out: [0.2, 0.85, 0.2, 1, 1, 1]
    readonly property var inOut: [0.45, 0, 0.15, 1, 1, 1]
}
