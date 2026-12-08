import os
import shutil
import tkinter as tk
from tkinter import filedialog

# Create data folder
os.makedirs("data", exist_ok=True)

# Open file selection window
root = tk.Tk()
root.withdraw()

file_path = filedialog.askopenfilename(
    title="Select Amazon Sales Excel Dataset",
    filetypes=[("Excel Files", "*.xlsx")]
)

if file_path:
    destination = os.path.join(
        "data", "Amazon Sales Data India.xlsx"
    )

    shutil.copy(file_path, destination)

    print("Dataset uploaded successfully!")
    print("Saved at:", destination)
else:
    print("No file selected.")
