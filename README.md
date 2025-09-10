# Cross-Platform Bootable USB Creator

Cross-platform Python GUI application for creating bootable USB drives from ISO files. Built with Python and Tkinter, this tool works on Windows, macOS, and Linux.

## Features

- **Cross-Platform Support**: Works on Windows, macOS, and Linux
- **User-Friendly GUI**: Clean, intuitive interface with step-by-step guidance
- **USB Drive Detection**: Automatically detects and lists available USB drives
- **Safety Features**: 
  - Confirmation dialogs before destructive operations
  - Clear warnings about data loss
  - Drive validation
- **Progress Indication**: Visual feedback during USB creation process
- **Error Handling**: Comprehensive error messages and recovery

## Screenshots

![GUI](images/screenshot1.png)

## Requirements

- Python 3.6 or higher
- **Windows**: `pywin32` module (automatically handles USB drive detection)
- **macOS/Linux**: Admin privileges required for disk operations

## Installation

1. **Clone or download this repository**
   ```bash
   git clone https://github.com/yourusername/Bootable-USB-Tool.git
   cd Bootable-USB-Tool
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

## Usage

### Step 1: Select ISO File
- Click the "Browse" button to select your ISO file
- Supported formats: `.iso` files

### Step 2: Select USB Drive
- Choose your target USB drive from the dropdown list
- Click "Refresh" to update the list of available drives
- Drive sizes are displayed for easy identification

### Step 3: Create Bootable USB
- Click "Create Bootable USB" to start the process
- **⚠️ WARNING**: This will completely erase all data on the selected USB drive!
- Confirm the operation when prompted

## Platform-Specific Notes

### Windows
- Uses `diskpart` for disk partitioning and formatting
- Requires `pywin32` module for USB drive detection
- No admin privileges required for the application itself

### macOS
- Uses `diskutil` for disk operations
- Requires admin privileges (run with `sudo python app.py`)
- Uses `dd` command for ISO writing

### Linux
- Uses `lsblk` for USB drive detection
- Uses `dd` command for ISO writing
- Requires admin privileges (run with `sudo python app.py`)

## Dependencies

The application uses the following Python packages:

- `tkinter` - GUI framework (built-in with Python)
- `pywin32` - Windows COM interface (Windows only)
- Standard library modules: `os`, `sys`, `platform`, `subprocess`

## Troubleshooting

### Common Issues

1. **"pywin32 module required" error on Windows**
   ```bash
   pip install pywin32
   ```

2. **"No USB drives found"**
   - Ensure USB drives are properly connected
   - Try clicking the "Refresh" button
   - On Linux/macOS, ensure drives are not mounted

3. **Permission errors on macOS/Linux**
   ```bash
   sudo python app.py
   ```

4. **ISO file not found**
   - Verify the ISO file path is correct
   - Ensure the file hasn't been moved or deleted

### Error Messages

- **"Please select both ISO file and USB drive"**: Complete both steps 1 and 2
- **"ISO file does not exist"**: Check if the ISO file path is valid
- **"Administrator privileges required"**: Run with elevated permissions on macOS/Linux

## Security Considerations

- Always verify your ISO file integrity before creating bootable media
- Double-check the selected USB drive to avoid data loss
- The application will warn you before any destructive operations
- Consider backing up important data from USB drives before use

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built with Python's Tkinter for cross-platform GUI
- Uses Windows Management Instrumentation (WMI) for USB detection on Windows
- Leverages system utilities (`diskutil`, `lsblk`, `dd`) for disk operations

## Support

If you encounter any issues or have questions:

1. Check the [Troubleshooting](#troubleshooting) section
2. Review existing [Issues](https://github.com/ashworth3/Bootable-USB-Tool/issues)
3. Create a new issue with detailed error information

---

**⚠️ Disclaimer**: This tool performs low-level disk operations that will permanently erase data. Always ensure you have backups of important data before proceeding. The authors are not responsible for any data loss.