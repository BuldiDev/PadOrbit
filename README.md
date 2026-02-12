# PadOrbit - Blender Joystick Viewport Control Addon

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc-sa/4.0/)

A Blender addon that allows you to control viewport navigation using any joystick or gamepad on **Windows**.

**WARNING: NON-COMMERCIAL USE ONLY** - This addon is free for personal, educational, and non-commercial use. See [LICENSE](LICENSE) for details.

## Features

- Supports any joystick/gamepad (uses native Windows API)
- Smooth and intuitive viewport orbit control
- Automatic orbit around selected objects
- Full configuration (speed, deadzone, axis inversion)
- Zoom with controller triggers
- Dynamic pivot point reset
- Zero external dependencies - works immediately!

## Requirements

- **Blender 3.0 or higher**
- **Windows** (uses native Windows API - winmm.dll)
- No external dependencies to install!

## Installation

### Simple - Just 3 steps!

1. Download the complete `PadOrbit` folder
2. Open Blender and go to: **Edit > Preferences > Add-ons**
3. Click **Install...** in the top right
4. Select the `__init__.py` file inside the PadOrbit folder
5. Enable the addon by checking the box next to "3D View: PadOrbit - Joystick Viewport Control"

### Verify Installation

- Open the **3D View**
- Press **N** to open the sidebar
- You should see a new **"PadOrbit"** tab
- You'll see "Windows: Supported"

**No external library installation required!**

## Usage

### Quick Start

1. **Connect your joystick/gamepad** to the computer
2. In the 3D View, open the sidebar (press **N**)
3. Go to the **PadOrbit** tab
4. Click **"Start Joystick Control"**
5. Move the stick!

### Joystick Controls

- **Left analog stick**: Orbit horizontally/vertically around target
- **Right trigger (RT)**: Zoom in (closer)
- **Left trigger (LT)**: Zoom out (further)
- **ESC**: Disable joystick control

### Target Configuration

- **Automatic orbit**: If objects are selected, the camera will orbit around their center
- **Origin as target**: If nothing is selected, the camera will orbit around the origin (0,0,0)
- **Center View**: Use the "Center View" button to reset the orbit point

## Settings

### Settings

- **Joystick Index**: Select which joystick to use (if you have more than one)
- **Orbit Speed**: Camera rotation speed (0.1 - 10.0)
- **Zoom Speed**: Zoom speed (0.1 - 5.0)
- **Deadzone**: Threshold to ignore small stick movements (0.0 - 0.9)

### Options

- **Invert X**: Invert horizontal axis
- **Invert Y**: Invert vertical axis

## Troubleshooting

### "System: Not Supported"

**Problem**: The addon shows "System: Not Supported"

**Solution**: 
- This addon only works on Windows
- Linux/macOS would require pygame or other libraries

### "No joystick found"

**Problem**: The addon doesn't detect the joystick

**Solution**:
- Make sure the joystick is connected before starting Blender
- Check that the joystick works in other programs
- Try disconnecting and reconnecting the joystick
- Verify in Control Panel > Game Controllers

### Control is too sensitive or unresponsive

**Solution**:
- Adjust "Orbit Speed" and "Zoom Speed" in settings
- Increase "Deadzone" if the stick drifts when idle
- Decrease "Deadzone" if control is unresponsive

### Camera orbits in wrong direction

**Solution**:
- Enable "Invert X" or "Invert Y" in options to reverse axes

## Supported Controllers

The addon works with any controller recognized by Windows through DirectInput/WinMM APIs, including:

- Xbox Controller (Series X/S, One, 360)
- PlayStation Controller (DualSense, DualShock 4, DualShock 3)
- Nintendo Switch Pro Controller
- Logitech Gamepad
- Generic USB joysticks
- Any DirectInput-compatible controller

**Note**: On Windows, most joysticks work out-of-the-box. If your controller works in Windows "Game Controllers", it will work with PadOrbit!

## Usage Tips

1. **Select object first**: Select the object you want to orbit around before enabling control
2. **Use active camera**: Make sure you have a camera in the scene (View > Cameras > Active Camera)
3. **Adjust speed**: Start with low speeds and gradually increase to find your ideal setting
4. **Deadzone**: A value of 0.15-0.25 works well for most controllers

## Known Limitations

- The addon only controls the active viewport
- The modal operator uses PASS_THROUGH, so other Blender shortcuts remain active
- Free rotation (non-orbital) may cause gimbal lock in some cases

## Future Development

- Support for more joystick axes (right stick for pan)
- Presets for popular controllers
- Custom button mapping
- Smooth interpolation for smoother movements
- Keyframe recording with joystick

## License

This addon is released under **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)** license.

**You CAN**:
- Use it for free for personal purposes
- Modify it and share your versions
- Use it for educational purposes

**You CANNOT**:
- Use it for commercial purposes
- Sell it or include it in paid products
- Use it in commercial services without permission

For commercial use, contact the project maintainers.

See the [LICENSE](LICENSE) file for complete details.

## Credits

Developed for the Blender community

---

**Happy orbiting!**
