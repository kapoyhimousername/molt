import QtQuick
import QtQuick.Controls.Basic

// Apps that nobody described: a question for an AI, and its answer.
Item {
    id: k
    property var page
    implicitHeight: col.implicitHeight + Theme.px(24)
    Rectangle { anchors.fill: parent; color: Theme.pane; topLeftRadius: 16; topRightRadius: 16 }
    Column {
        id: col
        x: Theme.px(16); y: Theme.px(12); width: parent.width - 2 * x; spacing: Theme.px(10)
        P { width: parent.width; lines: ["Molt has no description for these, so they stay on.", "An AI with web search can look them up for you."] }
        Flow {
            width: parent.width; spacing: Theme.px(8)
            Btn { tiny: true; text: "Copy question"; onClicked: { Store.copy(Store.prompt, "Question copied"); k.page.showPrompt = true; k.page.showAnswer = false } }
            Btn { tiny: true; text: "Paste answer"; onClicked: { k.page.showAnswer = !k.page.showAnswer; k.page.showPrompt = false } }
        }
        Fold { width: parent.width; open: k.page.showPrompt; visible: t > 0; content: Rectangle { implicitHeight: q.implicitHeight + 20; radius: 12; color: Theme.well; T { id: q; x: 14; y: 10; width: parent.width - 28; text: Store.prompt; mono: true; size: 12; tone: Theme.tx2; wrapMode: Text.WrapAnywhere } } }
        Fold {
            width: parent.width; open: k.page.showAnswer; visible: t > 0
            content: Column {
                spacing: Theme.px(10)
                Rectangle {
                    width: parent.width; height: Theme.px(130); radius: 12; color: Theme.well
                    ScrollView { anchors.fill: parent; anchors.margins: 6
                        TextArea { id: ans; placeholderText: "Paste the whole answer here"; placeholderTextColor: Theme.tx3; color: Theme.tx; wrapMode: TextArea.WrapAnywhere; font.family: "Google Sans Code"; font.pixelSize: Theme.px(12); background: null; Component.onCompleted: { var t = Store.backend.clipboard(); if (t.indexOf("\"package\"") >= 0) text = t } } }
                }
                Row { spacing: Theme.px(12)
                    Btn { tiny: true; kind: "main"; text: "Add to library"; busy: !!Store.busy.answer; enabled: ans.text.trim() !== ""; onClicked: Store.addAnswer(ans.text, () => k.page.showAnswer = false) }
                    T { visible: k.width > Theme.px(520); anchors.verticalCenter: parent.verticalCenter; text: "Protected apps stay protected, whatever the answer says."; size: 13; tone: Theme.tx2 } }
            }
        }
    }
}
