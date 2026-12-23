import QtQuick
import QtQuick.Window
// Continuous animation for frame pacing tests (composited, not fullscreen). Tap to close.
Window {
    width: 900; height: 700; visible: true; color: "#202020"
    Rectangle {
        width: 300; height: 300; anchors.centerIn: parent; color: "#4080ff"
        RotationAnimation on rotation { from: 0; to: 360; duration: 2000; loops: Animation.Infinite }
    }
    MouseArea { anchors.fill: parent; onClicked: Qt.quit() }
}
