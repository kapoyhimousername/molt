pragma Singleton
import QtQuick

// The colors of the window. All surfaces take a little of the color of the device. "k" runs from light (0) to dark (1).
QtObject {
    id: t
    property bool dark: true
    property real text: 1                       // the text size of Windows
    property color dev: "#79A878"
    property real k: dark ? 1 : 0
    Behavior on k { NumberAnimation { duration: Motion.slow; easing.type: Easing.InOutQuad } }
    Behavior on dev { ColorAnimation { duration: Motion.on ? 700 : 0; easing.type: Easing.InOutQuad } }

    function lin(x) { return x <= 0.04045 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4) }
    function gam(x) { x = Math.max(0, Math.min(1, x)); return x <= 0.0031308 ? x * 12.92 : 1.055 * Math.pow(x, 1 / 2.4) - 0.055 }
    function lab(c) {
        var r = lin(c.r), g = lin(c.g), b = lin(c.b)
        var l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b), m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b), s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
        return [0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s, 1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s]
    }
    // "part" of a in b, mixed in the OKLab space
    function mix(a, b, part) {
        var x = lab(Qt.color(a)), y = lab(Qt.color(b)), L = [0, 1, 2].map(i => x[i] * part + y[i] * (1 - part))
        var l = Math.pow(L[0] + 0.3963377774 * L[1] + 0.2158037573 * L[2], 3), m = Math.pow(L[0] - 0.1055613458 * L[1] - 0.0638541728 * L[2], 3), s = Math.pow(L[0] - 0.0894841775 * L[1] - 1.291485548 * L[2], 3)
        return Qt.rgba(gam(4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s), gam(-1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s), gam(-0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s), 1)
    }
    function two(night, day) {
        var a = Qt.color(night), b = Qt.color(day)
        return Qt.rgba(a.r * k + b.r * (1 - k), a.g * k + b.g * (1 - k), a.b * k + b.b * (1 - k), a.a * k + b.a * (1 - k))
    }
    function px(n) { return Math.round(n * text) }

    readonly property color bg: two(mix(dev, "#17191C", 0.09), mix(dev, "#EEF0F3", 0.13))
    readonly property color pane: two(mix(dev, "#23262A", 0.08), mix(dev, "#FFFFFF", 0.02))
    readonly property color up: two(mix(dev, "#383D43", 0.09), "#FFFFFF")
    readonly property color line: two(mix(dev, "#3A3F45", 0.08), mix(dev, "#DDE1E6", 0.14))
    readonly property color well: two(mix(dev, "#0F1113", 0.05), mix(dev, "#D9DDE2", 0.16))
    readonly property color tx: two("#F5F6F7", "#14171A")
    readonly property color tx2: two("#C9CDD2", "#40474E")
    readonly property color tx3: two("#A9AFB6", "#535B63")
    readonly property color blue: two("#8DB2FF", "#1D4BB8")
    readonly property color green: two("#6BD79B", "#12663A")
    readonly property color orange: two("#FF9A6E", "#A8360B")
    readonly property color red: two("#FF8F8F", "#A81E1E")
    readonly property color act: two("#3A69DB", "#2451B4")
    readonly property color drop: two("#8C000000", "#4D1E2630")
    readonly property color veil: two("#73101214", "#59E9ECEF")
    readonly property color rim: two("#4DFFFFFF", "#59000000")
    function tone(name) { return name === "blue" ? blue : name === "green" ? green : name === "orange" ? orange : name === "red" ? red : tx2 }
}
