import QtQuick 2.0
import calamares.slideshow 1.0

Presentation {
    id: presentation
    function onActivate() {}
    function onLeave() {}

    Slide {
        Rectangle { anchors.fill: parent; color: "#14121f" }
        Column {
            anchors.centerIn: parent
            spacing: 24
            Image { source: "logo.png"; width: 128; height: 128; anchors.horizontalCenter: parent.horizontalCenter }
            Text {
                text: "Installing indieOS. It will start straight into itch.io."
                color: "#f2f0fa"; font.pixelSize: 20
                anchors.horizontalCenter: parent.horizontalCenter
            }
            Text {
                text: "Press the Super key for Wi-Fi, sound, power and Desktop Mode."
                color: "#a9a4c2"; font.pixelSize: 16
                anchors.horizontalCenter: parent.horizontalCenter
            }
        }
    }
}
