import customtkinter as ctk
from tkinter import filedialog, messagebox
import tkinter as tk
import os

class ConfigView(ctk.CTkFrame):
    CAMPOS = [
        ("imap_server", "IMAP Server"),
        ("email_user", "Email (username)"),
        ("email_pass", "Email Password (App Password for Gmail)"),
        ("folder_tmp", "TEMP Folder for Attachments"),
        ("folder_a", "Folder for Company A (Invoice Input)"),
        ("folder_b", "Folder for Company B (Invoice Input)"),
        ("folder_outros", "Folder for Other Companies"),
        ("cnpj_a", "Company A Tax ID"),
        ("cnpj_b", "Company B Tax ID"),
        ("excel_modelo", "Customize Report"),
        ("ignore_keywords", "Keywords to Ignore (comma-separated)"),
        ("subject_keywords", "Required Subject Keywords (comma-separated)"),
    ]

    def __init__(self, master, settings, status_var):
        super().__init__(master)
        self.settings = settings
        self.status_var = status_var
        self.entradas = {}
        self._field_buttons = {}
        self._editable = False
        # Snapshot of loaded settings (used for "Restore Defaults")
        self._loaded_defaults = dict(self.settings.data)

        # Button bar at top
        btns = ctk.CTkFrame(self)
        btns.pack(fill='x', pady=(8, 12))
        self.btn_editar = ctk.CTkButton(btns, text="Edit", width=110, command=self.on_toggle_edit)
        self.btn_editar.pack(side='left', padx=(12, 6))
        self.btn_salvar = ctk.CTkButton(btns, text="Save Configuration", command=self.on_salvar, state='disabled')
        self.btn_salvar.pack(side='left', padx=(6, 6))
        self.btn_restaurar = ctk.CTkButton(btns, text="Restore Defaults", command=self.on_restore_defaults)
        self.btn_restaurar.pack(side='left', padx=(6, 0))
        self.btn_restaurar_ultimo = ctk.CTkButton(btns, text="Restore Last Saved", command=self.on_restore_last)
        self.btn_restaurar_ultimo.pack(side='left', padx=(6, 0))

        # Fields below
        self.create_fields()

        # Start locked after creating fields
        self.set_editable(False)

    def set_editable(self, editable: bool):
        self._editable = editable
        for key, entry in self.entradas.items():
            # Adjust visual style in addition to state
            if editable:
                # Black text in light mode and white in dark mode
                entry.configure(state='normal', text_color=("#000000", "#FFFFFF"))
            else:
                # Gray text similar to Windows when disabled
                entry.configure(state='disabled', text_color=("#A0A0A0", "#A0A0A0"))
            # Also disable auxiliary field buttons
            btn = self._field_buttons.get(key)
            if btn:
                btn.configure(state='normal' if editable else 'disabled')
        # Checkboxes do seletor de campos
        for cb in getattr(self, '_report_checkboxes', []):
            try:
                cb.configure(state='normal' if editable else 'disabled')
            except Exception:
                pass
        if hasattr(self, 'btn_salvar'):
            self.btn_salvar.configure(state='normal' if editable else 'disabled')
        if hasattr(self, 'btn_editar'):
            self.btn_editar.configure(text='Lock' if editable else 'Edit')

    def create_fields(self):
        for key, label in self.CAMPOS:
            f = ctk.CTkFrame(self)
            f.pack(fill='x', pady=2, padx=12)
            ctk.CTkLabel(f, text=label, width=260, anchor='w').pack(side='left')

            if key == 'excel_modelo':
                btn = ctk.CTkButton(f, text='Customize Report...', width=200, command=self.on_customize_report)
                btn.pack(side='left')
                self._field_buttons[key] = btn
                continue

            entry = ctk.CTkEntry(f, width=360, show='*' if 'pass' in key else None)
            entry.insert(0, self.settings.get(key))
            entry.pack(side='left')
            self.entradas[key] = entry

            # File/folder selection buttons
            if key in ('folder_tmp', 'folder_a', 'folder_b', 'folder_outros'):
                btn = ctk.CTkButton(f, text='Choose Folder...', width=140, command=lambda e=entry: self.on_browse_folder(e))
                btn.pack(side='left', padx=(8, 0))
                self._field_buttons[key] = btn

    def _build_report_fields_selector(self):
        # Section for checkbox selection and order definition
        sec = ctk.CTkFrame(self)
        sec.pack(fill='x', pady=(12, 6), padx=12)
        ctk.CTkLabel(sec, text='Report Fields', font=("Segoe UI", 14, "bold")).pack(anchor='w')
        ctk.CTkLabel(sec, text='Select fields (check boxes) and define order by typing below.').pack(anchor='w', pady=(2,6))

        # Catalog of available fields
        self._report_catalog = [
            ("emissor", "Supplier"),
            ("nf", "Invoice Number"),
            ("nat_op", "Operation Type"),
            ("valor", "Total Value"),
            ("data_emissao", "Issue Date"),
            ("cnpj_emit", "Supplier Tax ID"),
            ("chave_acesso", "Access Key"),
            ("cfop_first", "CFOP (1st item)"),
            ("dest", "Recipient"),
            ("cnpj_dest", "Recipient Tax ID"),
        ]
        current = [s.strip() for s in (self.settings.get('report_fields') or '').split(',') if s.strip()]
        if not current:
            current = [c[0] for c in self._report_catalog[:5]]

        grid = ctk.CTkFrame(sec)
        grid.pack(fill='x', padx=2, pady=(0, 6))
        self._report_vars = {}
        self._report_checkboxes = []
        for i, (key, label) in enumerate(self._report_catalog):
            var = ctk.BooleanVar(value=key in current)
            cb = ctk.CTkCheckBox(grid, text=label, variable=var)
            cb.grid(row=i//2, column=i%2, sticky='w', padx=6, pady=4)
            self._report_vars[key] = var
            self._report_checkboxes.append(cb)

        order_frame = ctk.CTkFrame(sec)
        order_frame.pack(fill='x', padx=2, pady=(6,0))
        ctk.CTkLabel(order_frame, text='Column Order (IDs separated by comma):').pack(anchor='w')
        self.report_order_entry = ctk.CTkEntry(order_frame)
        self.report_order_entry.insert(0, ','.join(current))
        self.report_order_entry.pack(fill='x', pady=(2, 0))
        # Register entry for state control and saving
        self.entradas['report_fields'] = self.report_order_entry



    def on_browse_folder(self, entry):
        if not self._editable:
            return
        folder = filedialog.askdirectory(title='Select Folder')
        if folder:
            entry.delete(0, 'end')
            entry.insert(0, folder)

    def on_toggle_edit(self):
        self.set_editable(not self._editable)

    def on_customize_report(self):
        if not self._editable:
            return
        # Keep reference and open as focused modal
        self._report_dialog = ReportFieldsDialog(self, self.settings, self.status_var)
        try:
            self._report_dialog.transient(self.winfo_toplevel())
            self._report_dialog.grab_set()
            self._report_dialog.focus_set()
            self._report_dialog.lift()
        except Exception:
            pass

    def on_salvar(self):
        for key in self.entradas:
            valor = self.entradas[key].get()
            self.settings.set(key, valor)
        self.settings.save()
        # Update snapshot for future restorations
        self._loaded_defaults = dict(self.settings.data)
        self.status_var.set("Configuration saved successfully.")
        # Lock after saving
        self.set_editable(False)

    def on_restore_defaults(self):
        if not messagebox.askyesno("Confirm Restoration", "Do you want to restore settings to those loaded in this session?"):
            return
        # Restore to snapshot loaded on open (or after last save)
        for key, entry in self.entradas.items():
            val = self._loaded_defaults.get(key, "")
            prev_state = entry.cget("state")
            entry.configure(state='normal')
            entry.delete(0, 'end')
            entry.insert(0, val)
            entry.configure(state=prev_state)
            self.settings.set(key, val)
        self.settings.save()
        self.status_var.set("Configuration restored to current loaded settings.")
        # Keep locked after restore
        self.set_editable(False)

    def on_restore_last(self):
        data = self.settings.load_backup()
        if not data:
            messagebox.showinfo("Restoration", "No backup found.")
            return
        if not messagebox.askyesno("Confirm Restoration", "Do you want to restore to the last saved backup?"):
            return
        for key, entry in self.entradas.items():
            val = data.get(key, "")
            prev_state = entry.cget("state")
            entry.configure(state='normal')
            entry.delete(0, 'end')
            entry.insert(0, val)
            entry.configure(state=prev_state)
            self.settings.set(key, val)
        self.settings.save()
        # Update snapshot after restoration
        self._loaded_defaults = dict(self.settings.data)
        self.status_var.set("Configuration restored to last backup.")
        self.set_editable(False)

class ReportFieldsDialog(ctk.CTkToplevel):
    def __init__(self, parent, settings, status_var):
        super().__init__(parent)
        self.title('Customize Report')
        self.geometry('760x700')
        self.resizable(True, True)
        self.parent = parent
        self.settings = settings
        self.status_var = status_var
        try:
            self._build()
            self._center_on_parent()
        except Exception as e:
            # Visible fallback if something fails during construction
            msg = ctk.CTkLabel(self, text=f'Failed to load customization: {e}')
            msg.pack(fill='both', expand=True, padx=10, pady=10)

    def _catalog(self):
        return [
            ("emissor", "Supplier"),
            ("nf", "Invoice Number"),
            ("nat_op", "Operation Type"),
            ("valor", "Total Value"),
            ("data_emissao", "Issue Date"),
            ("cnpj_emit", "Supplier Tax ID"),
            ("chave_acesso", "Access Key"),
            ("cfop_first", "CFOP (1st item)"),
            ("dest", "Recipient"),
            ("cnpj_dest", "Recipient Tax ID"),
            ("serie", "Series"),
            ("modelo", "Document Model"),
            ("valor_produtos", "Products Value"),
            ("valor_desconto", "Discount Value"),
            ("uf_emit", "Supplier State"),
            ("municipio_emit", "Supplier City"),
            ("uf_dest", "Recipient State"),
            ("municipio_dest", "Recipient City"),
        ]

    def _build(self):
        top = ctk.CTkFrame(self)
        top.pack(fill='both', expand=True, padx=10, pady=10)

        ctk.CTkLabel(top, text='Select report fields and adjust the desired order:', font=("Segoe UI", 14, "bold")).pack(anchor='w', pady=(0,8))

        body = ctk.CTkFrame(top)
        body.pack(fill='both', expand=True)

        left = ctk.CTkFrame(body)
        left.pack(side='left', fill='both', expand=True, padx=(0,8))
        right = ctk.CTkFrame(body)
        right.pack(side='left', fill='both', expand=True)

        # Checkboxes
        self._vars = {}
        self._label_map = {}
        current = [s.strip() for s in (self.settings.get('report_fields') or '').split(',') if s.strip()]
        if not current:
            current = ['emissor','nf','nat_op','valor','data_emissao']

        catalog = self._catalog()
        checks_grid = ctk.CTkFrame(left)
        checks_grid.pack(fill='both', expand=True)
        cols = 3
        for i, (key, label) in enumerate(catalog):
            self._label_map[key] = label
            var = ctk.BooleanVar(value=key in current)
            cb = ctk.CTkCheckBox(checks_grid, text=label, variable=var, command=lambda k=key, v=var: self._on_toggle_field(k, v))
            cb.grid(row=i//cols, column=i%cols, sticky='w', padx=6, pady=6)
            self._vars[key] = var

        # Order list
        ctk.CTkLabel(right, text='Column Order:').pack(anchor='w', pady=(0,6))
        list_frame = ctk.CTkFrame(right)
        list_frame.pack(fill='both', expand=True)
        self.order_listbox = tk.Listbox(list_frame, selectmode=tk.SINGLE, activestyle='dotbox', exportselection=False)
        self.order_listbox.pack(side='left', fill='both', expand=True, padx=(0,6), pady=(0,6))
        sb = tk.Scrollbar(list_frame, orient='vertical', command=self.order_listbox.yview)
        sb.pack(side='left', fill='y')
        self.order_listbox.configure(yscrollcommand=sb.set)
        self.order_keys = list(current)
        self._refresh_order_listbox()

        moves = ctk.CTkFrame(right)
        moves.pack(fill='x')
        ctk.CTkButton(moves, text='Move Up', command=self._move_up).pack(side='left', padx=(0,6))
        ctk.CTkButton(moves, text='Move Down', command=self._move_down).pack(side='left')

        footer = ctk.CTkFrame(top)
        footer.pack(fill='x', pady=(10,0))
        ctk.CTkButton(footer, text='Cancel', command=self.destroy, width=120).pack(side='right')
        ctk.CTkButton(footer, text='Apply', command=self._apply, width=120).pack(side='right', padx=(0,8))

        self.update_idletasks()

    def _apply(self):
        final_order = []
        for i in range(self.order_listbox.size()):
            label = self.order_listbox.get(i)
            key = next((k for k, lbl in self._label_map.items() if lbl == label), None)
            if key and self._vars.get(key).get():
                final_order.append(key)
        for k, var in self._vars.items():
            if var.get() and k not in final_order:
                final_order.append(k)
        self.settings.set('report_fields', ','.join(final_order))
        self.settings.save()
        if self.status_var is not None:
            self.status_var.set('Report fields updated.')
        self.destroy()

    def _on_toggle_field(self, key, var):
        if var.get():
            if key not in self.order_keys:
                self.order_keys.append(key)
        else:
            if key in self.order_keys:
                self.order_keys.remove(key)
        self._refresh_order_listbox()

    def _refresh_order_listbox(self):
        self.order_listbox.delete(0, tk.END)
        for k in self.order_keys:
            self.order_listbox.insert(tk.END, self._label_map.get(k, k))

    def _move_up(self):
        sel = self.order_listbox.curselection()
        if not sel:
            return
        i = sel[0]
        if i == 0:
            return
        self.order_keys[i-1], self.order_keys[i] = self.order_keys[i], self.order_keys[i-1]
        self._refresh_order_listbox()
        self.order_listbox.selection_set(i-1)

    def _move_down(self):
        sel = self.order_listbox.curselection()
        if not sel:
            return
        i = sel[0]
        if i >= len(self.order_keys) - 1:
            return
        self.order_keys[i+1], self.order_keys[i] = self.order_keys[i], self.order_keys[i+1]
        self._refresh_order_listbox()
        self.order_listbox.selection_set(i+1)

    def _center_on_parent(self):
        try:
            self.update_idletasks()
            px = self.parent.winfo_rootx()
            py = self.parent.winfo_rooty()
            pw = self.parent.winfo_width()
            ph = self.parent.winfo_height()
            sw = self.winfo_width()
            sh = self.winfo_height()
            x = px + (pw - sw)//2
            y = py + (ph - sh)//2
            self.geometry(f"{sw}x{sh}+{max(x,0)}+{max(y,0)}")
        except Exception:
            pass
