import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTextEdit, QComboBox, QFileDialog, QMessageBox
)
from PyQt6.QtCore import Qt
import subprocess

class SequenceExecutorUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("序列执行器控制台")
        self.setGeometry(100, 100, 600, 400)
        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        # 标题
        title_label = QLabel("数据采集车序列执行器")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("font-size: 22px; font-weight: bold;")
        main_layout.addWidget(title_label)

        # JSON文件选择区
        file_layout = QHBoxLayout()
        self.json_combo = QComboBox()
        self.refresh_json_files()
        file_layout.addWidget(QLabel("选择序列JSON文件:"))
        file_layout.addWidget(self.json_combo)
        self.browse_btn = QPushButton("浏览...")
        self.browse_btn.clicked.connect(self.browse_json_file)
        file_layout.addWidget(self.browse_btn)
        main_layout.addLayout(file_layout)

        # 执行按钮
        self.run_btn = QPushButton("执行序列")
        self.run_btn.clicked.connect(self.run_sequence)
        main_layout.addWidget(self.run_btn)

        # 日志显示区
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        main_layout.addWidget(QLabel("执行日志:"))
        main_layout.addWidget(self.log_text)

    def refresh_json_files(self):
        self.json_combo.clear()
        json_files = [f for f in os.listdir(os.getcwd()) if f.endswith('.json')]
        self.json_combo.addItems(json_files)

    def browse_json_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "选择JSON序列文件", os.getcwd(), "JSON Files (*.json)")
        if file_path:
            file_name = os.path.basename(file_path)
            if file_name not in [self.json_combo.itemText(i) for i in range(self.json_combo.count())]:
                self.json_combo.addItem(file_name)
            self.json_combo.setCurrentText(file_name)

    def run_sequence(self):
        json_file = self.json_combo.currentText()
        if not json_file:
            QMessageBox.warning(self, "未选择文件", "请先选择一个JSON序列文件！")
            return
        self.log_text.clear()
        self.log_text.append(f"开始执行: {json_file}\n")
        # 调用 sequence_executor.py
        try:
            process = subprocess.Popen([
                sys.executable, "sequence_executor.py", json_file, "--log-all-off"
            ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            for line in process.stdout:
                self.log_text.append(line)
            process.wait()
            self.log_text.append("\n执行完成！")
        except Exception as e:
            self.log_text.append(f"\n执行失败: {e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SequenceExecutorUI()
    window.show()
    sys.exit(app.exec())
