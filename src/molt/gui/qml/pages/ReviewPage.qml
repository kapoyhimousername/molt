import QtQuick
import "../parts"

// Every change before it is made, the progress while it is made, and the result.
Item {
    id: g
    readonly property bool finished: Store.run === "done"
    readonly property var list: Store.review ? Store.review.items : []
    Scroll {
        anchors.fill: parent
        visible: opacity > 0; opacity: g.finished ? 0 : 1; Behavior on opacity { NumberAnimation { duration: Motion.normal } }
        pad: Theme.px(g.width < Theme.px(560) ? 14 : 26)
        Column {
            width: parent.width; spacing: Theme.px(12)
            Row {
                spacing: Theme.px(6); height: Theme.px(36)
                Press { visible: Store.run === ""; width: Theme.px(36); height: width; radius: 12; label: "Back to apps"; tip: label; onClicked: Store.page = "apps"; Glyph { anchors.centerIn: parent; name: "back"; size: Theme.px(20); stroke: 2.2 } }
                T { text: !Store.review ? "Preparing" : Store.review.total === 1 ? "1 change" : Store.review.total + " changes"; size: 27; w: 640; anchors.verticalCenter: parent.verticalCenter }
            }
            Track { visible: !Store.review; width: Math.min(parent.width, Theme.px(340)); wait: true }
            P { visible: !!Store.review && Store.kind !== "" && Store.limits === "refused" && g.list.some(i => ["mute", "bg_restrict"].indexOf(Store.sel[i.package]) >= 0); width: parent.width; tone: Theme.orange; strong: Theme.orange; lines: ["This " + Store.kind + " refuses limits at the moment.", "Open Setup and do the step *Let the device accept limits* first."] }
            Column {
                width: parent.width
                Repeater {
                    model: g.list
                    Item {
                        id: r
                        required property var modelData
                        required property int index
                        readonly property var a: Store.byPkg[modelData.package] || ({ name: modelData.package, does: "", group: "R" })
                        readonly property string act: Store.sel[modelData.package] || ""
                        readonly property string got: Store.statusOf[modelData.package] || ""
                        readonly property bool bad: ["failed", "error"].indexOf(got) >= 0
                        readonly property bool gone: got !== "" && !bad
                        property real t: gone ? 0 : 1
                        Behavior on t { enabled: Motion.on; SequentialAnimation { PauseAnimation { duration: 260 } NumberAnimation { duration: 300; easing.type: Easing.InOutQuad } } }
                        width: parent.width; readonly property bool slim: width < Theme.px(320)          // the word stands below the name
                        readonly property real tall: Math.max(Theme.px(56), said.implicitHeight + Theme.px(14))
                        height: tall * t; clip: t < 1; visible: t > 0.001
                        property real slide: gone ? 1 : 0
                        Behavior on slide { enabled: Motion.on; NumberAnimation { duration: 420; easing.type: Easing.InCubic } }
                        Rectangle { anchors.fill: parent; color: Theme.pane; topLeftRadius: r.index === 0 ? 16 : 0; topRightRadius: topLeftRadius; bottomLeftRadius: r.index === g.list.length - 1 ? 16 : 0; bottomRightRadius: bottomLeftRadius; Rectangle { visible: r.index > 0; x: Theme.px(58); width: parent.width - x - 14; height: 1; color: Theme.line } }
                        Item {
                            width: parent.width; height: r.tall; x: r.slide * 60; rotation: r.slide * 3; opacity: 1 - r.slide
                            Glass { radius: 14; reach: 10; spot: 0.05 }
                            AppIcon { x: Theme.px(12); anchors.verticalCenter: parent.verticalCenter; width: Theme.px(34); height: width; size: width; file: r.a.icon || ""; glyph: Icons.groups[r.a.group] || "box"; pkg: r.modelData.package; peeled: true; gray: true }
                            Column { id: said; x: Theme.px(58); width: parent.width - x - (r.slim ? Theme.px(14) : verb.width + Theme.px(30)); anchors.verticalCenter: parent.verticalCenter
                                T { width: parent.width; text: r.a.name; w: 600; wrapMode: Text.Wrap }
                                T { visible: r.slim; width: parent.width; text: verb.text; size: 13; w: 600; tone: verb.tone }
                                T { width: parent.width; text: r.modelData.forecast ? r.modelData.forecast.charAt(0).toUpperCase() + r.modelData.forecast.slice(1) : r.a.does; size: 13; tone: r.modelData.forecast ? Theme.orange : Theme.tx2; wrapMode: Text.Wrap } }
                            T { id: verb; visible: !r.slim; anchors { right: parent.right; rightMargin: Theme.px(16); verticalCenter: parent.verticalCenter } text: r.bad ? "Failed" : Store.verbs[r.act] || ""; w: 600; tone: r.bad ? Theme.red : Theme.tone(Store.tones[r.act]) }
                        }
                    }
                }
            }
        }
    }
    Loader { anchors.fill: parent; active: g.finished && !!Store.result; opacity: g.finished ? 1 : 0; Behavior on opacity { NumberAnimation { duration: Motion.slow } } sourceComponent: Done1 {} }
}
