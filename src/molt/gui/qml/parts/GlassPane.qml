import QtQuick
import QtQuick.Effects

// A pane of glass that floats over the content. It shows the blurred content below it, bent at the edge.
// Where glass belongs (docs/window.md, "Glass"): only on what floats. Rows and reading text stay solid.
//   clear   (cover about 0.55): small panes with a few bold words, such as the toast
//   frosted (cover 0.75 or more): panes with several words, such as menus and headers
// Without a graphics card, with less motion, or in the battery saver the pane is solid. It never samples itself, so
// "source" has to be an item that does not contain this pane.
Item {
    id: p
    property Item source: null
    property point origin: Qt.point(0, 0)   // the place of this pane inside "source". Bind it, because positions of parents are not watched
    property real radius: 20
    property real cover: 0.78
    property color tint: Theme.pane
    property real frost: 26                 // radius of the blur
    property bool lifted: true
    readonly property bool real: !!source && Motion.rich && width > 2 && height > 2
    readonly property real pad: 24
    RectangularShadow { visible: p.lifted; anchors.fill: parent; radius: p.radius; blur: 34; offset.y: 10; color: Theme.drop; opacity: 0.8 }
    Rectangle { visible: !p.real; anchors.fill: parent; radius: p.radius; color: p.tint; border.width: 1; border.color: Theme.line }
    Loader {
        active: p.real; anchors.fill: parent
        sourceComponent: Item {
            // half the resolution is enough for a picture that gets blurred, and costs a quarter
            ShaderEffectSource { id: shot; x: -p.pad; y: -p.pad; width: p.width + 2 * p.pad; height: p.height + 2 * p.pad; sourceItem: p.visible ? p.source : null; live: true; visible: false
                sourceRect: Qt.rect(p.origin.x - p.pad, p.origin.y - p.pad, width, height); textureSize: Qt.size(Math.ceil(width * 0.5 * Screen.devicePixelRatio), Math.ceil(height * 0.5 * Screen.devicePixelRatio)) }
            MultiEffect { id: soft; anchors.fill: shot; source: shot; autoPaddingEnabled: false; blurEnabled: true; blur: 1; blurMax: Math.round(p.frost); visible: false; layer.enabled: true }
            ShaderEffect {
                anchors.fill: parent
                property var source: soft
                property size size: Qt.size(width, height)
                property color tint: Qt.rgba(p.tint.r, p.tint.g, p.tint.b, 1)
                property real cover: p.cover
                property real radius: Math.min(p.radius, width / 2, height / 2)
                property real pad: p.pad
                property real depth: Math.min(14, height / 3)
                property real dark: Theme.k
                fragmentShader: "../shaders/pane.frag.qsb"
            }
        }
    }
}
