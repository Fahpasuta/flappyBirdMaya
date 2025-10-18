# -*- coding: utf-8 -*-
import sys
from PySide2 import QtWidgets, QtCore, QtGui
from .flappy_util import FlappyGame, get_maya_main_window, IN_MAYA
import os

ROOT_RESOURCE_DIR = "D:"


class FlappyUI(QtWidgets.QDialog):
    def __init__(self, parent=None):
        if parent is None and IN_MAYA:
            parent = get_maya_main_window()
        super(FlappyUI, self).__init__(parent)
        self.setWindowTitle('Flappy Bird - Python Maya Coding Project')
        self.setMinimumWidth(360)
        self.setMinimumHeight(500)
        self.setWindowFlags(self.windowFlags() ^ QtCore.Qt.WindowContextHelpButtonHint)

        font_path = os.path.join(os.path.dirname(__file__),"assets","PixelGameExtrude.otf","PixelGame.otf")
        font_id = QtGui.QFontDatabase.addApplicationFont(font_path)

        # 🔹 เตรียมฉากพื้นหลังแบบภาพนิ่ง
        self.bg = QtWidgets.QLabel(self)
        self.bg.setScaledContents(True)
        bg_path = os.path.join(os.path.dirname(__file__),"assets","flappypic.PNG").replace("\\","/")
        if os.path.exists(bg_path):
            self.bg.setPixmap(QtGui.QPixmap(bg_path))
        else:
            # ถ้าไม่มีภาพ จะใช้สีพื้นหลังแทน
            self.bg.setStyleSheet("background-color: #5DADE2;")
        self.bg.lower()  # ส่งไปด้านหลัง

        # 🔹 Game logic
        self.game = FlappyGame()
        if IN_MAYA:
            self.game.setup_scene()

        # 🔹 UI ด้านหน้า
        self._build_ui()
        self._connect_signals()

        # 🔹 Poll timer
        self.poll_timer = QtCore.QTimer(self)
        self.poll_timer.setInterval(100)
        self.poll_timer.timeout.connect(self._poll_game_state)

    # ----------------------------------------------------------
    # 🔹 สร้าง UI ด้านหน้า (อยู่ทับบนพื้นหลัง)
    # ----------------------------------------------------------
    def _build_ui(self):
        layout = QtWidgets.QVBoxLayout(self)
        layout.setAlignment(QtCore.Qt.AlignCenter)

        # 🔸 Label: Score
        self.score_label = QtWidgets.QLabel('Score: 0')
        self.score_label.setAlignment(QtCore.Qt.AlignCenter)
        self.score_label.setStyleSheet("color:red; font-size: 52px; font-family: Pixel Game; font-weight:bold;")
        self._add_shadow(self.score_label)

        # 🔸 Label: Bird Y
        self.bird_y_label = QtWidgets.QLabel('Bird Y: 5.0')
        self.bird_y_label.setStyleSheet("color:white; font-size: 16px; font-family: Pixel Game;")
        self._add_shadow(self.bird_y_label)

        layout.addWidget(self.score_label)
        layout.addWidget(self.bird_y_label)

        # 🔸 btn
        btn_layout = QtWidgets.QHBoxLayout()
        self.start_btn = self._make_button('Start', "#FF9013", "white", "#ED3F27")
        self.flap_btn = self._make_button('Flap!', "white", "#ED3F27", "#C0D6E8")
        self.pause_btn = self._make_button('Pause', "#49BEB7", "white", "#015551")
        self.restart_btn = self._make_button('Restart', "#D84040", "#FFE100", "#722323")

        for b in [self.start_btn, self.flap_btn, self.pause_btn, self.restart_btn]:
            btn_layout.addWidget(b)
            self._add_shadow(b)

        layout.addLayout(btn_layout)

        # 🔸 Gravity slider
        gravity_layout = QtWidgets.QHBoxLayout()
        gravity_label = QtWidgets.QLabel('Gravity')
        gravity_label.setStyleSheet("color:white; font-family: Pixel Game; font-size: 14px;")
        self._add_shadow(gravity_label)

        self.gravity_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.gravity_slider.setRange(1, 50)
        self.gravity_slider.setValue(10)
        gravity_layout.addWidget(gravity_label)
        gravity_layout.addWidget(self.gravity_slider)
        layout.addLayout(gravity_layout)

    # ----------------------------------------------------------
    # 🔹 Helper สำหรับปุ่มและเงา
    # ----------------------------------------------------------
    def _make_button(self, text, bg_color, text_color, hover_color):
        btn = QtWidgets.QPushButton(text)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg_color};
                color: {text_color};
                border-radius: 10px;
                font-size: 18px;
                padding:8px;
                font-family: Pixel Game;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {hover_color};
            }}
            QPushButton:pressed {{
                background-color: #333;
            }}
        """)
        return btn

    def _add_shadow(self, widget):
        """เพิ่มเอฟเฟกต์เงาให้ widget"""
        shadow = QtWidgets.QGraphicsDropShadowEffect()
        shadow.setBlurRadius(12)
        shadow.setColor(QtGui.QColor(0, 0, 0, 160))
        shadow.setOffset(2, 2)
        widget.setGraphicsEffect(shadow)

    # ----------------------------------------------------------
    # 🔹 Signal Connections
    # ----------------------------------------------------------
    def _connect_signals(self):
        self.start_btn.clicked.connect(self.on_start)
        self.flap_btn.clicked.connect(self.on_flap)
        self.pause_btn.clicked.connect(self.on_pause)
        self.restart_btn.clicked.connect(self.on_restart)
        self.gravity_slider.valueChanged.connect(self.on_gravity_changed)

    # ----------------------------------------------------------
    # 🔹 Game Controls
    # ----------------------------------------------------------
    def on_start(self):
        if not IN_MAYA:
            return
        self.game.running = True
        self.game.paused = False
        self.poll_timer.start()

    def on_flap(self):
        self.game.flap()

    def on_pause(self):
        if self.game.running:
            self.game.paused = not self.game.paused
            self.pause_btn.setText('Resume' if self.game.paused else 'Pause')

    def on_restart(self):
        if IN_MAYA:
            self.game.setup_scene()
        self.score_label.setText('Score: 0')
        self.bird_y_label.setText('Bird Y: 5.0')
        self.pause_btn.setText('Pause')

    def on_gravity_changed(self, val):
        self.game.gravity = val / 100.0

    def _poll_game_state(self):
        if not self.game.running:
            self.poll_timer.stop()
            return
        self.game.update()
        self.score_label.setText(f'Score: {self.game.score}')
        self.bird_y_label.setText(f'Bird Y: {self.game.birdY:.2f}')

    # ----------------------------------------------------------
    # 🔹 Resize event (ให้ bg ขยายตามหน้าต่าง)
    # ----------------------------------------------------------
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.bg.resize(self.size())


def show_flappy_ui():
    for w in QtWidgets.QApplication.topLevelWidgets():
        if w.objectName() == 'Flappy_PySide_UI':
            w.close()

    parent = None
    if IN_MAYA:
        parent = get_maya_main_window()
    dlg = FlappyUI(parent)
    dlg.setObjectName('Flappy_PySide_UI')
    dlg.show()
    return dlg


if __name__ == '__main__':
    app = None
    if not QtWidgets.QApplication.instance():
        app = QtWidgets.QApplication(sys.argv)
    dlg = show_flappy_ui()
    if app:
        sys.exit(app.exec_())
