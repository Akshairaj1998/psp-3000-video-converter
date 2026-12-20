# Pocket Video Converter

A desktop video conversion tool for the **PlayStation Portable (PSP)**. Converts common video formats, such as MKV, MP4, AVI, MOV and WEBM, to 480 × 272 MP4 profiles for PSP playback. The H.264 preset has been tested on a PSP-3000. Compatibility can vary with the source video and device.

This is an independent, unofficial project. PSP and PlayStation are trademarks of Sony Interactive Entertainment. The project is offered free or for any voluntary contribution.

---

## Features

- **Hardware Compliant Output**:
  - **Video**: H.264 / AVC (Constrained Baseline Profile, Level 4.0 / 3.0, 480x272, 29.97 fps)
- **Screen-size scaling**: Fits video into a 480 × 272 frame with padding and square output pixels.
  - **Audio**: AAC-LC Stereo, 48,000 Hz, 160 kbps.
  - **Container**: MP4 (`major_brand: mp42`, `compatible_brands: mp42iso2avc1mp41`) with faststart (`moov` atom at front for instant Memory Stick playback).
  - **Clean Bitstream**: Strips source metadata and chapter tracks to prevent broken QuickTime track warnings.
- **Built-in Portable FFmpeg Manager**: Downloads FFmpeg and FFprobe directly from the independent FFmpeg-Builds project when you select Download FFmpeg, if the tools are missing.
- **Timing and seeking compatibility**: Audio timestamp normalization and simplified MP4 timing improve playback on older hardware.
- **Simple One-Click Workflow**: Drag-and-drop or browse for a video, click "Convert to PSP", and open the output folder.

---

## Installation & Running

### Install on Windows (x64)

Open `Pocket-Video-Converter-Setup.exe` and click **Install**. Launch **Pocket Video Converter** from the Start menu. The installer includes the Python runtime and Qt. Select **Download FFmpeg** on first launch if needed (internet access required). To uninstall, select **Pocket Video Converter** in Windows **Settings → Apps → Installed apps**.

### Run from source

1. Extract `Pocket-Video-Converter-Source.zip` and open the extracted project folder.

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python main.py
   ```

### Build the Windows installer

Use a 64-bit Windows Python environment, install the pinned dependencies from `packaging\release-requirements.txt`, and install Inno Setup 6 or 7. FFmpeg and FFprobe are obtained separately by the user after installation.

Run `build.bat` from the project folder. Set `PYTHON` or `ISCC` to the full path of the Python interpreter or Inno Setup compiler if needed. Release `dist\Pocket-Video-Converter-Setup.exe` and `dist\Pocket-Video-Converter-Source.zip` together with the third-party source links in `packaging\licenses\THIRD-PARTY.txt`. Offer source access at no extra charge.

---

## License
The application is distributed under the GNU General Public License, version 3 (GPL-3.0-only). See [LICENSE](LICENSE). Third-party components retain their respective licenses, documented in [packaging/licenses/THIRD-PARTY.txt](packaging/licenses/THIRD-PARTY.txt).
