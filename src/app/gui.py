"""
GUI initialization for DocFlow
Sets up the main application window and CustomTkinter theme
"""
import os
import sys
import customtkinter as ctk
from .utils.config import Settings
from .controllers.main_controller import MainController
from .views.main_view import MainView

APP_TITLE = "DocFlow - Document Processing Automation"
ICON_PATH = os.path.join(os.path.dirname(__file__), '../../assets/icons/app.ico')
THEME_PATH = os.path.join(os.path.dirname(__file__), 'theme.json')


def run_app():
    """Initialize and run the DocFlow application"""
    ctk.set_appearance_mode('system')  # Use system appearance
    ctk.set_default_color_theme(THEME_PATH)
    
    settings = Settings()
    controller = MainController(settings)
    
    class DocFlowWindow(ctk.CTk):
        """Main application window"""
        
        def __init__(self):
            super().__init__()
            self.title(APP_TITLE)
            try:
                self.iconbitmap(ICON_PATH)
            except Exception:
                pass  # Default icon if fails
            self.protocol("WM_DELETE_WINDOW", self.on_close)
            # Set initial resolution and center on screen
            self.geometry('1080x720')
            self.update_idletasks()
            try:
                sw = self.winfo_screenwidth()
                sh = self.winfo_screenheight()
                ww = 1080
                wh = 720
                x = (sw - ww) // 2
                y = (sh - wh) // 2
                self.geometry(f"{ww}x{wh}+{max(x, 0)}+{max(y, 0)}")
            except Exception:
                pass
            self.resizable(True, True)

            # Main view
            self.main_view = MainView(self, controller, settings)
            self.main_view.pack(fill="both", expand=True)
        
        def on_close(self):
            """Handle window close event"""
            controller.shutdown()
            self.destroy()

    app = DocFlowWindow()
    app.mainloop()


