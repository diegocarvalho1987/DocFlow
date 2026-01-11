import customtkinter as ctk
import re
from .config_view import ConfigView
from .components.toolbar import Toolbar
from .components.log_panel import LogPanel
from .help_view import HelpView
from .remetentes_view import RemetentesView

class MainView(ctk.CTkFrame):
    def __init__(self, master, controller, settings):
        super().__init__(master)
        self.controller = controller
        self.settings = settings
        self.log_panel = None
        self.status_var = ctk.StringVar(value='Waiting...')
        self.create_widgets()
        self.update_status()
        self._reset_summary()
        self.poll_logs()

    def create_widgets(self):
        self.toolbar = Toolbar(self, self.controller)
        self.toolbar.pack(fill='x', padx=6, pady=(8, 4))
        
        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(fill='both', expand=True, padx=6, pady=4)

        self.process_tab = self.tabs.add('Process')
        ctk.CTkLabel(self.process_tab, text='Extra Parameter (optional):').pack(anchor='w', pady=(16,0))
        self.input_param = ctk.CTkEntry(self.process_tab, width=220)
        self.input_param.pack(anchor='w', pady=(0,12))
        self.btn_exec = ctk.CTkButton(self.process_tab, text="Execute", command=self.on_exec)
        self.btn_exec.pack(side='left', padx=(0,10), pady=10)
        self.btn_stop = ctk.CTkButton(self.process_tab, text="Stop", command=self.on_stop)
        self.btn_stop.pack(side='left', pady=10)
        ctk.CTkLabel(self.process_tab, textvariable=self.status_var).pack(anchor='w', pady=(10,6))

        # Processing Stages section
        stages_frame = ctk.CTkFrame(self.process_tab)
        stages_frame.pack(fill='x', pady=(0,8), padx=2)
        
        ctk.CTkLabel(stages_frame, text='Processing Stages:', font=('Segoe UI', 12, 'bold')).pack(anchor='w', padx=10, pady=(8,4))
        
        self.stages_container = ctk.CTkFrame(stages_frame)
        self.stages_container.pack(fill='x', padx=10, pady=(0,8))
        
        # Variables for stages
        self.stage_vars = {
            'stage0': ctk.StringVar(value='⏸ Validating and finding folders'),
            'stage1': ctk.StringVar(value='⏸ Connecting to email'),
            'stage2': ctk.StringVar(value='⏸ Searching emails'),
            'stage3': ctk.StringVar(value='⏸ Filtering emails'),
            'stage4': ctk.StringVar(value='⏸ Processing attachments'),
            'stage5': ctk.StringVar(value='⏸ Moving inconsistencies')
        }
        
        self.stage_labels = {}
        for i, (key, var) in enumerate(self.stage_vars.items()):
            label = ctk.CTkLabel(self.stages_container, textvariable=var, anchor='w')
            label.pack(fill='x', padx=8, pady=2)
            self.stage_labels[key] = label

        # Compact summary: counters and saved invoices
        counters = ctk.CTkFrame(self.process_tab)
        counters.pack(fill='x', pady=(0,6))
        self.var_count_scanned = ctk.StringVar(value='0')
        self.var_count_selected = ctk.StringVar(value='0')
        self.var_count_xml = ctk.StringVar(value='0')
        ctk.CTkLabel(counters, text='Emails Checked:').pack(side='left', padx=(0,4))
        ctk.CTkLabel(counters, textvariable=self.var_count_scanned).pack(side='left', padx=(0,12))
        ctk.CTkLabel(counters, text='Selected:').pack(side='left', padx=(0,4))
        ctk.CTkLabel(counters, textvariable=self.var_count_selected).pack(side='left', padx=(0,12))
        ctk.CTkLabel(counters, text='XMLs Saved:').pack(side='left', padx=(0,4))
        ctk.CTkLabel(counters, textvariable=self.var_count_xml).pack(side='left')

        self.summary_box = ctk.CTkTextbox(self.process_tab, height=220)
        self.summary_box.pack(fill='both', expand=True, padx=2, pady=(0,8))
        self.summary_box.configure(state='disabled')

        self.config_tab = self.tabs.add('Settings')
        self.config_view = ConfigView(self.config_tab, self.settings, self.status_var)
        self.config_view.pack(fill='both', expand=True)

        # Tab order: Process, Settings, Senders, Logs, Help
        self.remetentes_tab = self.tabs.add('Senders')
        self.remetentes_view = RemetentesView(self.remetentes_tab, self.settings, self.status_var)
        self.remetentes_view.pack(fill='both', expand=True)

        self.logs_tab = self.tabs.add('Logs')
        self.log_panel = LogPanel(self.logs_tab)
        self.log_panel.pack(fill='both', expand=True)

        self.help_tab = self.tabs.add('Help')
        self.help_view = HelpView(self.help_tab)
        self.help_view.pack(fill='both', expand=True)

    def on_exec(self):
        param = self.input_param.get()
        self.status_var.set('Processing...')
        self.controller.start_job(param)
        self.btn_exec.configure(state='disabled')
        self.btn_stop.configure(state='normal')

    def on_stop(self):
        self.status_var.set('Stopping...')
        self.controller.stop_job()
        self.btn_stop.configure(state='disabled')
        self.btn_exec.configure(state='normal')

    def update_status(self):
        # Pode ser extendido para status do core
        pass

    def _reset_summary(self):
        self.count_scanned = 0
        self.count_selected = 0
        self.count_xml = 0
        self.var_count_scanned.set('0')
        self.var_count_selected.set('0')
        self.var_count_xml.set('0')
        
        # Reset stages
        for key in self.stage_vars:
            self.stage_vars[key].set(f'⏸ {self._get_stage_name(key)}')
        
        self._summary_set_text('Waiting for processing...\n')
    
    def _get_stage_name(self, key):
        """Return readable stage name"""
        names = {
            'stage0': 'Validating and finding folders',
            'stage1': 'Connecting to email',
            'stage2': 'Searching emails',
            'stage3': 'Filtering emails',
            'stage4': 'Processing attachments',
            'stage5': 'Moving inconsistencies'
        }
        return names.get(key, key)
    
    def _update_stage(self, stage_key, status='progress', info=''):
        """Update status of a stage"""
        if stage_key not in self.stage_vars:
            return
        
        stage_name = self._get_stage_name(stage_key)
        
        if status == 'completed':
            self.stage_vars[stage_key].set(f'✓ {stage_name}' + (f' ({info})' if info else ''))
        elif status == 'progress':
            self.stage_vars[stage_key].set(f'⏳ {stage_name}' + (f' ({info})' if info else '...'))
        elif status == 'error':
            self.stage_vars[stage_key].set(f'❌ {stage_name}' + (f' ({info})' if info else ' - Error'))
        else:
            self.stage_vars[stage_key].set(f'⏸ {stage_name}')

    def _summary_set_text(self, text: str):
        self.summary_box.configure(state='normal')
        self.summary_box.delete('1.0', 'end')
        self.summary_box.insert('end', text)
        self.summary_box.configure(state='disabled')

    def _summary_append(self, text: str):
        self.summary_box.configure(state='normal')
        self.summary_box.insert('end', text + '\n')
        self.summary_box.see('end')
        self.summary_box.configure(state='disabled')

    def _process_summary_line(self, linha: str):
        # Reset at start of each execution
        if '==== PROCESSING START ====' in linha:
            self._reset_summary()
            self.status_var.set('Processing...')
            return
        if '==== PROCESSING END ====' in linha:
            self.status_var.set('Waiting...')
            # Mark all stages as completed
            for key in self.stage_vars:
                if '⏳' in self.stage_vars[key].get():
                    self._update_stage(key, 'completed')
            return
        
        # Detect stages
        if '==== STAGE 0: VALIDATING AND FINDING FOLDERS ====' in linha:
            self._update_stage('stage0', 'progress', 'Validating...')
        elif 'CompanyA folder found and valid' in linha or 'CompanyB folder found and valid' in linha:
            self._update_stage('stage0', 'progress', 'Finding folders...')
        elif 'CompanyA path valid:' in linha or 'CompanyB path valid:' in linha:
            self._update_stage('stage0', 'progress', 'Validating folders...')
        elif '==== STAGE 0 COMPLETED: FOLDERS VALIDATED ====' in linha:
            self._update_stage('stage0', 'completed', 'Folders validated')
        elif 'Fallback folder available' in linha:
            # If not yet marked as complete, update status
            if '⏳' in self.stage_vars['stage0'].get():
                self._update_stage('stage0', 'progress', 'Finalizing...')
        elif '==== STAGE 1: CONNECTING TO EMAIL ====' in linha:
            # If stage0 not yet marked as complete, mark now
            if '⏳' in self.stage_vars['stage0'].get() or '⏸' in self.stage_vars['stage0'].get():
                self._update_stage('stage0', 'completed', 'Folders validated')
            self._update_stage('stage1', 'progress')
        elif 'IMAP connection established' in linha:
            self._update_stage('stage1', 'completed', 'Connected')
        elif '==== STAGE 2: SEARCHING EMAILS ====' in linha:
            self._update_stage('stage2', 'progress')
        elif '==== STAGE 3: FILTERING EMAILS ====' in linha:
            self._update_stage('stage2', 'completed')
            self._update_stage('stage3', 'progress')
        elif 'email(s) found and accepted' in linha:
            m = re.search(r'(\d+) email\(s\) found', linha)
            if m:
                count = m.group(1)
                self._update_stage('stage3', 'completed', f'{count} emails')
        elif '==== STAGE 4: PROCESSING ATTACHMENTS ====' in linha:
            self._update_stage('stage4', 'progress')
        elif 'STAGE 4: Processing email' in linha:
            m = re.search(r'Processing email (\d+)/(\d+)', linha)
            if m:
                self._update_stage('stage4', 'progress', f'{m.group(1)}/{m.group(2)}')
        elif '==== STAGE 5: MOVING INCONSISTENCIES ====' in linha:
            self._update_stage('stage5', 'progress')
        elif 'Inconsistency file movement completed' in linha:
            self._update_stage('stage5', 'completed')

        # Count checked emails
        if 'DEBUG: ID ' in linha and '| From:' in linha:
            self.count_scanned += 1
            self.var_count_scanned.set(str(self.count_scanned))
            return

        # Accepted IDs
        if 'DEBUG: Accepted IDs = ' in linha:
            # Count number of IDs in the list
            m = re.search(r"Accepted IDs = \[(.*?)\]", linha)
            if m:
                content = m.group(1)
                # Count occurrences as proxy for IDs
                ids = [x for x in content.split(',') if x.strip()]
                self.count_selected = len(ids)
                self.var_count_selected.set(str(self.count_selected))
            return

        # Processed XML
        if "processed and moved to" in linha and "XML '" in linha:
            self.count_xml += 1
            self.var_count_xml.set(str(self.count_xml))
            # Extract 'Invoice - Supplier'
            m = re.search(r"XML '([^']+)' processed and moved to (.*)$", linha)
            if m:
                nf_emissor = m.group(1)
                destino = m.group(2)
                self._summary_append(f"Saved: {nf_emissor} → {destino}")
            else:
                self._summary_append(linha)
            return

    def poll_logs(self):
        logs = self.controller.consume_logs()
        for linha in logs:
            # Compact summary in Process tab
            self._process_summary_line(linha)
            if self.log_panel:
                self.log_panel.append(linha)
        self.after(800, self.poll_logs)
