import customtkinter as ctk

class Toolbar(ctk.CTkFrame):
    def __init__(self, master, controller):
        super().__init__(master)
        self.controller = controller
        self.btn_exec = ctk.CTkButton(self, text='Execute', command=self.on_exec, width=110)
        self.btn_exec.pack(side='left', padx=(6,6), pady=8)
        self.btn_stop = ctk.CTkButton(self, text='Stop', command=self.on_stop, width=110)
        self.btn_stop.pack(side='left', padx=(0,6), pady=8)

    def on_exec(self):
        self.controller.start_job()
        self.btn_exec.configure(state='disabled')
        self.btn_stop.configure(state='normal')

    def on_stop(self):
        self.controller.stop_job()
        self.btn_stop.configure(state='disabled')
        self.btn_exec.configure(state='normal')
