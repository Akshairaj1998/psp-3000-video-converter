"""Main window for Pocket Video Converter."""

import json
import os
import subprocess
from pathlib import Path

from PyQt6.QtCore import QSize, Qt, QThread, pyqtSignal, pyqtSlot
from PyQt6.QtGui import QCloseEvent, QDragEnterEvent, QDropEvent
from PyQt6.QtWidgets import QApplication, QFileDialog, QMainWindow, QMessageBox

from converter import CODEC_PRESETS, ConverterThread
from ffmpeg_manager import download_ffmpeg, ffmpeg_path, ffprobe_path, is_ffmpeg_available
from ui.handheld_controls import ActionButton, FolderButton, PresetSelector, TitleBar, WindowButton
from ui.handheld_skin import (
    DEVICE_SIZE, SHADOW_MARGIN, HandheldDisplay, HandheldFrame, HandheldProgressBar, media_time,
)


STYLESHEET = """
QMainWindow {
    background: transparent;
}
QComboBox QAbstractItemView, QToolTip, QMessageBox {
    font: 14px 'Segoe UI';
    background-color: #202431;
    color: #f0f3ff;
    border: 1px solid #545f7c;
    selection-background-color: #174eaa;
    selection-color: white;
    padding: 5px;
}
QMessageBox QLabel, QMessageBox QPushButton {
    color: #f0f3ff;
}
QMessageBox QPushButton {
    background-color: #31394e;
    border: 1px solid #536079;
    border-radius: 6px;
    min-width: 80px;
    min-height: 30px;
}
"""


class MainWindow(QMainWindow):
    download_progress = pyqtSignal(int)
    download_done = pyqtSignal()
    download_error = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pocket Video Converter")
        shadow_space = QSize(2 * SHADOW_MARGIN, 2 * SHADOW_MARGIN)
        self.setMinimumSize(QSize(494, 291) + shadow_space)
        self.resize(DEVICE_SIZE + shadow_space)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAcceptDrops(True)

        self._input_path = ""
        self._output_path = ""
        self._completed_path = ""
        self._source_details = None
        self._duration = 0
        self._converter = None
        self._cancelling = False
        self._conversion_resolved = False
        self._close_pending = False
        self._downloading = False
        self._engine_ready = is_ffmpeg_available()

        self._build_ui()
        self.download_progress.connect(self._on_download_progress)
        self.download_done.connect(self._on_download_done)
        self.download_error.connect(self._on_download_error)
        self._check_ffmpeg_on_startup()

    def _build_ui(self):
        frame = HandheldFrame()
        self.setCentralWidget(frame)
        self.titleBar = frame.place(TitleBar(), 0, 0, 724, 47)
        frame.place(WindowButton("Minimize", self.showMinimized), 577, 0, 48, 46)
        self.maximizeBtn = frame.place(WindowButton("Maximize", self.toggle_maximized), 625, 0, 48, 46)
        frame.place(WindowButton("Close", self.close), 673, 0, 48, 46)

        self.lcd = frame.place(HandheldDisplay(), 87, 78, 546, 146)
        self.lcd.file_dropped.connect(self._on_file_selected)
        self.lcd.clicked.connect(self._browse_file)
        self.browseBtn = frame.place(FolderButton("Source Video", "Choose Video…"), 32, 246, 204, 76)
        self.browseBtn.setToolTip("Choose a video or drop one onto the display")
        self.browseBtn.clicked.connect(self._browse_file)
        self.codecSelector = frame.place(PresetSelector(CODEC_PRESETS), 257, 246, 206, 76)
        self.changeOutputBtn = frame.place(FolderButton("Output Folder", "Same as source"), 481, 246, 214, 76)
        self.changeOutputBtn.clicked.connect(self._choose_output_folder)

        self.progressBar = frame.place(HandheldProgressBar(), 21, 341, 444, 65)
        self.openFolderBtn = frame.place(
            ActionButton("Open folder", self._open_output_folder), 284, 341, 180, 70
        )
        self.convertBtn = frame.place(
            ActionButton("Convert to PSP", self._start_conversion, "play"), 466, 341, 233, 70
        )
        self.cancelBtn = frame.place(
            ActionButton("Stop conversion", self._cancel_conversion, "stop"), 466, 341, 233, 70
        )
        self.downloadFfmpegBtn = frame.place(
            ActionButton("Download FFmpeg", self._download_ffmpeg), 466, 341, 233, 70
        )
        self.downloadFfmpegBtn.setToolTip(
            "Download the free GPL FFmpeg and FFprobe tools directly from FFmpeg-Builds."
        )

    def toggle_maximized(self):
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()
        action = "Restore" if self.isMaximized() else "Maximize"
        self.maximizeBtn.setAccessibleName(action)
        self.maximizeBtn.setToolTip(action)

    def _is_busy(self):
        return self._converter is not None or self._downloading

    def _sync_actions(self):
        busy = self._is_busy()
        converting = self._converter is not None
        self.browseBtn.setEnabled(not busy)
        self.lcd.setEnabled(not busy)
        self.codecSelector.setEnabled(not busy)
        self.changeOutputBtn.setEnabled(not busy and bool(self._input_path))

        self.convertBtn.setVisible(self._engine_ready and not converting)
        self.convertBtn.setEnabled(bool(self._input_path) and not busy)
        self.cancelBtn.setVisible(converting)
        self.cancelBtn.setEnabled(converting and not self._cancelling and not self._conversion_resolved)
        self.downloadFfmpegBtn.setVisible(not self._engine_ready and not converting)
        self.downloadFfmpegBtn.setEnabled(not busy)
        completed = bool(self._completed_path) and not busy
        self.openFolderBtn.setVisible(completed)
        self.progressBar.set_compact(completed)

    def _check_ffmpeg_on_startup(self):
        self.progressBar.set_status("Ready" if self._engine_ready else "FFmpeg required")
        self._sync_actions()

    def _download_ffmpeg(self):
        if self._is_busy():
            return
        self._downloading = True
        self.downloadFfmpegBtn.setText("Downloading…")
        self.progressBar.set_status("Downloading FFmpeg")
        self.progressBar.setValue(0)
        self.progressBar.set_position(0, 0)
        self.lcd.set_download(0)
        self._sync_actions()

        download_ffmpeg(
            progress_callback=self.download_progress.emit,
            done_callback=self.download_done.emit,
            error_callback=self.download_error.emit,
        )

    @pyqtSlot(int)
    def _on_download_progress(self, pct):
        self.progressBar.setValue(pct)
        self.lcd.set_download(pct)

    @pyqtSlot()
    def _on_download_done(self):
        self._downloading = False
        self._engine_ready = is_ffmpeg_available()
        if not self._engine_ready:
            self._on_download_error("FFmpeg could not be located after installation.")
            return
        self.downloadFfmpegBtn.setText("Download FFmpeg")
        self.progressBar.setValue(0)
        self.progressBar.set_status("Ready")
        if self._input_path:
            self._inspect_and_update_lcd(self._input_path)
        else:
            self.lcd.set_idle()
        self._sync_actions()

    @pyqtSlot(str)
    def _on_download_error(self, msg):
        self._downloading = False
        self.downloadFfmpegBtn.setText("Retry download")
        self.progressBar.set_status("Download failed")
        self.lcd.set_error(f"Download error: {msg}")
        self._sync_actions()

    def _browse_file(self):
        if self._is_busy():
            return
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Video File",
            "",
            "Video Files (*.mp4 *.mkv *.avi *.mov *.wmv *.flv *.webm *.m4v *.3gp *.ts *.m2ts);;All Files (*)",
        )
        if path:
            self._on_file_selected(path)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if not self._is_busy() and event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if urls and urls[0].isLocalFile() and Path(urls[0].toLocalFile()).is_file():
                event.acceptProposedAction()
                return
        event.ignore()

    def dropEvent(self, event: QDropEvent):
        if not self._is_busy() and event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if urls and urls[0].isLocalFile() and Path(urls[0].toLocalFile()).is_file():
                self._on_file_selected(urls[0].toLocalFile())
                event.acceptProposedAction()
                return
        event.ignore()

    @pyqtSlot(str)
    def _on_file_selected(self, path: str):
        if self._is_busy() or not Path(path).is_file():
            return

        self._input_path = path
        self._completed_path = ""
        self.progressBar.setValue(0)

        input_file = Path(path)
        self._output_path = str(input_file.with_name(f"{input_file.stem}_PSP.mp4"))
        self.browseBtn.setToolTip(path)
        self.changeOutputBtn.setText("Same as source")
        self.changeOutputBtn.setToolTip(str(input_file.parent))
        self.progressBar.set_status("Ready to convert" if self._engine_ready else "FFmpeg required")
        self._inspect_and_update_lcd(path)
        self._sync_actions()

    def _inspect_and_update_lcd(self, path: str):
        """Read source stream properties for the console display."""
        file_name = Path(path).name
        video_info = "Unknown video format"
        audio_info = "Unknown audio format"
        resolution = "Unknown resolution"
        self._duration = 0
        try:
            size_info = f"{Path(path).stat().st_size / (1024 * 1024):.1f} MB"
        except OSError:
            size_info = "Unknown size"

        probe = ffprobe_path()
        if probe:
            try:
                result = subprocess.run(
                    [probe, "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", path],
                    capture_output=True, text=True, timeout=8,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
                data = json.loads(result.stdout)
                streams = data.get("streams", [])
                video = next((stream for stream in streams if stream.get("codec_type") == "video"), {})
                audio = next((stream for stream in streams if stream.get("codec_type") == "audio"), {})

                if video:
                    codec = video.get("codec_name", "").upper()
                    width, height = video.get("width", 0), video.get("height", 0)
                    sar = video.get("sample_aspect_ratio", "")
                    sar_text = f" [SAR {sar}]" if sar and sar != "1:1" else ""
                    resolution = f"{width} × {height}"
                    video_info = f"{codec} · {resolution}{sar_text}"

                if audio:
                    codec = audio.get("codec_name", "").upper()
                    rate = audio.get("sample_rate", "")
                    channels = audio.get("channels", "")
                    audio_info = f"{codec} · {rate} Hz · {channels} ch"
                elif streams:
                    audio_info = "No audio stream"

                duration = float(data.get("format", {}).get("duration", 0))
                if 0 < duration < 2_147_483_648:
                    self._duration = int(duration)
            except (OSError, subprocess.SubprocessError, ValueError, TypeError):
                pass

        duration_text = media_time(self._duration) if self._duration else "Unknown duration"
        details = f"{file_name}\n{video_info}\n{audio_info}\n{duration_text}  ·  {size_info}"
        self._source_details = (file_name, resolution, duration_text, details)
        self.lcd.set_file_info(*self._source_details)
        self.progressBar.set_position(0, self._duration)

    def _choose_output_folder(self):
        if not self._input_path or self._is_busy():
            return
        folder = QFileDialog.getExistingDirectory(
            self, "Choose Output Folder", str(Path(self._output_path).parent)
        )
        if folder:
            input_file = Path(self._input_path)
            self._output_path = str(Path(folder) / f"{input_file.stem}_PSP.mp4")
            if Path(folder) == input_file.parent:
                folder_label = "Same as source"
            else:
                folder_label = Path(folder).name or folder
            self.changeOutputBtn.setText(folder_label)
            self.changeOutputBtn.setToolTip(folder)

    def _start_conversion(self):
        if self._is_busy() or not self._input_path:
            return
        if not Path(self._input_path).is_file():
            QMessageBox.warning(self, "Video unavailable", "Choose an existing video file to convert.")
            return

        ffmpeg = ffmpeg_path()
        if not ffmpeg:
            self._engine_ready = False
            self.progressBar.set_status("FFmpeg required")
            self._sync_actions()
            return

        self._completed_path = ""
        self._cancelling = False
        self._conversion_resolved = False
        self.progressBar.setValue(0)
        self.progressBar.set_status("Converting…")
        self.progressBar.set_position(0, self._duration)
        self.lcd.set_file_info(*self._source_details)

        flags = CODEC_PRESETS[self.codecSelector.currentText()]
        worker = ConverterThread(ffmpeg, self._input_path, self._output_path, flags=flags)
        self._converter = worker
        worker.progress.connect(self._on_progress)
        worker.position.connect(self.progressBar.set_position)
        worker.finished.connect(self._on_finished)
        worker.error.connect(self._on_error)
        # ConverterThread provides a path-valued finished signal in addition to QThread's.
        QThread.finished.__get__(worker).connect(self._on_worker_stopped)
        self._sync_actions()
        worker.start()

    def _cancel_conversion(self):
        if self._converter is not None and not self._conversion_resolved and not self._cancelling:
            self._cancelling = True
            self.progressBar.set_status("Stopping conversion")
            self._sync_actions()
            self._converter.abort()

    @pyqtSlot(int)
    def _on_progress(self, pct):
        if not self._cancelling:
            self.progressBar.setValue(pct)

    @pyqtSlot(str)
    def _on_finished(self, output_path):
        self._conversion_resolved = True
        self._completed_path = output_path
        self.progressBar.setValue(100)
        self.progressBar.set_status("Conversion complete")
        self.lcd.set_done(output_path)
        self._sync_actions()

    @pyqtSlot(str)
    def _on_error(self, msg):
        self._conversion_resolved = True
        if self._cancelling or msg == "Conversion cancelled.":
            self.progressBar.setValue(0)
            self.progressBar.set_status("Conversion cancelled")
            self.progressBar.set_position(0, self._duration)
            if self._source_details:
                self.lcd.set_file_info(*self._source_details)
        else:
            self.progressBar.set_status("Conversion failed")
            self.lcd.set_error(msg)
        self._sync_actions()

    @pyqtSlot()
    def _on_worker_stopped(self):
        worker = self._converter
        self._converter = None
        self._cancelling = False
        if worker is not None:
            worker.deleteLater()
        self._sync_actions()
        if self._close_pending:
            self.close()

    def _open_output_folder(self):
        if self._completed_path:
            folder = str(Path(self._completed_path).parent)
            try:
                os.startfile(folder)
            except OSError as error:
                QMessageBox.warning(self, "Cannot open output folder", str(error))

    def closeEvent(self, event: QCloseEvent):
        if self._converter is not None:
            self._close_pending = True
            self._cancel_conversion()
            event.ignore()
        else:
            event.accept()


def apply_stylesheet(app: QApplication):
    app.setStyleSheet(STYLESHEET)
