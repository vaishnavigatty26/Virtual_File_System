

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QListWidget, QTextEdit, QLabel,
    QProgressBar, QInputDialog, QMessageBox, QListWidgetItem
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from backend.filesystem import FileSystem
import pickle
import os


class MainWindow(QMainWindow):
    """Main application window - Original Design"""
    
    def __init__(self):
        super().__init__()
        
        # Create file system
        self.fs = FileSystem()
        
        # Track selected file
        self.selected_file = None
        
        # Persistence
        self.save_file = "filesystem_data.pkl"
        self.load_from_disk()
        
        # Setup UI
        self.init_ui()
        
        # Refresh
        self.refresh_file_list()
        self.update_storage_bar()
    
    def init_ui(self):
        """Initialize the user interface"""
        
        # Window settings
        self.setWindowTitle("Virtual File System - GUI Based")
        self.setGeometry(100, 100, 900, 600)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout (horizontal)
        main_layout = QHBoxLayout()
        central_widget.setLayout(main_layout)
        
        # LEFT PANEL - File Browser
        left_panel = self.create_file_browser_panel()
        main_layout.addWidget(left_panel, 2)
        
        # RIGHT PANEL - Operations
        right_panel = self.create_operations_panel()
        main_layout.addWidget(right_panel, 1)
        
        # Status bar
        self.statusBar().showMessage("Ready")
    
    def create_file_browser_panel(self):
        """Create left panel with file list"""
        panel = QWidget()
        layout = QVBoxLayout()
        panel.setLayout(layout)
        
        # Title
        title = QLabel("📁 File Browser")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        layout.addWidget(title)
        
        # File list
        self.file_list = QListWidget()
        self.file_list.setFont(QFont("Courier", 10))
        self.file_list.itemClicked.connect(self.on_file_selected)
        self.file_list.itemDoubleClicked.connect(self.on_file_double_clicked)
        layout.addWidget(self.file_list)
        
        # Storage info label
        self.storage_label = QLabel("Storage: 0 / 1048576 bytes (0%)")
        layout.addWidget(self.storage_label)
        
        # Storage bar
        self.storage_bar = QProgressBar()
        self.storage_bar.setMaximum(100)
        self.storage_bar.setValue(0)
        layout.addWidget(self.storage_bar)
        
        # Free blocks label
        self.blocks_label = QLabel("Free Blocks: 256 / 256")
        layout.addWidget(self.blocks_label)
        
        return panel
    
    def create_operations_panel(self):
        """Create right panel with operation buttons"""
        panel = QWidget()
        layout = QVBoxLayout()
        panel.setLayout(layout)
        
        # Title
        title = QLabel("🔧 Operations")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        layout.addWidget(title)
        
        # CREATE button
        btn_create = QPushButton("➕ Create File")
        btn_create.setMinimumHeight(40)
        btn_create.clicked.connect(self.create_file)
        btn_create.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold;")
        layout.addWidget(btn_create)
        
        # WRITE button
        btn_write = QPushButton("✏️ Write File")
        btn_write.setMinimumHeight(40)
        btn_write.clicked.connect(self.write_file)
        btn_write.setStyleSheet("background-color: #2196F3; color: white; font-weight: bold;")
        layout.addWidget(btn_write)
        
        # READ button
        btn_read = QPushButton("👁️ Read File")
        btn_read.setMinimumHeight(40)
        btn_read.clicked.connect(self.read_file)
        btn_read.setStyleSheet("background-color: #9E9E9E; color: white; font-weight: bold;")
        layout.addWidget(btn_read)
        
        # RENAME button
        btn_rename = QPushButton("📝 Rename File")
        btn_rename.setMinimumHeight(40)
        btn_rename.clicked.connect(self.rename_file)
        btn_rename.setStyleSheet("background-color: #FF9800; color: white; font-weight: bold;")
        layout.addWidget(btn_rename)
        
        # DELETE button
        btn_delete = QPushButton("🗑️ Delete File")
        btn_delete.setMinimumHeight(40)
        btn_delete.clicked.connect(self.delete_file)
        btn_delete.setStyleSheet("background-color: #F44336; color: white; font-weight: bold;")
        layout.addWidget(btn_delete)
        
        # FILE INFO button
        btn_info = QPushButton("ℹ️ File Info")
        btn_info.setMinimumHeight(40)
        btn_info.clicked.connect(self.show_file_info)
        btn_info.setStyleSheet("background-color: #9E9E9E; color: white; font-weight: bold;")
        layout.addWidget(btn_info)
        
        # CHANGE PERMISSIONS button
        btn_permissions = QPushButton("🔒 Change Permissions")
        btn_permissions.setMinimumHeight(40)
        btn_permissions.clicked.connect(self.change_permissions)
        btn_permissions.setStyleSheet("background-color: #9E9E9E; color: white; font-weight: bold;")
        layout.addWidget(btn_permissions)
        
        # Separator
        layout.addWidget(QLabel(""))
        
        # File content viewer label
        content_label = QLabel("📄 File Content:")
        content_label.setFont(QFont("Arial", 11, QFont.Bold))
        layout.addWidget(content_label)
        
        # File content viewer
        self.content_viewer = QTextEdit()
        self.content_viewer.setReadOnly(True)
        self.content_viewer.setFont(QFont("Courier", 10))
        self.content_viewer.setPlaceholderText("File content will appear here...")
        layout.addWidget(self.content_viewer)
        
        layout.addStretch()
        
        return panel
    
    # ========================================
    # FILE OPERATIONS
    # ========================================
    
    def create_file(self):
        """Create a new file"""
        filename, ok = QInputDialog.getText(
            self, 
            "Create File",
            "Enter filename:"
        )
        
        if not ok or not filename:
            return
        
        success, message = self.fs.create_file(filename)
        
        if success:
            QMessageBox.information(self, "Success", message)
            self.refresh_file_list()
            self.update_storage_bar()
            self.auto_save()
        else:
            QMessageBox.warning(self, "Error", message)
        
        self.statusBar().showMessage(message)
    
    def write_file(self):
        """Write to a file"""
        if not self.selected_file:
            QMessageBox.warning(self, "Error", "Please select a file first!")
            return
        
        data, ok = QInputDialog.getMultiLineText(
            self,
            "Write to File",
            f"Enter content for '{self.selected_file}':"
        )
        
        if not ok:
            return
        
        success, message = self.fs.write_file(self.selected_file, data)
        
        if success:
            QMessageBox.information(self, "Success", message)
            self.refresh_file_list()
            self.update_storage_bar()
            self.auto_save()
        else:
            QMessageBox.warning(self, "Error", message)
        
        self.statusBar().showMessage(message)
    
    def read_file(self):
        """Read a file"""
        if not self.selected_file:
            QMessageBox.warning(self, "Error", "Please select a file first!")
            return
        
        success, result = self.fs.read_file(self.selected_file)
        
        if success:
            try:
                content = result.decode('utf-8')
                self.content_viewer.setPlainText(content)
                self.statusBar().showMessage(f"Read {len(result)} bytes from '{self.selected_file}'")
            except:
                self.content_viewer.setPlainText(f"[Binary Data - {len(result)} bytes]")
                self.statusBar().showMessage(f"File contains binary data")
        else:
            QMessageBox.warning(self, "Error", result)
            self.statusBar().showMessage(result)
    
    def delete_file(self):
        """Delete a file"""
        if not self.selected_file:
            QMessageBox.warning(self, "Error", "Please select a file first!")
            return
        
        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Are you sure you want to delete '{self.selected_file}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.No:
            return
        
        filename = self.selected_file
        success, message = self.fs.delete_file(filename)
        
        if success:
            self.selected_file = None
            self.content_viewer.clear()
            self.refresh_file_list()
            self.update_storage_bar()
            self.auto_save()
            self.statusBar().showMessage(message)
        else:
            QMessageBox.warning(self, "Error", message)
            self.statusBar().showMessage(message)
    
    def rename_file(self):
        """Rename a file - FIXED VERSION"""
        if not self.selected_file:
            QMessageBox.warning(self, "Error", "Please select a file first!")
            return
        
        new_name, ok = QInputDialog.getText(
            self,
            "Rename File",
            f"Rename '{self.selected_file}' to:"
        )
        
        if not ok or not new_name:
            return
        
        # Use the backend rename method
        success, message = self.fs.rename_file(self.selected_file, new_name)
        
        if success:
            self.selected_file = new_name
            QMessageBox.information(self, "Success", message)
            self.refresh_file_list()
            self.auto_save()
            self.statusBar().showMessage(message)
        else:
            QMessageBox.warning(self, "Error", message)
            self.statusBar().showMessage(message)
    
    def show_file_info(self):
        """Show file information - FIXED VERSION"""
        if not self.selected_file:
            QMessageBox.warning(self, "Error", "Please select a file first!")
            return
        
        # Get the inode directly from simple system
        if self.selected_file not in self.fs.inodes:
            QMessageBox.warning(self, "Error", "File not found!")
            return
        
        inode = self.fs.inodes[self.selected_file]
        info = inode.get_info()
        
        details = f"""
Filename: {info['filename']}
Type: {info['type']}
Size: {info['size']} bytes
Blocks Used: {info['blocks']}
Created: {info['created']}
Modified: {info['modified']}

Block IDs: {inode.block_ids if inode.block_ids else 'None'}

Permissions:
  Read: {'Yes' if inode.can_read else 'No'}
  Write: {'Yes' if inode.can_write else 'No'}
        """
        
        QMessageBox.information(self, f"File Info: {self.selected_file}", details)
    
    def change_permissions(self):
        """Change file permissions"""
        if not self.selected_file:
            QMessageBox.warning(self, "Error", "Please select a file first!")
            return
        
        if self.selected_file not in self.fs.inodes:
            QMessageBox.warning(self, "Error", "File not found!")
            return
        
        inode = self.fs.inodes[self.selected_file]
        
        # Create dialog with checkboxes
        from PyQt5.QtWidgets import QDialog, QCheckBox, QDialogButtonBox
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Change Permissions")
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel(f"Permissions for '{self.selected_file}':"))
        
        cb_read = QCheckBox("Read")
        cb_read.setChecked(inode.can_read)
        layout.addWidget(cb_read)
        
        cb_write = QCheckBox("Write")
        cb_write.setChecked(inode.can_write)
        layout.addWidget(cb_write)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        
        dialog.setLayout(layout)
        
        if dialog.exec_():
            inode.can_read = cb_read.isChecked()
            inode.can_write = cb_write.isChecked()
            self.auto_save()
            QMessageBox.information(self, "Success", "Permissions updated!")
            self.statusBar().showMessage("Permissions updated")
    
    # ========================================
    # UI UPDATE FUNCTIONS
    # ========================================
    
    def refresh_file_list(self):
        """Refresh the file list display"""
        self.file_list.clear()
        
        # Get files from current directory (only files, not folders)
        items = self.fs.list_current_directory()
        files = [item for item in items if item['type'] == 'file']
        
        if not files:
            item = QListWidgetItem("(No files)")
            item.setFlags(Qt.NoItemFlags)
            self.file_list.addItem(item)
        else:
            for file_info in files:
                text = f"{file_info['filename']} | {file_info['size']}B | {file_info['blocks']} blocks"
                self.file_list.addItem(text)
    
    def update_storage_bar(self):
        """Update storage usage display"""
        stats = self.fs.get_storage_stats()
        
        # Update label
        self.storage_label.setText(
            f"Storage: {stats['used_bytes']} / {stats['total_bytes']} bytes ({stats['usage_percentage']}%)"
        )
        
        # Update progress bar
        self.storage_bar.setValue(stats['usage_percentage'])
        
        # Update blocks label
        self.blocks_label.setText(
            f"Free Blocks: {stats['free_blocks']} / {stats['total_blocks']}"
        )
    
    # ========================================
    # EVENT HANDLERS
    # ========================================
    
    def on_file_selected(self, item):
        """Handle file selection"""
        text = item.text()
        if text != "(No files)":
            filename = text.split(" | ")[0]
            self.selected_file = filename
            self.statusBar().showMessage(f"Selected: {filename}")
    
    def on_file_double_clicked(self, item):
        """Handle file double-click (auto-read)"""
        self.read_file()
    
    # ========================================
    # PERSISTENCE
    # ========================================
    
    def auto_save(self):
        """Automatically save after operations"""
        try:
            # Save using the backend's save_state method
            self.fs.save_state()
        except Exception as e:
            print(f"Auto-save failed: {e}")
    
    def load_from_disk(self):
        """Load file system from disk"""
        # The backend already loads state in __init__
        # This is just here for compatibility
        pass


# Run the application
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication
    
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

