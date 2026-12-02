# -*- coding: utf-8 -*-
"""
Modul deadline_sidebar
Implementasi Sidebar UI Element Factory untuk ekstensi Pengingat Deadline LibreOffice.
Mengonversi elemen-elemen kontrol layout DeadlinePanelDialog menjadi kontrol Python LibreOffice UNO AWT
secara terprogram di atas parent_window menggunakan:
- createInstance("com.sun.star.awt.UnoControl*Model")
- createInstance("com.sun.star.awt.UnoControl*")
"""

import os
import sys

# Tambahkan direktori modul saat ini ke sys.path agar impor lokal selalu berhasil
_current_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ""
if _current_dir and _current_dir not in sys.path:
    sys.path.insert(0, _current_dir)

import uno
import unohelper
from com.sun.star.awt import XActionListener, XWindowListener
from com.sun.star.awt.PosSize import WIDTH, POSSIZE
from com.sun.star.lang import XComponent
from com.sun.star.ui import LayoutSize, XSidebarPanel, XToolPanel, XUIElement, XUIElementFactory
from com.sun.star.ui.UIElementType import TOOLPANEL as UET_TOOLPANEL
import datetime
import threading
import time
PROPERTY_NAME = "DokumenDeadline"


class DeadlinePanelUI:
    """
    Kelas UI untuk membuat dan memasang kontrol AWT programatik berdasarkan layout DeadlinePanelDialog.
    Menggunakan com.sun.star.awt.UnoControl*Model dan com.sun.star.awt.UnoControl*.
    """

    def __init__(self, parent_window, ctx=None):
        self.ctx = ctx if ctx is not None else uno.getComponentContext()
        self.service_manager = self.ctx.getServiceManager()
        self.toolkit = self.service_manager.createInstanceWithContext(
            "com.sun.star.awt.Toolkit", self.ctx
        )
        self.parent_window = parent_window

        self.models = {}
        self.controls = {}

        self._create_controls()

    def _create_control_instance(self, model_service, control_service, name):
        model = self.service_manager.createInstance(model_service)
        control = self.service_manager.createInstance(control_service)
        control.setModel(model)
        self.models[name] = model
        self.controls[name] = control
        return model, control

    def _attach_control(self, name, control):
        if hasattr(self.parent_window, "addControl"):
            try:
                self.parent_window.addControl(name, control)
            except Exception:
                pass

        if self.parent_window is not None and hasattr(control, "createPeer"):
            try:
                peer = (
                    self.parent_window.getPeer()
                    if hasattr(self.parent_window, "getPeer")
                    else self.parent_window
                )
                control.createPeer(self.toolkit, peer)
            except Exception:
                pass

    def _create_controls(self):
        # 1. labelJudul (<dlg:text dlg:id="labelJudul">)
        self.labelJudulModel, self.labelJudul = self._create_control_instance(
            "com.sun.star.awt.UnoControlFixedTextModel",
            "com.sun.star.awt.UnoControlFixedText",
            "labelJudul",
        )
        self.labelJudulModel.Name = "labelJudul"
        self.labelJudulModel.TabIndex = 0
        self.labelJudulModel.PositionX = 4
        self.labelJudulModel.PositionY = 7
        self.labelJudulModel.Width = 80
        self.labelJudulModel.Height = 10
        self.labelJudulModel.Label = "Pengingat Deadline"
        self._attach_control("labelJudul", self.labelJudul)

        # 2. labelDeadline (<dlg:text dlg:id="labelDeadline">)
        self.labelDeadlineModel, self.labelDeadline = self._create_control_instance(
            "com.sun.star.awt.UnoControlFixedTextModel",
            "com.sun.star.awt.UnoControlFixedText",
            "labelDeadline",
        )
        self.labelDeadlineModel.Name = "labelDeadline"
        self.labelDeadlineModel.TabIndex = 1
        self.labelDeadlineModel.PositionX = 4
        self.labelDeadlineModel.PositionY = 20
        self.labelDeadlineModel.Width = 97
        self.labelDeadlineModel.Height = 13
        self.labelDeadlineModel.Label = "Deadline saat ini: belum diatur"
        self._attach_control("labelDeadline", self.labelDeadline)

        # 3. labelCountdown (<dlg:text dlg:id="labelCountdown">)
        self.labelCountdownModel, self.labelCountdown = self._create_control_instance(
            "com.sun.star.awt.UnoControlFixedTextModel",
            "com.sun.star.awt.UnoControlFixedText",
            "labelCountdown",
        )
        self.labelCountdownModel.Name = "labelCountdown"
        self.labelCountdownModel.TabIndex = 7
        self.labelCountdownModel.PositionX = 4
        self.labelCountdownModel.PositionY = 32
        self.labelCountdownModel.Width = 166
        self.labelCountdownModel.Height = 15
        self.labelCountdownModel.Label = "00 hari 00 jam 00 menit 00 detik"
        self.labelCountdownModel.Align = 1  # 0: left, 1: center, 2: right
        self.labelCountdownModel.VerticalAlign = MIDDLE
        self._attach_control("labelCountdown", self.labelCountdown)

        # 4. deadlineFrameSetting (<dlg:titledbox dlg:id="deadlineFrameSetting">)
        self.deadlineFrameSettingModel, self.deadlineFrameSetting = (
            self._create_control_instance(
                "com.sun.star.awt.UnoControlGroupBoxModel",
                "com.sun.star.awt.UnoControlGroupBox",
                "deadlineFrameSetting",
            )
        )
        self.deadlineFrameSettingModel.Name = "deadlineFrameSetting"
        self.deadlineFrameSettingModel.TabIndex = 2
        self.deadlineFrameSettingModel.PositionX = 4
        self.deadlineFrameSettingModel.PositionY = 48
        self.deadlineFrameSettingModel.Width = 166
        self.deadlineFrameSettingModel.Height = 72
        self.deadlineFrameSettingModel.Label = "Pengaturan"
        self._attach_control("deadlineFrameSetting", self.deadlineFrameSetting)

        # 5. labelDeadlineSetting (<dlg:text dlg:id="labelDeadlineSetting">)
        self.labelDeadlineSettingModel, self.labelDeadlineSetting = (
            self._create_control_instance(
                "com.sun.star.awt.UnoControlFixedTextModel",
                "com.sun.star.awt.UnoControlFixedText",
                "labelDeadlineSetting",
            )
        )
        self.labelDeadlineSettingModel.Name = "labelDeadlineSetting"
        self.labelDeadlineSettingModel.TabIndex = 3
        self.labelDeadlineSettingModel.PositionX = 11
        self.labelDeadlineSettingModel.PositionY = 60
        self.labelDeadlineSettingModel.Width = 52
        self.labelDeadlineSettingModel.Height = 10
        self.labelDeadlineSettingModel.Label = "Deadline"
        self._attach_control("labelDeadlineSetting", self.labelDeadlineSetting)

        # 6. datefieldDeadlineSetting (<dlg:datefield dlg:id="datefieldDeadlineSetting">)
        self.datefieldDeadlineSettingModel, self.datefieldDeadlineSetting = (
            self._create_control_instance(
                "com.sun.star.awt.UnoControlDateFieldModel",
                "com.sun.star.awt.UnoControlDateField",
                "datefieldDeadlineSetting",
            )
        )
        self.datefieldDeadlineSettingModel.Name = "datefieldDeadlineSetting"
        self.datefieldDeadlineSettingModel.TabIndex = 4
        self.datefieldDeadlineSettingModel.PositionX = 11
        self.datefieldDeadlineSettingModel.PositionY = 74
        self.datefieldDeadlineSettingModel.Width = 86
        self.datefieldDeadlineSettingModel.Height = 13
        self.datefieldDeadlineSettingModel.Tag = "Masukkan tanggal deadline"
        self.datefieldDeadlineSettingModel.HelpText = "Tanggal Deadline"
        self.datefieldDeadlineSettingModel.StrictFormat = True
        self.datefieldDeadlineSettingModel.DateFormat = 7  # short_DDMMYYYY
        self.datefieldDeadlineSettingModel.Dropdown = True
        self._attach_control(
            "datefieldDeadlineSetting", self.datefieldDeadlineSetting
        )

        # 7. timefieldDeadlineSettings (<dlg:timefield dlg:id="timefieldDeadlineSettings">)
        self.timefieldDeadlineSettingsModel, self.timefieldDeadlineSettings = (
            self._create_control_instance(
                "com.sun.star.awt.UnoControlTimeFieldModel",
                "com.sun.star.awt.UnoControlTimeField",
                "timefieldDeadlineSettings",
            )
        )
        self.timefieldDeadlineSettingsModel.Name = "timefieldDeadlineSettings"
        self.timefieldDeadlineSettingsModel.TabIndex = 5
        self.timefieldDeadlineSettingsModel.PositionX = 100
        self.timefieldDeadlineSettingsModel.PositionY = 74
        self.timefieldDeadlineSettingsModel.Width = 32
        self.timefieldDeadlineSettingsModel.Height = 13
        self.timefieldDeadlineSettingsModel.Tag = "Masukkan jam deadline"
        self.timefieldDeadlineSettingsModel.HelpText = "Waktu Deadline"
        self.timefieldDeadlineSettingsModel.StrictFormat = True
        self.timefieldDeadlineSettingsModel.Spin = True
        self._attach_control(
            "timefieldDeadlineSettings", self.timefieldDeadlineSettings
        )

        # 8. saveButtonSetting (<dlg:button dlg:id="saveButtonSetting">)
        self.saveButtonSettingModel, self.saveButtonSetting = (
            self._create_control_instance(
                "com.sun.star.awt.UnoControlButtonModel",
                "com.sun.star.awt.UnoControlButton",
                "saveButtonSetting",
            )
        )
        self.saveButtonSettingModel.Name = "saveButtonSetting"
        self.saveButtonSettingModel.TabIndex = 6
        self.saveButtonSettingModel.PositionX = 11
        self.saveButtonSettingModel.PositionY = 92
        self.saveButtonSettingModel.Width = 123
        self.saveButtonSettingModel.Height = 22
        self.saveButtonSettingModel.Label = "Simpan Deadline"
        self._attach_control("saveButtonSetting", self.saveButtonSetting)

    def getControl(self, name):
        return self.controls.get(name)

    def getModel(self, name):
        return self.models.get(name)


def log_debug(msg):
    try:
        with open("/tmp/deadline_sidebar.log", "a") as f:
            f.write(f"[{datetime.datetime.now()}] {msg}\n")
    except Exception:
        pass


class DeadlineSidebarPanel(unohelper.Base, XSidebarPanel, XUIElement, XToolPanel, XComponent, XActionListener, XWindowListener):
    def __init__(self, ctx, frame, parent_window, url):
        self.ctx = ctx
        self.frame = frame
        self.parent_window = parent_window
        self.url = url
        self.window = None
        self.height = 260
        self.running = True
        log_debug(f"Initializing DeadlineSidebarPanel with parent: {parent_window}")
        try:
            self._create_window()
            self._init_controls()
            
            # Pasang resize listener agar lebar kontrol selalu dinamis mengikuti sidebar
            if self.parent_window:
                self.parent_window.addWindowListener(self)
            if self.window:
                self.window.addWindowListener(self)
            self._adjust_sizes()

            self.timer_thread = threading.Thread(target=self._countdown_loop, daemon=True)
            self.timer_thread.start()
            log_debug("DeadlineSidebarPanel init complete.")
        except Exception as e:
            import traceback
            log_debug(f"Error initializing DeadlineSidebarPanel: {traceback.format_exc()}")

    def _create_window(self):
        smgr = self.ctx.ServiceManager
        provider = smgr.createInstanceWithContext("com.sun.star.awt.ContainerWindowProvider", self.ctx)

        # URL file dialog di dalam paket ekstensi
        dialog_url = "vnd.sun.star.extension://id.artemtech.pengingatdeadline/DeadlinePanelDialog.xdl"
        log_debug(f"Loading container window from: {dialog_url}")
        self.window = provider.createContainerWindow(dialog_url, "", self.parent_window, None)
        if self.window:
            self.window.setVisible(True)
            log_debug("Container window created and set to visible.")
        else:
            log_debug("FAILED to create container window!")

    def _init_controls(self):
        if not self.window:
            return
        self.date_field = self.window.getControl("datefieldDeadlineSetting")
        self.time_field = self.window.getControl("timefieldDeadlineSettings")
        self.lbl_deadline = self.window.getControl("labelDeadline")
        self.lbl_countdown = self.window.getControl("labelCountdown")
        self.btn_save = self.window.getControl("saveButtonSetting")
        if self.btn_save:
            self.btn_save.addActionListener(self)
        self._load_deadline_from_doc()

    def _get_current_document(self):
        try:
            desktop = self.ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", self.ctx)
            return desktop.getCurrentComponent()
        except Exception:
            return None

    def _load_deadline_from_doc(self):
        try:
            doc = self._get_current_document()
            if not doc or not hasattr(doc, "getDocumentProperties"):
                return
            udp = doc.getDocumentProperties().getUserDefinedProperties()
            if udp.getPropertySetInfo().hasPropertyByName(PROPERTY_NAME):
                val = str(udp.getPropertyValue(PROPERTY_NAME))
                if self.lbl_deadline:
                    self.lbl_deadline.setText(f"Deadline saat ini: {val}")
        except Exception as e:
            log_debug(f"Error loading deadline from doc: {e}")

    def actionPerformed(self, action_event):
        try:
            if self.date_field and self.time_field:
                d = self.date_field.getDate()
                t = self.time_field.getTime()
                val_str = f"{d.Year:04d}-{d.Month:02d}-{d.Day:02d} {t.Hours:02d}:{t.Minutes:02d}"

                doc = self._get_current_document()
                if doc and hasattr(doc, "getDocumentProperties"):
                    udp = doc.getDocumentProperties().getUserDefinedProperties()
                    if not udp.getPropertySetInfo().hasPropertyByName(PROPERTY_NAME):
                        udp.addProperty(PROPERTY_NAME, 0, val_str)
                    else:
                        udp.setPropertyValue(PROPERTY_NAME, val_str)

                    if self.lbl_deadline:
                        self.lbl_deadline.setText(f"Deadline saat ini: {val_str}")
                    log_debug(f"Saved deadline to doc: {val_str}")
        except Exception as e:
            log_debug(f"Error saving deadline: {e}")

    def _countdown_loop(self):
        while self.running:
            try:
                doc = self._get_current_document()
                if doc and hasattr(doc, "getDocumentProperties"):
                    udp = doc.getDocumentProperties().getUserDefinedProperties()
                    if udp.getPropertySetInfo().hasPropertyByName(PROPERTY_NAME):
                        date_str = str(udp.getPropertyValue(PROPERTY_NAME))
                        target = datetime.datetime.strptime(date_str.strip(), "%Y-%m-%d %H:%M")
                        delta = target - datetime.datetime.now()
                        if delta.total_seconds() > 0:
                            days = delta.days
                            hours, rem = divmod(delta.seconds, 3600)
                            minutes, seconds = divmod(rem, 60)
                            msg = f"{days:02d} hari {hours:02d} jam {minutes:02d} menit {seconds:02d} detik"
                        else:
                            msg = "DEADLINE TELAH LEWAT!"
                        if self.lbl_countdown:
                            self.lbl_countdown.setText(msg)
            except Exception:
                pass
            time.sleep(1)

    # --- Implementasi Antarmuka UNO ToolPanel / UIElement ---
    def getRealInterface(self):
        return self

    def getWindow(self):
        return self.window

    @property
    def Window(self):
        return self.window

    def getFrame(self):
        return self.frame

    @property
    def Frame(self):
        return self.frame

    def getResourceURL(self):
        return self.url

    @property
    def ResourceURL(self):
        return self.url

    def getType(self):
        return UET_TOOLPANEL

    @property
    def Type(self):
        return UET_TOOLPANEL

    def createAccessible(self, parent):
        return self

    def getHeightForWidth(self, width):
        return LayoutSize(self.height, self.height, self.height)

    def getMinimalWidth(self):
        return 200

    def _adjust_sizes(self):
        """Menyesuaikan lebar jendela dialog dan kontrol agar fleksibel/responsif mengikuti lebar sidebar."""
        try:
            if not self.window or not self.parent_window:
                return
            p_size = self.parent_window.getSize()
            p_width = p_size.Width
            if p_width <= 0:
                return

            # 1. Sesuaikan lebar jendela dialog agar memenuhi parent_window
            self.window.setPosSize(0, 0, p_width, self.height, POSSIZE)

            margin = 8
            content_w = p_width - (margin * 2)
            if content_w < 120:
                content_w = 120

            # 2. Kotak Frame Pengaturan melebar dinamis mengikuti lebar sidebar
            frame_box = self.window.getControl("deadlineFrameSetting")
            if frame_box:
                frame_box.setPosSize(margin, 0, content_w, 0, WIDTH)

            # 3. Label Countdown membentang tengah
            lbl_countdown = self.window.getControl("labelCountdown")
            if lbl_countdown:
                lbl_countdown.setPosSize(margin, 0, content_w, 0, WIDTH)

            # 4. Tombol Simpan melebar proporsional di dalam frame
            btn_save = self.window.getControl("saveButtonSetting")
            if btn_save:
                btn_left = margin + 10
                btn_w = content_w - 20
                if btn_w > 0:
                    btn_save.setPosSize(btn_left, 0, btn_w, 0, WIDTH)
        except Exception as e:
            log_debug(f"Error in _adjust_sizes: {e}")

    # --- Implementasi com.sun.star.awt.XWindowListener ---
    def windowResized(self, window_event):
        self._adjust_sizes()

    def windowMoved(self, window_event):
        pass

    def windowShown(self, window_event):
        self._adjust_sizes()

    def windowHidden(self, window_event):
        pass

    def dispose(self):
        self.running = False
        try:
            if self.parent_window:
                self.parent_window.removeWindowListener(self)
        except Exception:
            pass
        if self.window:
            try:
                self.window.removeWindowListener(self)
            except Exception:
                pass
            self.window.dispose()
            self.window = None

    def addEventListener(self, listener):
        pass

    def removeEventListener(self, listener):
        pass


class DeadlineSidebarFactory(unohelper.Base, XUIElementFactory):
    def __init__(self, ctx):
        self.ctx = ctx
        log_debug("DeadlineSidebarFactory instantiated")

    def createUIElement(self, url, args):
        log_debug(f"createUIElement called with URL: {url}")
        try:
            frame = None
            parent_window = None
            for arg in args:
                if arg.Name == "Frame":
                    frame = arg.Value
                elif arg.Name == "ParentWindow":
                    parent_window = arg.Value
            log_debug(f"createUIElement args parsed: frame={frame}, parent_window={parent_window}")
            panel = DeadlineSidebarPanel(self.ctx, frame, parent_window, url)
            log_debug(f"Panel created: {panel}")
            return panel
        except Exception as e:
            import traceback
            log_debug(f"createUIElement failed: {traceback.format_exc()}")
            return None

#def create_panel(parent_window=None, *args, **kwargs):
#    """
#    Entry point jika dipanggil langsung via script URL:
#    vnd.sun.star.script:deadline_sidebar.py$create_panel
#    """
#    ctx = uno.getComponentContext()
#    if parent_window is not None:
#        return DeadlinePanelUI(parent_window, ctx)
#    return None
#

# Registrasi komponen UNO
g_ImplementationHelper = unohelper.ImplementationHelper()
g_ImplementationHelper.addImplementation(
    DeadlineSidebarFactory,
    "id.artemtech.pengingatdeadline.sidebar",
    ("com.sun.star.ui.UIElementFactory",),
)
