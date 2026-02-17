from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical, Container
from textual.widgets import (
    Header, Footer, Static, Button, Input, TextArea,
    DataTable, Label
)
from textual.screen import Screen

from backend.filesystem import FileSystem


class FileSystemTUI(App):
    """Virtual File System - TUI (Shared Backend)"""

    CSS = """
    Screen { background: $surface; }

    #title {
        dock: top;
        height: 3;
        background: $primary;
        content-align: center middle;
        text-style: bold;
    }

    #main_container { height: 100%; }

    #left_panel {
        width: 50%;
        border: solid $primary;
        padding: 1;
    }

    #right_panel {
        width: 50%;
        border: solid $accent;
        padding: 1;
    }

    #file_table { height: 80%; }

    #storage_info {
        height: 15%;
        background: $surface-darken-1;
        padding: 1;
        margin: 1;
    }

    #content_area {
        height: 85%;
        border: solid $success;
        padding: 1;
    }

    #button_bar {
        height: 10%;
        layout: horizontal;
        padding: 1;
    }

    Button { margin: 0 1; }

    #status_bar {
        dock: bottom;
        height: 3;
        background: $surface-darken-2;
        padding: 1;
    }
    """

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("c", "create_file", "Create"),
        ("r", "read_file", "Read"),
        ("w", "write_file", "Write"),
        ("d", "delete_file", "Delete"),
        ("n", "rename_file", "Rename"),
        ("l", "refresh", "Refresh"),
    ]

    def __init__(self):
        super().__init__()
        self.fs = FileSystem()   # ✅ ONLY backend source
        self.selected_file = None

    # ---------------- UI ----------------

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static("🗂️  VIRTUAL FILE SYSTEM - TUI MODE", id="title")

        with Horizontal(id="main_container"):
            with Vertical(id="left_panel"):
                yield Label("📁 File Browser")
                yield DataTable(id="file_table", cursor_type="row")
                yield Static("", id="storage_info")

            with Vertical(id="right_panel"):
                yield Label("📄 File Content")
                yield TextArea("Select a file and press 'r' to read...", id="content_area")

                with Horizontal(id="button_bar"):
                    yield Button("Create [c]", id="btn_create")
                    yield Button("Read [r]", id="btn_read")
                    yield Button("Write [w]", id="btn_write")
                    yield Button("Delete [d]", id="btn_delete")
                    yield Button("Rename [n]", id="btn_rename")

        yield Static("Ready", id="status_bar")
        yield Footer()

    def on_mount(self):
        table = self.query_one("#file_table", DataTable)
        table.add_columns("Filename", "Size", "Blocks", "Created")
        self.refresh_files()

    # ---------------- Helpers ----------------

    def refresh_files(self):
        table = self.query_one("#file_table", DataTable)
        table.clear()

        files = self.fs.list_files()
        if not files:
            table.add_row("(No files)", "-", "-", "-")
        else:
            for f in files:
                table.add_row(
                    f["filename"],
                    f"{f['size']}B",
                    str(f["blocks"]),
                    f["created"][:16]
                )

        stats = self.fs.get_storage_stats()
        info = self.query_one("#storage_info", Static)
        info.update(
            f"Storage: {stats['used_bytes']} / {stats['total_bytes']} bytes\n"
            f"Free Blocks: {stats['free_blocks']} / {stats['total_blocks']}"
        )

    def update_status(self, msg):
        self.query_one("#status_bar", Static).update(msg)

    def on_data_table_row_selected(self, event):
        table = self.query_one("#file_table", DataTable)
        row = table.get_row_at(event.cursor_row)
        if row and row[0] != "(No files)":
            self.selected_file = row[0]
            self.update_status(f"Selected: {self.selected_file}")

    # ---------------- Actions ----------------

    def action_create_file(self):
        self.push_screen(InputDialog("Enter filename:", self._do_create))

    def _do_create(self, name):
        success, msg = self.fs.create_file(name)
        self.update_status(msg)
        if success:
            self.refresh_files()

    def action_read_file(self):
        if not self.selected_file:
            self.update_status("No file selected")
            return

        success, data = self.fs.read_file(self.selected_file)
        area = self.query_one("#content_area", TextArea)

        if success:
            try:
                area.load_text(data.decode())
            except:
                area.load_text("[Binary data]")
            self.update_status("File read")
        else:
            self.update_status(data)

    def action_write_file(self):
        if not self.selected_file:
            self.update_status("No file selected")
            return

        self.push_screen(TextDialog("Enter content:", self._do_write))

    def _do_write(self, text):
        success, msg = self.fs.write_file(self.selected_file, text)
        self.update_status(msg)
        if success:
            self.refresh_files()

    def action_delete_file(self):
        if not self.selected_file:
            self.update_status("No file selected")
            return

        success, msg = self.fs.delete_file(self.selected_file)
        self.selected_file = None
        self.update_status(msg)
        self.refresh_files()

    def action_rename_file(self):
        if not self.selected_file:
            self.update_status("No file selected")
            return

        self.push_screen(InputDialog("New filename:", self._do_rename))

    def _do_rename(self, new):
        success, msg = self.fs.rename_file(self.selected_file, new)
        if success:
            self.selected_file = new
            self.refresh_files()
        self.update_status(msg)


# ---------------- Dialogs ----------------

class InputDialog(Screen):
    def __init__(self, prompt, callback):
        super().__init__()
        self.prompt = prompt
        self.callback = callback

    def compose(self):
        with Container():
            yield Static(self.prompt)
            yield Input(id="input")
            yield Button("OK", id="ok")

    def on_button_pressed(self, event):
        value = self.query_one("#input", Input).value
        self.callback(value)
        self.app.pop_screen()


class TextDialog(Screen):
    def __init__(self, prompt, callback):
        super().__init__()
        self.prompt = prompt
        self.callback = callback

    def compose(self):
        with Container():
            yield Static(self.prompt)
            yield TextArea(id="text")
            yield Button("Save", id="save")

    def on_button_pressed(self, event):
        text = self.query_one("#text", TextArea).text
        self.callback(text)
        self.app.pop_screen()


# ---------------- MAIN ----------------

if __name__ == "__main__":
    FileSystemTUI().run()

