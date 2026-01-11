import customtkinter as ctk

class LogPanel(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.text = ctk.CTkTextbox(self, state='disabled', wrap='none', width=700, height=260)
        self.text.pack(fill='both', expand=True, padx=6, pady=6)

    def append(self, msg):
        self.text.configure(state='normal')
        self.text.insert('end', str(msg)+'\n')
        self.text.see('end')  # Auto scroll
        self.text.configure(state='disabled')
