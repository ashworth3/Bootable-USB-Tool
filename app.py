import os
import sys
import platform
import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess
import tkinter.ttk as ttk
from tkinter import font

# --- Platform Detection ---
OS_TYPE = platform.system()

# --- Get USB Drives ---
def get_usb_drives():
    if OS_TYPE == "Windows":
        try:
            import win32com.client
            drives = []
            wmi = win32com.client.GetObject("winmgmts:")
            for disk in wmi.InstancesOf("Win32_DiskDrive"):
                if "USB" in disk.InterfaceType:
                    partitions = disk.Associators_("Win32_DiskDriveToDiskPartition")
                    for partition in partitions:
                        logical_disks = partition.Associators_("Win32_LogicalDiskToPartition")
                        for logical_disk in logical_disks:
                            size_gb = round(int(logical_disk.Size) / (1024**3), 2) if logical_disk.Size else 0
                            drives.append(f"{logical_disk.DeviceID} ({size_gb} GB)")
            return drives
        except ImportError:
            messagebox.showerror("Error", "pywin32 module required for Windows. Install with: pip install pywin32")
            return []
    elif OS_TYPE == "Darwin" or OS_TYPE == "Linux":
        disks = []
        if OS_TYPE == "Darwin":
            try:
                result = subprocess.run(['diskutil', 'list'], capture_output=True, text=True)
                for line in result.stdout.splitlines():
                    if "external" in line.lower() and "disk" in line:
                        if "/dev/" in line:
                            disks.append(line.split()[0])
            except subprocess.CalledProcessError:
                pass
        else:  # Linux
            try:
                result = subprocess.run(['lsblk', '-o', 'NAME,TRAN,TYPE,SIZE,MOUNTPOINT'], capture_output=True, text=True)
                for line in result.stdout.splitlines():
                    if 'usb' in line.lower() and 'disk' in line:
                        parts = line.split()
                        if len(parts) >= 4:
                            dev = parts[0]
                            size = parts[3]
                            disks.append(f"/dev/{dev} ({size})")
            except subprocess.CalledProcessError:
                pass
        return disks
    return []

# --- ISO Selection ---
def select_iso():
    file_path = filedialog.askopenfilename(
        title="Select ISO File",
        filetypes=[("ISO files", "*.iso"), ("All files", "*")]
    )
    if file_path:
        iso_entry.delete(0, tk.END)
        iso_entry.insert(0, file_path)

# --- Refresh USB Drives ---
def refresh_usb_drives():
    usb_list = get_usb_drives()
    usb_combobox['values'] = usb_list
    if usb_list:
        usb_combobox.set('')
    else:
        usb_combobox.set('No USB drives found')

# --- Bootable Creation ---
def create_bootable_usb():
    iso_path = iso_entry.get()
    usb_target = usb_combobox.get()

    if not iso_path or not usb_target:
        messagebox.showerror("Error", "Please select both ISO file and USB drive.")
        return

    if not os.path.exists(iso_path):
        messagebox.showerror("Error", "ISO file does not exist.")
        return

    # Extract drive letter/device from combobox selection
    if OS_TYPE == "Windows":
        usb_drive = usb_target.split()[0]  # Extract drive letter from "E: (8.0 GB)"
    else:
        usb_drive = usb_target.split()[0]  # Extract device from "/dev/sdb (8.0 GB)"

    confirm = messagebox.askyesno(
        "WARNING", 
        f"This will completely erase all data on {usb_drive}!\n\n"
        f"Are you sure you want to continue?",
        icon="warning"
    )
    if not confirm:
        return

    try:
        progress.start()
        result_label.config(text="Creating bootable USB...", fg="blue")
        window.update()
        
        if OS_TYPE == "Windows":
            create_bootable_windows(iso_path, usb_drive)
        else:
            create_bootable_unix(iso_path, usb_drive)
        
        result_label.config(text="✓ Bootable USB created successfully!", fg="green")
        messagebox.showinfo("Success", "Bootable USB created successfully!")
        
    except Exception as e:
        error_msg = f"Error: {str(e)}"
        result_label.config(text=error_msg, fg="red")
        messagebox.showerror("Error", error_msg)
    finally:
        progress.stop()

# --- Windows Logic ---
def create_bootable_windows(iso_path, usb_drive):
    usb_letter = usb_drive[0]  # e.g., E: -> E
    
    # Create diskpart script
    diskpart_script = f"""select volume {usb_letter}
clean
create partition primary
format fs=fat32 quick
assign
active
exit"""
    
    script_path = "diskpart_script.txt"
    try:
        with open(script_path, "w") as f:
            f.write(diskpart_script)
        
        # Run diskpart
        subprocess.run(f"diskpart /s {script_path}", shell=True, check=True)
        
        # Copy ISO contents
        subprocess.run(f'xcopy "{iso_path}" {usb_drive}\\ /s /e /f /h', shell=True, check=True)
        
    finally:
        # Clean up script file
        if os.path.exists(script_path):
            os.remove(script_path)

# --- macOS/Linux Logic ---
def create_bootable_unix(iso_path, usb_device):
    if not os.path.exists(iso_path):
        raise Exception("ISO file does not exist.")

    # Check for admin privileges
    if os.geteuid() != 0:
        raise Exception("Administrator privileges required. Run with sudo.")

    # Unmount disk first
    try:
        if OS_TYPE == "Darwin":
            subprocess.run(["diskutil", "unmountDisk", usb_device], check=True)
        else:
            subprocess.run(["umount", usb_device], check=False)
    except subprocess.CalledProcessError:
        pass  # May already be unmounted

    # Write ISO using dd
    dd_command = ["dd", f"if={iso_path}", f"of={usb_device}", "bs=4M", "status=progress", "oflag=sync"]
    subprocess.run(dd_command, check=True)

# --- GUI Setup ---
window = tk.Tk()
window.title("Cross-Platform Bootable USB Creator")
window.geometry("600x500")
window.resizable(False, False)

# Configure styles
style = ttk.Style()
style.theme_use('clam')

# Main frame
main_frame = ttk.Frame(window, padding="20")
main_frame.pack(fill=tk.BOTH, expand=True)

# Title
title_font = font.Font(size=16, weight="bold")
title_label = ttk.Label(main_frame, text="Bootable USB Creator", font=title_font)
title_label.pack(pady=(0, 20))

# ISO Selection Section
iso_frame = ttk.LabelFrame(main_frame, text="1. Select ISO File", padding="10")
iso_frame.pack(fill=tk.X, pady=(0, 15))

iso_entry = ttk.Entry(iso_frame, width=60)
iso_entry.pack(side=tk.LEFT, padx=(0, 10), fill=tk.X, expand=True)

browse_button = ttk.Button(iso_frame, text="Browse", command=select_iso)
browse_button.pack(side=tk.RIGHT)

# USB Selection Section
usb_frame = ttk.LabelFrame(main_frame, text="2. Select USB Drive", padding="10")
usb_frame.pack(fill=tk.X, pady=(0, 15))

usb_list = get_usb_drives()
usb_combobox = ttk.Combobox(usb_frame, values=usb_list, width=50, state="readonly")
usb_combobox.pack(side=tk.LEFT, padx=(0, 10), fill=tk.X, expand=True)

refresh_button = ttk.Button(usb_frame, text="Refresh", command=refresh_usb_drives)
refresh_button.pack(side=tk.RIGHT)

# Warning Section
warning_frame = ttk.Frame(main_frame)
warning_frame.pack(fill=tk.X, pady=(0, 15))

warning_label = ttk.Label(
    warning_frame, 
    text="⚠️ WARNING: This will erase all data on the selected USB drive!",
    foreground="red"
)
warning_label.pack()

# Create Button
create_button = ttk.Button(
    main_frame, 
    text="3. Create Bootable USB", 
    command=create_bootable_usb,
    style="Accent.TButton"
)
create_button.pack(pady=10)

# Progress Bar
progress = ttk.Progressbar(main_frame, length=400, mode="indeterminate")
progress.pack(pady=(0, 10))

# Result Label
result_label = ttk.Label(main_frame, text="")
result_label.pack()

# Status Bar
status_frame = ttk.Frame(main_frame)
status_frame.pack(fill=tk.X, side=tk.BOTTOM, pady=(20, 0))

status_label = ttk.Label(status_frame, text=f"Platform: {OS_TYPE}")
status_label.pack(side=tk.LEFT)

# Initialize USB drives
if not usb_list:
    usb_combobox.set('No USB drives found')

window.mainloop()