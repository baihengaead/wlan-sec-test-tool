# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'wlan_sec_test_tool_gui.ui'
##
## Created by: Qt User Interface Compiler version 6.12.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QComboBox, QDoubleSpinBox, QFrame,
    QGridLayout, QHBoxLayout, QLabel, QMainWindow,
    QPushButton, QSizePolicy, QSpacerItem, QStatusBar,
    QTextEdit, QVBoxLayout, QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(740, 780)
        MainWindow.setMinimumSize(QSize(640, 680))
        MainWindow.setStyleSheet(u"QMainWindow, #centralwidget {\n"
"    background-color: #F1F5F9;\n"
"    color: #1E293B;\n"
"    font-family: \"Microsoft YaHei UI\", \"PingFang SC\", \"Segoe UI\", sans-serif;\n"
"    font-size: 13px;\n"
"}\n"
"#headerCard {\n"
"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #1D4ED8, stop:0.55 #2563EB, stop:1 #3B82F6);\n"
"    border: 1px solid #1E40AF;\n"
"    border-radius: 14px;\n"
"}\n"
"#lbl_title {\n"
"    color: #FFFFFF;\n"
"    font-size: 20px;\n"
"    font-weight: 700;\n"
"    letter-spacing: 0.5px;\n"
"}\n"
"#lbl_subtitle {\n"
"    color: #DBEAFE;\n"
"    font-size: 12px;\n"
"}\n"
"#lbl_status {\n"
"    color: #FFFFFF;\n"
"    border-radius: 15px;\n"
"    padding: 6px 16px;\n"
"    font-size: 12px;\n"
"    font-weight: 700;\n"
"    min-width: 84px;\n"
"    border: 1px solid rgba(255, 255, 255, 0.45);\n"
"    background-color: rgba(15, 23, 42, 0.28);\n"
"}\n"
"#lbl_status[statusState=\"idle\"] {\n"
"    background-color: rgba(30, 64, 175, 0.55);\n"
"}\n"
"#lbl_status[statusState=\"sca"
                        "nning\"] {\n"
"    background-color: #0EA5E9;\n"
"}\n"
"#lbl_status[statusState=\"testing\"] {\n"
"    background-color: #4F46E5;\n"
"}\n"
"#lbl_status[statusState=\"paused\"] {\n"
"    background-color: #F59E0B;\n"
"}\n"
"#lbl_status[statusState=\"stopped\"] {\n"
"    background-color: #EF4444;\n"
"}\n"
"#configCard, #pwdCard, #logCard {\n"
"    background-color: #FFFFFF;\n"
"    border: 1px solid #E2E8F0;\n"
"    border-radius: 12px;\n"
"}\n"
"#configCard QLabel {\n"
"    color: #334155;\n"
"    font-weight: 600;\n"
"}\n"
"#lbl_wifi_name, #lbl_security_type, #lbl_wnic, #lbl_scan_time, #lbl_connect_time {\n"
"    min-width: 84px;\n"
"}\n"
"QComboBox, QDoubleSpinBox {\n"
"    background-color: #FFFFFF;\n"
"    color: #0F172A;\n"
"    border: 1px solid #CBD5E1;\n"
"    border-radius: 8px;\n"
"    padding: 5px 10px;\n"
"    min-height: 28px;\n"
"    selection-background-color: #3B82F6;\n"
"    selection-color: #FFFFFF;\n"
"}\n"
"QComboBox:hover, QDoubleSpinBox:hover {\n"
"    border: 1px solid #94A3B8;\n"
"    b"
                        "ackground-color: #F8FAFC;\n"
"}\n"
"QComboBox:focus, QDoubleSpinBox:focus {\n"
"    border: 1px solid #2563EB;\n"
"}\n"
"QComboBox:disabled, QDoubleSpinBox:disabled {\n"
"    background-color: #F1F5F9;\n"
"    color: #94A3B8;\n"
"    border-color: #E2E8F0;\n"
"}\n"
"QComboBox::drop-down {\n"
"    border: none;\n"
"    width: 26px;\n"
"}\n"
"QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {\n"
"    background: transparent;\n"
"    border: none;\n"
"    width: 18px;\n"
"}\n"
"#lbl_using_pwd_file {\n"
"    background-color: #EFF6FF;\n"
"    border: 1px solid #BFDBFE;\n"
"    border-radius: 8px;\n"
"    color: #1E40AF;\n"
"    padding: 8px 12px;\n"
"    font-weight: 600;\n"
"}\n"
"QPushButton {\n"
"    border: none;\n"
"    border-radius: 8px;\n"
"    padding: 8px 14px;\n"
"    min-height: 34px;\n"
"    color: #FFFFFF;\n"
"    font-weight: 600;\n"
"    background-color: #64748B;\n"
"}\n"
"QPushButton:hover {\n"
"    background-color: #475569;\n"
"}\n"
"QPushButton:pressed {\n"
"    background-color: #334155"
                        ";\n"
"}\n"
"QPushButton:disabled {\n"
"    background-color: #CBD5E1;\n"
"    color: #F8FAFC;\n"
"}\n"
"#btn_change_pwd_file {\n"
"    background-color: #64748B;\n"
"    padding: 8px 16px;\n"
"}\n"
"#btn_change_pwd_file:hover {\n"
"    background-color: #475569;\n"
"}\n"
"#btn_refresh_wifi {\n"
"    background-color: #0EA5E9;\n"
"}\n"
"#btn_refresh_wifi:hover {\n"
"    background-color: #0284C7;\n"
"}\n"
"#btn_refresh_wifi:pressed {\n"
"    background-color: #0369A1;\n"
"}\n"
"#btn_start {\n"
"    background-color: #2563EB;\n"
"}\n"
"#btn_start:hover {\n"
"    background-color: #1D4ED8;\n"
"}\n"
"#btn_start:pressed {\n"
"    background-color: #1E40AF;\n"
"}\n"
"#btn_pause_or_resume {\n"
"    background-color: #F59E0B;\n"
"}\n"
"#btn_pause_or_resume:hover {\n"
"    background-color: #D97706;\n"
"}\n"
"#btn_pause_or_resume:pressed {\n"
"    background-color: #B45309;\n"
"}\n"
"#btn_stop {\n"
"    background-color: #EF4444;\n"
"}\n"
"#btn_stop:hover {\n"
"    background-color: #DC2626;\n"
"}\n"
"#btn_stop:pressed"
                        " {\n"
"    background-color: #B91C1C;\n"
"}\n"
"#btn_refresh_wifi:disabled, #btn_start:disabled, #btn_pause_or_resume:disabled, #btn_stop:disabled, #btn_change_pwd_file:disabled {\n"
"    background-color: #CBD5E1;\n"
"    color: #F8FAFC;\n"
"}\n"
"#lbl_log_title {\n"
"    color: #0F172A;\n"
"    font-size: 14px;\n"
"    font-weight: 700;\n"
"}\n"
"#btn_clear_log {\n"
"    background-color: transparent;\n"
"    color: #64748B;\n"
"    border: 1px solid #E2E8F0;\n"
"    border-radius: 6px;\n"
"    padding: 3px 10px;\n"
"    min-height: 24px;\n"
"    font-size: 12px;\n"
"    font-weight: 600;\n"
"}\n"
"#btn_clear_log:hover {\n"
"    background-color: #EFF6FF;\n"
"    color: #2563EB;\n"
"    border-color: #BFDBFE;\n"
"}\n"
"#btn_clear_log:pressed {\n"
"    background-color: #DBEAFE;\n"
"}\n"
"#txt_log_msg_info {\n"
"    background-color: #FFFFFF;\n"
"    border: 1px solid #E2E8F0;\n"
"    border-radius: 8px;\n"
"    color: #1E293B;\n"
"    padding: 6px;\n"
"    font-family: \"Consolas\", \"Microsoft YaHei UI\", m"
                        "onospace;\n"
"    font-size: 12px;\n"
"    selection-background-color: #BFDBFE;\n"
"    selection-color: #0F172A;\n"
"}\n"
"QScrollBar:vertical {\n"
"    background: #F1F5F9;\n"
"    width: 8px;\n"
"    margin: 0px;\n"
"}\n"
"QScrollBar::handle:vertical {\n"
"    background: #CBD5E1;\n"
"    border-radius: 4px;\n"
"    min-height: 24px;\n"
"}\n"
"QScrollBar::handle:vertical:hover {\n"
"    background: #94A3B8;\n"
"}\n"
"QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {\n"
"    height: 0px;\n"
"}\n"
"QStatusBar {\n"
"    background-color: transparent;\n"
"    color: #64748B;\n"
"    font-size: 12px;\n"
"}\n"
"QStatusBar::item {\n"
"    border: none;\n"
"}\n"
"")
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.mainLayout = QVBoxLayout(self.centralwidget)
        self.mainLayout.setSpacing(14)
        self.mainLayout.setObjectName(u"mainLayout")
        self.mainLayout.setContentsMargins(20, 20, 20, 12)
        self.headerCard = QFrame(self.centralwidget)
        self.headerCard.setObjectName(u"headerCard")
        self.headerCard.setFrameShape(QFrame.Shape.NoFrame)
        self.headerLayout = QHBoxLayout(self.headerCard)
        self.headerLayout.setSpacing(12)
        self.headerLayout.setObjectName(u"headerLayout")
        self.headerLayout.setContentsMargins(22, 18, 22, 18)
        self.headerTextLayout = QVBoxLayout()
        self.headerTextLayout.setSpacing(4)
        self.headerTextLayout.setObjectName(u"headerTextLayout")
        self.lbl_title = QLabel(self.headerCard)
        self.lbl_title.setObjectName(u"lbl_title")

        self.headerTextLayout.addWidget(self.lbl_title)

        self.lbl_subtitle = QLabel(self.headerCard)
        self.lbl_subtitle.setObjectName(u"lbl_subtitle")

        self.headerTextLayout.addWidget(self.lbl_subtitle)


        self.headerLayout.addLayout(self.headerTextLayout)

        self.lbl_status = QLabel(self.headerCard)
        self.lbl_status.setObjectName(u"lbl_status")
        self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.headerLayout.addWidget(self.lbl_status, 0, Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignVCenter)

        self.headerLayout.setStretch(0, 1)

        self.mainLayout.addWidget(self.headerCard)

        self.configCard = QFrame(self.centralwidget)
        self.configCard.setObjectName(u"configCard")
        self.configCard.setFrameShape(QFrame.Shape.NoFrame)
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
        self.cbo_wifi_name.setEditable(True)

        self.formLayout.addWidget(self.cbo_wifi_name, 0, 1, 1, 3)

        self.lbl_security_type = QLabel(self.configCard)
        self.lbl_security_type.setObjectName(u"lbl_security_type")

        self.formLayout.addWidget(self.lbl_security_type, 1, 0, 1, 1)

        self.cbo_security_type = QComboBox(self.configCard)
        self.cbo_security_type.setObjectName(u"cbo_security_type")
        sizePolicy.setHeightForWidth(self.cbo_security_type.sizePolicy().hasHeightForWidth())
        self.cbo_security_type.setSizePolicy(sizePolicy)

        self.formLayout.addWidget(self.cbo_security_type, 1, 1, 1, 1)

        self.lbl_scan_time = QLabel(self.configCard)
        self.lbl_scan_time.setObjectName(u"lbl_scan_time")
        self.lbl_scan_time.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignVCenter)

        self.formLayout.addWidget(self.lbl_scan_time, 1, 2, 1, 1)

        self.dbl_scan_time = QDoubleSpinBox(self.configCard)
        self.dbl_scan_time.setObjectName(u"dbl_scan_time")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.dbl_scan_time.sizePolicy().hasHeightForWidth())
        self.dbl_scan_time.setSizePolicy(sizePolicy1)
        self.dbl_scan_time.setMinimumSize(QSize(96, 0))
        self.dbl_scan_time.setDecimals(1)
        self.dbl_scan_time.setMinimum(1.000000000000000)
        self.dbl_scan_time.setSingleStep(0.500000000000000)
        self.dbl_scan_time.setValue(8.000000000000000)

        self.formLayout.addWidget(self.dbl_scan_time, 1, 3, 1, 1)

        self.lbl_wnic = QLabel(self.configCard)
        self.lbl_wnic.setObjectName(u"lbl_wnic")

        self.formLayout.addWidget(self.lbl_wnic, 2, 0, 1, 1)

        self.cbo_wnic = QComboBox(self.configCard)
        self.cbo_wnic.setObjectName(u"cbo_wnic")
        sizePolicy.setHeightForWidth(self.cbo_wnic.sizePolicy().hasHeightForWidth())
        self.cbo_wnic.setSizePolicy(sizePolicy)

        self.formLayout.addWidget(self.cbo_wnic, 2, 1, 1, 1)

        self.lbl_connect_time = QLabel(self.configCard)
        self.lbl_connect_time.setObjectName(u"lbl_connect_time")
        self.lbl_connect_time.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignVCenter)

        self.formLayout.addWidget(self.lbl_connect_time, 2, 2, 1, 1)

        self.dbl_connect_time = QDoubleSpinBox(self.configCard)
        self.dbl_connect_time.setObjectName(u"dbl_connect_time")
        sizePolicy1.setHeightForWidth(self.dbl_connect_time.sizePolicy().hasHeightForWidth())
        self.dbl_connect_time.setSizePolicy(sizePolicy1)
        self.dbl_connect_time.setMinimumSize(QSize(96, 0))
        self.dbl_connect_time.setDecimals(1)
        self.dbl_connect_time.setMinimum(1.000000000000000)
        self.dbl_connect_time.setSingleStep(0.500000000000000)
        self.dbl_connect_time.setValue(3.000000000000000)

        self.formLayout.addWidget(self.dbl_connect_time, 2, 3, 1, 1)


        self.mainLayout.addWidget(self.configCard)

        self.pwdCard = QFrame(self.centralwidget)
        self.pwdCard.setObjectName(u"pwdCard")
        self.pwdCard.setFrameShape(QFrame.Shape.NoFrame)
        self.pwdLayout = QHBoxLayout(self.pwdCard)
        self.pwdLayout.setSpacing(12)
        self.pwdLayout.setObjectName(u"pwdLayout")
        self.pwdLayout.setContentsMargins(16, 12, 16, 12)
        self.lbl_using_pwd_file = QLabel(self.pwdCard)
        self.lbl_using_pwd_file.setObjectName(u"lbl_using_pwd_file")
        sizePolicy2 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        sizePolicy2.setHorizontalStretch(0)
        sizePolicy2.setVerticalStretch(0)
        sizePolicy2.setHeightForWidth(self.lbl_using_pwd_file.sizePolicy().hasHeightForWidth())
        self.lbl_using_pwd_file.setSizePolicy(sizePolicy2)
        self.lbl_using_pwd_file.setAlignment(Qt.AlignmentFlag.AlignLeading|Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignVCenter)
        self.lbl_using_pwd_file.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        self.pwdLayout.addWidget(self.lbl_using_pwd_file)

        self.btn_change_pwd_file = QPushButton(self.pwdCard)
        self.btn_change_pwd_file.setObjectName(u"btn_change_pwd_file")
        self.btn_change_pwd_file.setMinimumSize(QSize(120, 0))

        self.pwdLayout.addWidget(self.btn_change_pwd_file)


        self.mainLayout.addWidget(self.pwdCard)

        self.actionBar = QWidget(self.centralwidget)
        self.actionBar.setObjectName(u"actionBar")
        self.actionLayout = QHBoxLayout(self.actionBar)
        self.actionLayout.setSpacing(10)
        self.actionLayout.setObjectName(u"actionLayout")
        self.actionLayout.setContentsMargins(0, 0, 0, 0)
        self.btn_refresh_wifi = QPushButton(self.actionBar)
        self.btn_refresh_wifi.setObjectName(u"btn_refresh_wifi")
        sizePolicy.setHeightForWidth(self.btn_refresh_wifi.sizePolicy().hasHeightForWidth())
        self.btn_refresh_wifi.setSizePolicy(sizePolicy)

        self.actionLayout.addWidget(self.btn_refresh_wifi)

        self.btn_start = QPushButton(self.actionBar)
        self.btn_start.setObjectName(u"btn_start")
        sizePolicy.setHeightForWidth(self.btn_start.sizePolicy().hasHeightForWidth())
        self.btn_start.setSizePolicy(sizePolicy)

        self.actionLayout.addWidget(self.btn_start)

        self.btn_pause_or_resume = QPushButton(self.actionBar)
        self.btn_pause_or_resume.setObjectName(u"btn_pause_or_resume")
        sizePolicy.setHeightForWidth(self.btn_pause_or_resume.sizePolicy().hasHeightForWidth())
        self.btn_pause_or_resume.setSizePolicy(sizePolicy)

        self.actionLayout.addWidget(self.btn_pause_or_resume)

        self.btn_stop = QPushButton(self.actionBar)
        self.btn_stop.setObjectName(u"btn_stop")
        sizePolicy.setHeightForWidth(self.btn_stop.sizePolicy().hasHeightForWidth())
        self.btn_stop.setSizePolicy(sizePolicy)

        self.actionLayout.addWidget(self.btn_stop)


        self.mainLayout.addWidget(self.actionBar)

        self.logCard = QFrame(self.centralwidget)
        self.logCard.setObjectName(u"logCard")
        self.logCard.setFrameShape(QFrame.Shape.NoFrame)
        sizePolicy3 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        sizePolicy3.setHorizontalStretch(0)
        sizePolicy3.setVerticalStretch(1)
        sizePolicy3.setHeightForWidth(self.logCard.sizePolicy().hasHeightForWidth())
        self.logCard.setSizePolicy(sizePolicy3)
        self.logLayout = QVBoxLayout(self.logCard)
        self.logLayout.setSpacing(8)
        self.logLayout.setObjectName(u"logLayout")
        self.logLayout.setContentsMargins(16, 12, 16, 14)
        self.logHeaderLayout = QHBoxLayout()
        self.logHeaderLayout.setSpacing(8)
        self.logHeaderLayout.setObjectName(u"logHeaderLayout")
        self.lbl_log_title = QLabel(self.logCard)
        self.lbl_log_title.setObjectName(u"lbl_log_title")

        self.logHeaderLayout.addWidget(self.lbl_log_title)

        self.logHeaderSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.logHeaderLayout.addItem(self.logHeaderSpacer)

        self.btn_clear_log = QPushButton(self.logCard)
        self.btn_clear_log.setObjectName(u"btn_clear_log")

        self.logHeaderLayout.addWidget(self.btn_clear_log)


        self.logLayout.addLayout(self.logHeaderLayout)

        self.txt_log_msg_info = QTextEdit(self.logCard)
        self.txt_log_msg_info.setObjectName(u"txt_log_msg_info")
        sizePolicy3.setHeightForWidth(self.txt_log_msg_info.sizePolicy().hasHeightForWidth())
        self.txt_log_msg_info.setSizePolicy(sizePolicy3)
        self.txt_log_msg_info.setMinimumSize(QSize(0, 220))
        self.txt_log_msg_info.setReadOnly(True)

        self.logLayout.addWidget(self.txt_log_msg_info)


        self.mainLayout.addWidget(self.logCard)

        MainWindow.setCentralWidget(self.centralwidget)
        self.statusBar = QStatusBar(MainWindow)
        self.statusBar.setObjectName(u"statusBar")
        MainWindow.setStatusBar(self.statusBar)
#if QT_CONFIG(shortcut)
        self.lbl_wifi_name.setBuddy(self.cbo_wifi_name)
        self.lbl_security_type.setBuddy(self.cbo_security_type)
        self.lbl_scan_time.setBuddy(self.dbl_scan_time)
        self.lbl_wnic.setBuddy(self.cbo_wnic)
        self.lbl_connect_time.setBuddy(self.dbl_connect_time)
#endif // QT_CONFIG(shortcut)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"\u65e0\u7ebf\u7f51\u7edc\u5b89\u5168\u6d4b\u8bd5\u5de5\u5177 v1.3.1 by \u767d\u6052aead", None))
        self.lbl_title.setText(QCoreApplication.translate("MainWindow", u"\u65e0\u7ebf\u7f51\u7edc\u5b89\u5168\u6d4b\u8bd5\u5de5\u5177", None))
        self.lbl_subtitle.setText(QCoreApplication.translate("MainWindow", u"v1.3.1  \u00b7  \u4ec5\u9650\u5df2\u6388\u6743\u7684\u5b89\u5168\u6d4b\u8bd5\u4e0e\u6280\u672f\u5b66\u4e60", None))
        self.lbl_status.setText(QCoreApplication.translate("MainWindow", u"\u7a7a\u95f2", None))
        self.lbl_status.setProperty(u"statusState", QCoreApplication.translate("MainWindow", u"idle", None))
        self.lbl_wifi_name.setText(QCoreApplication.translate("MainWindow", u"WiFi\u540d\u79f0:", None))
        self.lbl_security_type.setText(QCoreApplication.translate("MainWindow", u"\u5b89\u5168\u7c7b\u578b:", None))
        self.lbl_scan_time.setText(QCoreApplication.translate("MainWindow", u"\u626b\u63cf\u65f6\u95f4:", None))
        self.dbl_scan_time.setSuffix(QCoreApplication.translate("MainWindow", u" s", None))
        self.lbl_wnic.setText(QCoreApplication.translate("MainWindow", u"\u65e0\u7ebf\u7f51\u5361:", None))
        self.lbl_connect_time.setText(QCoreApplication.translate("MainWindow", u"\u8fde\u63a5\u95f4\u9694:", None))
        self.dbl_connect_time.setSuffix(QCoreApplication.translate("MainWindow", u" s", None))
        self.lbl_using_pwd_file.setText(QCoreApplication.translate("MainWindow", u"\u6b63\u5728\u4f7f\u7528\u5bc6\u7801\u672c: (\u65e0)", None))
        self.btn_change_pwd_file.setText(QCoreApplication.translate("MainWindow", u"\u66f4\u6362\u5bc6\u7801\u672c", None))
        self.btn_refresh_wifi.setText(QCoreApplication.translate("MainWindow", u"\u626b\u63cfWiFi", None))
        self.btn_start.setText(QCoreApplication.translate("MainWindow", u"\u5f00\u59cb", None))
        self.btn_pause_or_resume.setText(QCoreApplication.translate("MainWindow", u"\u6682\u505c", None))
        self.btn_stop.setText(QCoreApplication.translate("MainWindow", u"\u505c\u6b62", None))
        self.lbl_log_title.setText(QCoreApplication.translate("MainWindow", u"\u8fd0\u884c\u65e5\u5fd7", None))
        self.btn_clear_log.setText(QCoreApplication.translate("MainWindow", u"\u6e05\u7a7a\u65e5\u5fd7", None))
    # retranslateUi

