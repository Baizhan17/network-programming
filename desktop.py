import sys
import socket
import threading

from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QTextEdit,
    QLineEdit, QPushButton, QLabel, QHBoxLayout
)
from PyQt5.QtCore import Qt


class ChatClient(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Python Chat")
        self.setGeometry(200, 200, 500, 500)

        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.client.connect(("127.0.0.1", 5551))

        self.nickname = ""

        self.init_ui()
        self.start_receiving()

    def init_ui(self):
        layout = QVBoxLayout()

        # Nickname input
        self.nick_label = QLabel("Enter your nickname:")
        self.nick_input = QLineEdit()
        self.nick_input.returnPressed.connect(self.set_nickname)

        # Chat display
        self.chat_box = QTextEdit()
        self.chat_box.setReadOnly(True)

        # Message input
        msg_layout = QHBoxLayout()
        self.msg_input = QLineEdit()
        self.msg_input.setPlaceholderText("Type a message...")
        self.msg_input.returnPressed.connect(self.send_message)

        self.send_btn = QPushButton("Send")
        self.send_btn.setStyleSheet("""
            QPushButton {
            background-color: red;
            color: white;
            border-radius: 8px;
            padding: 6px;
            font-weight: bold;
        }
        QPushButton:hover {
        background-color: darkred;
        }
        """)
        self.send_btn.clicked.connect(self.send_message)

        msg_layout.addWidget(self.msg_input)
        msg_layout.addWidget(self.send_btn)

        layout.addWidget(self.nick_label)
        layout.addWidget(self.nick_input)
        layout.addWidget(self.chat_box)
        layout.addLayout(msg_layout)

        self.setLayout(layout)

    def set_nickname(self):
        self.nickname = self.nick_input.text()
        self.nick_input.setDisabled(True)
        self.chat_box.append(f"Connected as {self.nickname}")

    def receive(self):
        while True:
            try:
                message = self.client.recv(1024).decode("ascii")

                if message == "NICK":
                    self.client.send(self.nickname.encode("ascii"))
                else:
                    self.chat_box.append(message)

            except:
                self.chat_box.append("Connection error")
                self.client.close()
                break

    def send_message(self):
        if self.nickname == "":
            return

        message = f"{self.nickname}: {self.msg_input.text()}"
        self.client.send(message.encode("ascii"))
        self.msg_input.clear()

    def start_receiving(self):
        thread = threading.Thread(target=self.receive)
        thread.daemon = True
        thread.start()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ChatClient()
    window.show()
    sys.exit(app.exec_())