import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import os

class RemetentesView(ctk.CTkFrame):
    def __init__(self, master, settings, status_var=None):
        super().__init__(master)
        self.settings = settings
        self.status_var = status_var
        self._build()
        self.load_from_file()

    def _build(self):
        # Top bar: file path + actions
        top = ctk.CTkFrame(self)
        top.pack(fill='x', padx=10, pady=(10, 8))

        ctk.CTkLabel(top, text='Authorized Senders File (one email per line):', font=('Segoe UI', 13, 'bold')).pack(anchor='w')

        path_row = ctk.CTkFrame(top)
        path_row.pack(fill='x', pady=(6, 0))
        self.path_entry = ctk.CTkEntry(path_row)
        self.path_entry.insert(0, self.settings.get('remetentes_txt') or '')
        self.path_entry.pack(side='left', fill='x', expand=True)
        ctk.CTkButton(path_row, text='Select File...', width=160, command=self.on_select_file).pack(side='left', padx=(6,0))

        actions = ctk.CTkFrame(top)
        actions.pack(fill='x', pady=(8, 0))
        ctk.CTkButton(actions, text='Reload', command=self.load_from_file).pack(side='left')
        ctk.CTkButton(actions, text='Save List', command=self.save_to_file).pack(side='left', padx=(6,0))
        ctk.CTkButton(actions, text='Import...', command=self.on_import).pack(side='left', padx=(6,0))
        ctk.CTkButton(actions, text='Export...', command=self.on_export).pack(side='left', padx=(6,0))

        # Body: list + controls
        body = ctk.CTkFrame(self)
        body.pack(fill='both', expand=True, padx=10, pady=(6,10))

        left = ctk.CTkFrame(body)
        left.pack(side='left', fill='y')
        right = ctk.CTkFrame(body)
        right.pack(side='left', fill='both', expand=True, padx=(8,0))

        # Left controls (Add/Remove)
        ctk.CTkLabel(left, text='New Sender (email):').pack(anchor='w')
        self.new_entry = ctk.CTkEntry(left, width=260)
        self.new_entry.pack(anchor='w', pady=(2,8))
        ctk.CTkButton(left, text='Add', command=self.on_add, width=140).pack(anchor='w')
        ctk.CTkButton(left, text='Remove Selected', command=self.on_remove, width=180).pack(anchor='w', pady=(8,0))
        ctk.CTkButton(left, text='Clear List', command=self.on_clear, width=140).pack(anchor='w', pady=(8,0))

        # Right list
        self.listbox = tk.Listbox(right, selectmode=tk.SINGLE, activestyle='dotbox', exportselection=False)
        self.listbox.pack(side='left', fill='both', expand=True)
        sb = tk.Scrollbar(right, orient='vertical', command=self.listbox.yview)
        sb.pack(side='left', fill='y')
        self.listbox.configure(yscrollcommand=sb.set)

    def _get_path(self):
        return self.path_entry.get().strip()

    def load_from_file(self):
        path = self._get_path()
        self.listbox.delete(0, tk.END)
        if not path:
            self._set_status('Please specify a senders file.')
            return
        try:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    lines = [ln.strip() for ln in f.readlines() if ln.strip()]
                for ln in lines:
                    self.listbox.insert(tk.END, ln)
                self._set_status(f'{len(lines)} sender(s) loaded.')
            else:
                self._set_status('File does not exist. You can save to create it.')
        except Exception as e:
            self._set_status(f'Error loading: {e}')

    def save_to_file(self):
        path = self._get_path()
        if not path:
            self._set_status('Please specify a file to save.')
            return
        try:
            os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
            items = [self.listbox.get(i) for i in range(self.listbox.size())]
            with open(path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(items) + ('\n' if items else ''))
            # Update settings
            self.settings.set('remetentes_txt', path)
            self.settings.save()
            self._set_status('List saved successfully.')
        except Exception as e:
            self._set_status(f'Error saving: {e}')

    def on_select_file(self):
        path = filedialog.askopenfilename(title='Select Senders File', filetypes=[('Text', '*.txt'), ('All Files', '*.*')])
        if path:
            self.path_entry.delete(0, 'end')
            self.path_entry.insert(0, path)
            # Update settings and reload
            self.settings.set('remetentes_txt', path)
            self.settings.save()
            self.load_from_file()

    def on_add(self):
        email = (self.new_entry.get() or '').strip()
        if not email:
            return
        if not self._valid_email(email):
            self._set_status('Invalid email. Example: user@domain.com')
            return
        # Avoid duplicates (case-insensitive)
        existing = [self.listbox.get(i).lower() for i in range(self.listbox.size())]
        if email.lower() in existing:
            self._set_status('Email is already in the list.')
            return
        self.listbox.insert(tk.END, email)
        self.new_entry.delete(0, 'end')
        self._set_status("Email added. Don't forget to save.")

    def on_remove(self):
        sel = self.listbox.curselection()
        if not sel:
            return
        self.listbox.delete(sel[0])
        self._set_status("Removed. Don't forget to save.")

    def on_clear(self):
        if messagebox.askyesno('Confirm', 'Do you want to clear the entire senders list?'):
            self.listbox.delete(0, tk.END)
            self._set_status("List cleared. Don't forget to save.")

    def on_import(self):
        path = filedialog.askopenfilename(title='Import Senders List', filetypes=[('Text', '*.txt'), ('All Files', '*.*')])
        if not path:
            return
        try:
            with open(path, 'r', encoding='utf-8') as f:
                lines = [ln.strip() for ln in f.readlines() if ln.strip()]
            existing = set(self.listbox.get(i).lower() for i in range(self.listbox.size()))
            added = 0
            for ln in lines:
                if ln.lower() not in existing:
                    self.listbox.insert(tk.END, ln)
                    existing.add(ln.lower())
                    added += 1
            self._set_status(f"Imported {added} sender(s). Don't forget to save.")
        except Exception as e:
            self._set_status(f'Error importing: {e}')

    def on_export(self):
        path = filedialog.asksaveasfilename(title='Export Senders List', defaultextension='.txt', filetypes=[('Text', '*.txt')])
        if not path:
            return
        try:
            items = [self.listbox.get(i) for i in range(self.listbox.size())]
            with open(path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(items) + ('\n' if items else ''))
            self._set_status('List exported successfully.')
        except Exception as e:
            self._set_status(f'Error exporting: {e}')

    def _valid_email(self, email: str) -> bool:
        # Simple validation
        return '@' in email and '.' in email.split('@')[-1]

    def _set_status(self, msg: str):
        if self.status_var is not None:
            self.status_var.set(msg)
