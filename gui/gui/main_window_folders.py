"""
GUI with Folder Support
Shows folders in tree view, allows navigation
"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTreeWidget, QTreeWidgetItem, QTextEdit,
    QLabel, QProgressBar, QInputDialog, QMessageBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QIcon
from backend.filesystem import FileSystem


class MainWindowFolders(QMainWindow):
    """Main window with folder support"""
    
    def __init__(self):
        super().__init__()
        
        # Create file system
        self.fs = FileSystem()
        
        # Setup UI
        self.init_ui()
        
        # Refresh display
        self.refresh_tree()
        self.update_storage()
        self.update_path_label()
    
    def init_ui(self):
        """Initialize user interface"""
        
        self.setWindowTitle("Virtual File System - With Folders")
        self.setGeometry(100, 100, 1000, 700)
        
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        
        # Main layout
        main_layout = QHBoxLayout()
        central.setLayout(main_layout)
        
        # LEFT PANEL - File/Folder Tree
        left_panel = self.create_tree_panel()
        main_layout.addWidget(left_panel, 2)
        
        # RIGHT PANEL - Operations
        right_panel = self.create_operations_panel()
        main_layout.addWidget(right_panel, 1)
        
        # Status bar
        self.statusBar().showMessage("Ready | Double-click folder to open")
    
    def create_tree_panel(self):
        """Create left panel with folder tree"""
        panel = QWidget()
        layout = QVBoxLayout()
        panel.setLayout(layout)
        
        # Path label (breadcrumb)
        self.path_label = QLabel("📂 Current: /")
        self.path_label.setFont(QFont("Arial", 11, QFont.Bold))
        self.path_label.setStyleSheet("background: #e3f2fd; padding: 8px; border-radius: 4px;")
        layout.addWidget(self.path_label)
        
        # Navigation buttons
        nav_layout = QHBoxLayout()
        
        btn_back = QPushButton("⬆️ Up (Parent)")
        btn_back.clicked.connect(self.go_parent)
        nav_layout.addWidget(btn_back)
        
        btn_root = QPushButton("🏠 Root")
        btn_root.clicked.connect(self.go_root)
        nav_layout.addWidget(btn_root)
        
        layout.addLayout(nav_layout)
        
        # Tree widget
        title = QLabel("📁 Files & Folders")
        title.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(title)
        
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Name", "Type", "Size", "Date"])
        self.tree.setColumnWidth(0, 200)
        self.tree.itemDoubleClicked.connect(self.on_item_double_clicked)
        self.tree.itemClicked.connect(self.on_item_selected)
        layout.addWidget(self.tree)
        
        # Storage info
        self.storage_label = QLabel("Storage: 0 / 1048576 bytes (0%)")
        layout.addWidget(self.storage_label)
        
        self.storage_bar = QProgressBar()
        self.storage_bar.setMaximum(100)
        layout.addWidget(self.storage_bar)
        
        return panel
    
    def create_operations_panel(self):
        """Create right panel with operations"""
        panel = QWidget()
        layout = QVBoxLayout()
        panel.setLayout(layout)
        
        # Title
        title = QLabel("🛠️ Operations")
        title.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(title)
        
        # Buttons
        btn_create_folder = QPushButton("📁 Create Folder")
        btn_create_folder.setMinimumHeight(40)
        btn_create_folder.clicked.connect(self.create_folder)
        btn_create_folder.setStyleSheet("background: #4CAF50; color: white; font-weight: bold;")
        layout.addWidget(btn_create_folder)
        
        btn_create_file = QPushButton("📄 Create File")
        btn_create_file.setMinimumHeight(40)
        btn_create_file.clicked.connect(self.create_file)
        btn_create_file.setStyleSheet("background: #2196F3; color: white; font-weight: bold;")
        layout.addWidget(btn_create_file)
        
        btn_write = QPushButton("✏️ Write to File")
        btn_write.setMinimumHeight(40)
        btn_write.clicked.connect(self.write_file)
        layout.addWidget(btn_write)
        
        btn_read = QPushButton("👁️ Read File")
        btn_read.setMinimumHeight(40)
        btn_read.clicked.connect(self.read_file)
        layout.addWidget(btn_read)
        
        btn_delete = QPushButton("🗑️ Delete")
        btn_delete.setMinimumHeight(40)
        btn_delete.clicked.connect(self.delete_item)
        btn_delete.setStyleSheet("background: #f44336; color: white;")
        layout.addWidget(btn_delete)
        
        btn_rename = QPushButton("✏️ Rename")
        btn_rename.setMinimumHeight(40)
        btn_rename.clicked.connect(self.rename_item)
        layout.addWidget(btn_rename)
        
        layout.addWidget(QLabel("─" * 30))
        
        btn_refresh = QPushButton("🔄 Refresh")
        btn_refresh.clicked.connect(self.refresh_tree)
        layout.addWidget(btn_refresh)
        
        # Content viewer
        layout.addWidget(QLabel("📄 File Content:"))
        self.content_viewer = QTextEdit()
        self.content_viewer.setReadOnly(True)
        self.content_viewer.setFont(QFont("Courier", 10))
        layout.addWidget(self.content_viewer)
        
        layout.addStretch()
        
        return panel
    
    def refresh_tree(self):
        """Refresh the file/folder tree"""
        self.tree.clear()
        
        items = self.fs.list_current_directory()
        
        if not items:
            empty_item = QTreeWidgetItem(["(Empty folder)", "", "", ""])
            empty_item.setFlags(Qt.NoItemFlags)
            self.tree.addTopLevelItem(empty_item)
        else:
            for item_info in items:
                icon = "📁" if item_info['type'] == 'folder' else "📄"
                
                tree_item = QTreeWidgetItem([
                    f"{icon} {item_info['filename']}",
                    item_info['type'],
                    f"{item_info['size']}B" if item_info['type'] == 'file' else "-",
                    item_info['created'][:16]
                ])
                
                # Store item data
                tree_item.setData(0, Qt.UserRole, item_info)
                
                self.tree.addTopLevelItem(tree_item)
    
    def update_storage(self):
        """Update storage display"""
        stats = self.fs.get_storage_stats()
        
        self.storage_label.setText(
            f"Storage: {stats['used_bytes']} / {stats['total_bytes']} bytes ({stats['usage_percentage']}%)"
        )
        
        self.storage_bar.setValue(stats['usage_percentage'])
    
    def update_path_label(self):
        """Update current path display"""
        path = self.fs.get_current_path()
        self.path_label.setText(f"📂 Current: {path}")
    
    def on_item_selected(self, item, column):
        """Handle item selection"""
        data = item.data(0, Qt.UserRole)
        if data:
            self.statusBar().showMessage(f"Selected: {data['filename']} ({data['type']})")
    
    def on_item_double_clicked(self, item, column):
        """Handle double-click - open folder or read file"""
        data = item.data(0, Qt.UserRole)
        if not data:
            return
        
        if data['type'] == 'folder':
            # Open folder
            success, msg = self.fs.change_directory(data['filename'])
            if success:
                self.refresh_tree()
                self.update_path_label()
                self.statusBar().showMessage(msg)
            else:
                QMessageBox.warning(self, "Error", msg)
        else:
            # Read file
            self.read_file_by_name(data['filename'])
    
    def create_folder(self):
        """Create new folder"""
        name, ok = QInputDialog.getText(self, "Create Folder", "Folder name:")
        
        if ok and name:
            success, msg = self.fs.create_folder(name)
            
            if success:
                QMessageBox.information(self, "Success", msg)
                self.refresh_tree()
                self.update_storage()
            else:
                QMessageBox.warning(self, "Error", msg)
    
    def create_file(self):
        """Create new file"""
        name, ok = QInputDialog.getText(self, "Create File", "File name:")
        
        if ok and name:
            success, msg = self.fs.create_file(name)
            
            if success:
                QMessageBox.information(self, "Success", msg)
                self.refresh_tree()
                self.update_storage()
            else:
                QMessageBox.warning(self, "Error", msg)
    
    def write_file(self):
        """Write to selected file"""
        item = self.tree.currentItem()
        if not item:
            QMessageBox.warning(self, "Error", "Please select a file first!")
            return
        
        data = item.data(0, Qt.UserRole)
        if not data or data['type'] != 'file':
            QMessageBox.warning(self, "Error", "Please select a FILE (not a folder)!")
            return
        
        content, ok = QInputDialog.getMultiLineText(
            self,
            "Write to File",
            f"Enter content for '{data['filename']}':"
        )
        
        if ok:
            success, msg = self.fs.write_file(data['filename'], content)
            
            if success:
                QMessageBox.information(self, "Success", msg)
                self.refresh_tree()
                self.update_storage()
            else:
                QMessageBox.warning(self, "Error", msg)
    
    def read_file(self):
        """Read selected file"""
        item = self.tree.currentItem()
        if not item:
            QMessageBox.warning(self, "Error", "Please select a file first!")
            return
        
        data = item.data(0, Qt.UserRole)
        if not data or data['type'] != 'file':
            QMessageBox.warning(self, "Error", "Please select a FILE (not a folder)!")
            return
        
        self.read_file_by_name(data['filename'])
    
    def read_file_by_name(self, filename):
        """Read file by name"""
        success, result = self.fs.read_file(filename)
        
        if success:
            try:
                content = result.decode('utf-8')
                self.content_viewer.setPlainText(content)
                self.statusBar().showMessage(f"Read {len(result)} bytes from '{filename}'")
            except:
                self.content_viewer.setPlainText(f"[Binary Data - {len(result)} bytes]")
        else:
            QMessageBox.warning(self, "Error", result)
    
    def delete_item(self):
        """Delete selected file or folder"""
        item = self.tree.currentItem()
        if not item:
            QMessageBox.warning(self, "Error", "Please select an item first!")
            return
        
        data = item.data(0, Qt.UserRole)
        if not data:
            return
        
        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Delete '{data['filename']}' ({data['type']})?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            success, msg = self.fs.delete_file(data['filename'])
            
            if success:
                self.refresh_tree()
                self.update_storage()
                self.content_viewer.clear()
                self.statusBar().showMessage(msg)
            else:
                QMessageBox.warning(self, "Error", msg)
    
    def rename_item(self):
        """Rename selected item"""
        item = self.tree.currentItem()
        if not item:
            QMessageBox.warning(self, "Error", "Please select an item first!")
            return
        
        data = item.data(0, Qt.UserRole)
        if not data:
            return
        
        new_name, ok = QInputDialog.getText(
            self,
            "Rename",
            f"Rename '{data['filename']}' to:"
        )
        
        if ok and new_name:
            # Get the inode
            current_dir = self.fs.inodes_by_id[self.fs.current_directory_id]
            
            # Find the item
            target_id = None
            for child_id in current_dir.children:
                child = self.fs.inodes_by_id[child_id]
                if child.filename == data['filename']:
                    target_id = child_id
                    break
            
            if target_id:
                # Check if new name exists
                for child_id in current_dir.children:
                    child = self.fs.inodes_by_id[child_id]
                    if child.filename == new_name:
                        QMessageBox.warning(self, "Error", f"'{new_name}' already exists!")
                        return
                
                # Rename
                inode = self.fs.inodes_by_id[target_id]
                old_path = self.fs._get_full_path(inode)
                
                inode.filename = new_name
                
                new_path = self.fs._get_full_path(inode)
                
                # Update inodes dict
                if old_path in self.fs.inodes:
                    del self.fs.inodes[old_path]
                self.fs.inodes[new_path] = inode
                
                QMessageBox.information(self, "Success", f"Renamed to '{new_name}'")
                self.refresh_tree()
    
    def go_parent(self):
        """Go to parent directory"""
        success, msg = self.fs.change_directory("..")
        if success:
            self.refresh_tree()
            self.update_path_label()
            self.statusBar().showMessage(msg)
        else:
            QMessageBox.information(self, "Info", msg)
    
    def go_root(self):
        """Go to root directory"""
        success, msg = self.fs.change_directory("/")
        self.refresh_tree()
        self.update_path_label()
        self.statusBar().showMessage(msg)


# Run the GUI
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication
    
    app = QApplication(sys.argv)
    window = MainWindowFolders()
    window.show()
    sys.exit(app.exec_())

