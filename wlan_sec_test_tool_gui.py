# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'wlan_sec_test_tool_gui.ui'
##
## Created by: Qt User Interface Compiler version 6.12.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QMetaObject, QSize, Qt)
from PySide6.QtWidgets import (QComboBox, QDoubleSpinBox, QFrame,
    QGridLayout, QHBoxLayout, QLabel, QPushButton, QSizePolicy,
    QTextEdit, QVBoxLayout, QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.setWindowModality(Qt.WindowModality.WindowModal)
        MainWindow.resize(700, 720)
        MainWindow.setMinimumSize(QSize(560, 600))
        MainWindow.setStyleSheet(u"QMainWindow, #centralwidget {\n"
"    background-color: #F1F5F9;\n"
"    color: #1E293B;\n"
"    font-family: \"Microsoft YaHei UI\", \"PingFang SC\", \"Segoe UI\", sans-serif;\n"
"    font-size: 13px;\n"
"}\n"
"#headerCard {\n"
"    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1D4ED8, stop:1 #3B82F6);\n"
"    border: none;\n"
"    border-radius: 12px;\n"
"}\n"
"#lbl_title {\n"
"    color: #FFFFFF;\n"
"    font-size: 20px;\n"
"    font-weight: 700;\n"
"}\n"
"#lbl_subtitle {\n"
"    color: #DBEAFE;\n"
"    font-size: 12px;\n"
"}\n"
"#configCard, #logCard {\n"
"    background-color: #FFFFFF;\n"
"    border: 1px solid #E2E8F0;\n"
"    border-radius: 10px;\n"
"}\n"
"#configCard QLabel {\n"
"    color: #334155;\n"
"    font-weight: 600;\n"
"}\n"
"#lbl_scan_time, #lbl_connect_time {\n"
"    min-width: 86px;\n"
"}\n"
"QComboBox, QDoubleSpinBox {\n"
"    background-color: #FFFFFF;\n"
"    border: 1px solid #CBD5E1;\n"
"    border-radius: 6px;\n"
"    padding: 4px 8px;\n"
"    min-height: 26px;\n"
"    c"
                        "olor: #1E293B;\n"
"    selection-background-color: #3B82F6;\n"
"}\n"
"QComboBox:hover, QDoubleSpinBox:hover {\n"
"    border: 1px solid #94A3B8;\n"
"}\n"
"QComboBox:focus, QDoubleSpinBox:focus {\n"
"    border: 1px solid #3B82F6;\n"
"}\n"
"QComboBox::drop-down {\n"
"    border: none;\n"
"    width: 24px;\n"
"}\n"
"QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {\n"
"    background: transparent;\n"
"    border: none;\n"
"    width: 16px;\n"
"}\n"
"#lbl_using_pwd_file {\n"
"    background-color: #EFF6FF;\n"
"    border: 1px solid #BFDBFE;\n"
"    border-radius: 8px;\n"
"    color: #1E40AF;\n"
"    padding: 6px;\n"
"    font-weight: 600;\n"
"}\n"
"QPushButton {\n"
"    border: none;\n"
"    border-radius: 8px;\n"
"    padding: 8px 12px;\n"
"    min-height: 34px;\n"
"    color: #FFFFFF;\n"
"    font-weight: 600;\n"
"    background-color: #64748B;\n"
"}\n"
"QPushButton:hover {\n"
"    background-color: #475569;\n"
"}\n"
"QPushButton:pressed {\n"
"    background-color: #334155;\n"
"}\n"
"QPushButton:disabled"
                        " {\n"
"    background-color: #CBD5E1;\n"
"    color: #F8FAFC;\n"
"}\n"
"#btn_change_pwd_file { background-color: #64748B; }\n"
"#btn_change_pwd_file:hover { background-color: #475569; }\n"
"#btn_refresh_wifi { background-color: #0EA5E9; }\n"
"#btn_refresh_wifi:hover { background-color: #0284C7; }\n"
"#btn_start { background-color: #2563EB; }\n"
"#btn_start:hover { background-color: #1D4ED8; }\n"
"#btn_pause_or_resume { background-color: #F59E0B; }\n"
"#btn_pause_or_resume:hover { background-color: #D97706; }\n"
"#btn_stop { background-color: #EF4444; }\n"
"#btn_stop:hover { background-color: #DC2626; }\n"
"#txt_log_msg_info {\n"
"    background-color: #FFFFFF;\n"
"    border: none;\n"
"    border-radius: 8px;\n"
"    color: #1E293B;\n"
"    font-family: \"Consolas\", \"Microsoft YaHei UI\", monospace;\n"
"    font-size: 12px;\n"
"}\n"
"QScrollBar:vertical {\n"
"    background: #F1F5F9;\n"
"    width: 8px;\n"
"    margin: 0px;\n"
"}\n"
"QScrollBar::handle:vertical {\n"
"    background: #CBD5E1;\n"
"    border-r"
                        "adius: 4px;\n"
"    min-height: 20px;\n"
"}\n"
"QScrollBar::handle:vertical:hover {\n"
"    background: #94A3B8;\n"
"}\n"
"QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {\n"
"    height: 0px;\n"
"}")
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.mainLayout = QVBoxLayout(self.centralwidget)
        self.mainLayout.setSpacing(14)
        self.mainLayout.setObjectName(u"mainLayout")
        self.mainLayout.setContentsMargins(20, 20, 20, 20)
        self.headerCard = QFrame(self.centralwidget)
        self.headerCard.setObjectName(u"headerCard")
        self.headerLayout = QVBoxLayout(self.headerCard)
        self.headerLayout.setSpacing(4)
        self.headerLayout.setObjectName(u"headerLayout")
        self.headerLayout.setContentsMargins(20, 16, 20, 16)
        self.lbl_title = QLabel(self.headerCard)
        self.lbl_title.setObjectName(u"lbl_title")

        self.headerLayout.addWidget(self.lbl_title)

        self.lbl_subtitle = QLabel(self.headerCard)
        self.lbl_subtitle.setObjectName(u"lbl_subtitle")

        self.headerLayout.addWidget(self.lbl_subtitle)


        self.mainLayout.addWidget(self.headerCard)

        self.configCard = QFrame(self.centralwidget)
        self.configCard.setObjectName(u"configCard")
        self.formLayout = QGridLayout(self.configCard)
        self.formLayout.setObjectName(u"formLayout")
        self.formLayout.setHorizontalSpacing(12)
        self.formLayout.setVerticalSpacing(12)
        self.formLayout.setContentsMargins(20, 18, 20, 18)
        self.lbl_wifi_name = QLabel(self.configCard)
        self.lbl_wifi_name.setObjectName(u"lbl_wifi_name")

        self.formLayout.addWidget(self.lbl_wifi_name, 0, 0, 1, 1)

        self.cbo_wifi_name = QComboBox(self.configCard)
        self.cbo_wifi_name.setObjectName(u"cbo_wifi_name")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.cbo_wifi_name.sizePolicy().hasHeightForWidth())
        self.cbo_wifi_name.setSizePolicy(sizePolicy)
        self.cbo_wifi_name.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.cbo_wifi_name.setEditable(True)

        self.formLayout.addWidget(self.cbo_wifi_name, 0, 1, 1, 1)

        self.lbl_scan_time = QLabel(self.configCard)
        self.lbl_scan_time.setObjectName(u"lbl_scan_time")

        self.formLayout.addWidget(self.lbl_scan_time, 0, 2, 1, 1)

        self.dbl_scan_time = QDoubleSpinBox(self.configCard)
        self.dbl_scan_time.setObjectName(u"dbl_scan_time")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.dbl_scan_time.sizePolicy().hasHeightForWidth())
        self.dbl_scan_time.setSizePolicy(sizePolicy1)
        self.dbl_scan_time.setMinimumSize(QSize(88, 0))
        self.dbl_scan_time.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.dbl_scan_time.setDecimals(1)
        self.dbl_scan_time.setMinimum(1.000000000000000)
        self.dbl_scan_time.setSingleStep(0.500000000000000)
        self.dbl_scan_time.setValue(8.000000000000000)

        self.formLayout.addWidget(self.dbl_scan_time, 0, 3, 1, 1)

        self.lbl_security_type = QLabel(self.configCard)
        self.lbl_security_type.setObjectName(u"lbl_security_type")

        self.formLayout.addWidget(self.lbl_security_type, 1, 0, 1, 1)

        self.cbo_security_type = QComboBox(self.configCard)
        self.cbo_security_type.setObjectName(u"cbo_security_type")
        sizePolicy.setHeightForWidth(self.cbo_security_type.sizePolicy().hasHeightForWidth())
        self.cbo_security_type.setSizePolicy(sizePolicy)
        self.cbo_security_type.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.formLayout.addWidget(self.cbo_security_type, 1, 1, 1, 1)

        self.lbl_connect_time = QLabel(self.configCard)
        self.lbl_connect_time.setObjectName(u"lbl_connect_time")

        self.formLayout.addWidget(self.lbl_connect_time, 1, 2, 1, 1)

        self.dbl_connect_time = QDoubleSpinBox(self.configCard)
        self.dbl_connect_time.setObjectName(u"dbl_connect_time")
        sizePolicy1.setHeightForWidth(self.dbl_connect_time.sizePolicy().hasHeightForWidth())
        self.dbl_connect_time.setSizePolicy(sizePolicy1)
        self.dbl_connect_time.setMinimumSize(QSize(88, 0))
        self.dbl_connect_time.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.dbl_connect_time.setDecimals(1)
        self.dbl_connect_time.setMinimum(1.000000000000000)
        self.dbl_connect_time.setSingleStep(0.500000000000000)
        self.dbl_connect_time.setValue(3.000000000000000)

        self.formLayout.addWidget(self.dbl_connect_time, 1, 3, 1, 1)

        self.lbl_wnic = QLabel(self.configCard)
        self.lbl_wnic.setObjectName(u"lbl_wnic")

        self.formLayout.addWidget(self.lbl_wnic, 2, 0, 1, 1)

        self.cbo_wnic = QComboBox(self.configCard)
        self.cbo_wnic.setObjectName(u"cbo_wnic")
        sizePolicy.setHeightForWidth(self.cbo_wnic.sizePolicy().hasHeightForWidth())
        self.cbo_wnic.setSizePolicy(sizePolicy)
        self.cbo_wnic.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.formLayout.addWidget(self.cbo_wnic, 2, 1, 1, 3)


        self.mainLayout.addWidget(self.configCard)

        self.lbl_using_pwd_file = QLabel(self.centralwidget)
        self.lbl_using_pwd_file.setObjectName(u"lbl_using_pwd_file")
        self.lbl_using_pwd_file.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.mainLayout.addWidget(self.lbl_using_pwd_file)

        self.buttonLayout = QHBoxLayout()
        self.buttonLayout.setSpacing(10)
        self.buttonLayout.setObjectName(u"buttonLayout")
        self.btn_change_pwd_file = QPushButton(self.centralwidget)
        self.btn_change_pwd_file.setObjectName(u"btn_change_pwd_file")

        self.buttonLayout.addWidget(self.btn_change_pwd_file)

        self.btn_refresh_wifi = QPushButton(self.centralwidget)
        self.btn_refresh_wifi.setObjectName(u"btn_refresh_wifi")

        self.buttonLayout.addWidget(self.btn_refresh_wifi)

        self.btn_start = QPushButton(self.centralwidget)
        self.btn_start.setObjectName(u"btn_start")

        self.buttonLayout.addWidget(self.btn_start)

        self.btn_pause_or_resume = QPushButton(self.centralwidget)
        self.btn_pause_or_resume.setObjectName(u"btn_pause_or_resume")

        self.buttonLayout.addWidget(self.btn_pause_or_resume)

        self.btn_stop = QPushButton(self.centralwidget)
        self.btn_stop.setObjectName(u"btn_stop")

        self.buttonLayout.addWidget(self.btn_stop)


        self.mainLayout.addLayout(self.buttonLayout)

        self.logCard = QFrame(self.centralwidget)
        self.logCard.setObjectName(u"logCard")
        self.logLayout = QVBoxLayout(self.logCard)
        self.logLayout.setObjectName(u"logLayout")
        self.logLayout.setContentsMargins(10, 10, 10, 10)
        self.txt_log_msg_info = QTextEdit(self.logCard)
        self.txt_log_msg_info.setObjectName(u"txt_log_msg_info")

        self.logLayout.addWidget(self.txt_log_msg_info)


        self.mainLayout.addWidget(self.logCard)

        MainWindow.setCentralWidget(self.centralwidget)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"\u65e0\u7ebf\u7f51\u7edc\u5b89\u5168\u6d4b\u8bd5\u5de5\u5177v1.3.1 by \u767d\u6052aead", None))
        self.lbl_title.setText(QCoreApplication.translate("MainWindow", u"\u65e0\u7ebf\u7f51\u7edc\u5b89\u5168\u6d4b\u8bd5\u5de5\u5177", None))
        self.lbl_subtitle.setText(QCoreApplication.translate("MainWindow", u"v1.3.1  \u00b7  \u4ec5\u9650\u5df2\u6388\u6743\u7684\u5b89\u5168\u6d4b\u8bd5\u4e0e\u6280\u672f\u5b66\u4e60", None))
        self.lbl_wifi_name.setText(QCoreApplication.translate("MainWindow", u"WiFi\u540d\u79f0:", None))
        self.lbl_scan_time.setText(QCoreApplication.translate("MainWindow", u"\u626b\u63cf\u65f6\u95f4(s):", None))
        self.lbl_security_type.setText(QCoreApplication.translate("MainWindow", u"\u5b89\u5168\u7c7b\u578b:", None))
        self.lbl_connect_time.setText(QCoreApplication.translate("MainWindow", u"\u8fde\u63a5\u95f4\u9694(s):", None))
        self.lbl_wnic.setText(QCoreApplication.translate("MainWindow", u"\u65e0\u7ebf\u7f51\u5361:", None))
        self.lbl_using_pwd_file.setText(QCoreApplication.translate("MainWindow", u"\u6b63\u5728\u4f7f\u7528\u5bc6\u7801\u672c: ", None))
        self.btn_change_pwd_file.setText(QCoreApplication.translate("MainWindow", u"\u66f4\u6362\u5bc6\u7801\u672c", None))
        self.btn_refresh_wifi.setText(QCoreApplication.translate("MainWindow", u"\u626b\u63cfWiFi", None))
        self.btn_start.setText(QCoreApplication.translate("MainWindow", u"\u5f00\u59cb", None))
        self.btn_pause_or_resume.setText(QCoreApplication.translate("MainWindow", u"\u6682\u505c", None))
        self.btn_stop.setText(QCoreApplication.translate("MainWindow", u"\u505c\u6b62", None))
    # retranslateUi

