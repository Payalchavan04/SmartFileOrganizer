# Smart File Organizer

Smart File Organizer is a Python-based desktop application that automatically sorts files into categorized folders, provides real-time folder watching, supports undo operations, and offers a simple GUI for ease of use. The project demonstrates automation, file handling, GUI development, and folder monitoring using Python.

---

## Features

### 1. Graphical User Interface (GUI)
A clean Tkinter-based interface that allows users to:
- Select a target folder
- Choose between Move or Copy mode
- Perform dry-run operations
- Start the real-time watcher
- Undo the last organization action

(Screenshot: ./images/gui_screenshot.png)

---

### 2. File Categorization
The application categorizes files based on their extensions and places them into folders such as:
- Images  
- Documents  
- Archives  
- Code  
- Audio  
- Video  
- Others  

The extension-to-category mapping is editable through `config.json`.

---

### 3. Real-Time Watcher
The application monitors a selected folder and automatically organizes newly created files.  
This feature is implemented using the `watchdog` library.

Example console output:
[Watcher] New file detected: ...\sample_files\New Bitmap image.bmp

yaml
Copy code

(Screenshot: ./images/watcher_screenshot.png)

---

### 4. Undo Functionality
Every move operation is stored in `undo_history.json`, allowing users to revert the most recent organization action.

---

### 5. Logging Support
All file movements and errors are logged in:

organizer.log

yaml
Copy code

This helps in auditing and debugging.

---

### 6. Move or Copy Mode
Users can choose between:
- Moving files into category folders  
- Copying files while keeping originals  

---

### 7. Dry Run Mode
Allows users to preview how files will be categorized without actually moving anything.

---

## Project Structure

SmartFileOrganizer/
│
├── organizer.py
├── auto_watcher.py
├── config.json
├── undo_history.json
├── organizer.log (auto-generated)
├── requirements.txt
├── .gitignore
├── README.md
└── sample_files/ (test files)

yaml
Copy code

---

## Installation and Setup

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/SmartFileOrganizer.git
cd SmartFileOrganizer
2. Install Required Libraries
bash
Copy code
pip install -r requirements.txt
3. Run the Application
bash
Copy code
python organizer.py
If Tkinter is not available, the application automatically switches to CLI mode.

Configuration (config.json)
Modify categories and file extensions by editing config.json:

json
Copy code
{
  "Images": ["jpg", "png", "jpeg", "bmp"],
  "Videos": ["mp4"],
  "Documents": ["pdf", "txt", "docx"],
  "Archives": ["zip", "rar"],
  "Code": ["py", "java", "cpp"]
}
Technical Overview
File Categorization
The organize_folder() function reads extensions from config.json, determines the correct category, and moves or copies files accordingly.

Undo System
Each file movement is recorded as a from → to pair in undo_history.json.
The undo feature reverts files to their original location.

Watcher
auto_watcher.py uses the watchdog observer to detect new file creation events and automatically categorize them.

GUI Layer
The GUI is implemented with Tkinter and uses threads to keep the interface responsive during long-running actions.

Future Enhancements
Optional AI-based file classification

File preview within the GUI

Operation history dashboard

Support for cloud-synced folders

PDF export summarizing categorization results

Author
Payal Chavan
Big Data & Cloud Engineering Student
Interested in Python automation, cloud technologies, and real-time processing systems.

License
This project is distributed under the MIT License.