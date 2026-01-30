"""Main UI application."""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageTk
from ..config import AppConfig, GeneratorConfig, CampaignConfig, OutputConfig, DbConfig, FileConfig
from ..engine import CallGeneratorEngine
from ..logging_utils import LogQueue
from ..sinks.db_sink import test_connection, build_sqlalchemy_url, build_url_from_odbc
from ..sinks.file_sink import FileSink


class CallGeneratorApp:
    """Main application window."""
    
    def __init__(self, root: tk.Tk):
        """Initialize the application.

        Args:
            root: Tkinter root window
        """
        self.root = root
        self.root.title("Call Generator")
        self.root.geometry("750x550")

        # Application state
        self.config = AppConfig()
        self.log_queue = LogQueue()
        self.engine = CallGeneratorEngine(self.config, self.log_queue)

        # Apply modern styling
        self._apply_modern_style()

        # Build UI
        self._build_ui()

        # Start UI update loop
        self._update_ui()

    def _apply_modern_style(self):
        """Apply modern dark mode styling to the UI."""
        style = ttk.Style()

        # Use clam theme as base for dark mode
        style.theme_use('clam')

        # Dark mode color scheme
        bg_dark = '#1e1e1e'          # Main background
        bg_darker = '#252526'        # Darker background for frames
        bg_input = '#3c3c3c'         # Input fields
        fg_color = '#e0e0e0'         # Text color
        accent_color = '#0078d4'     # Blue accent
        success_color = '#0d7a4f'    # Deep rich green for START button
        error_color = '#c23b22'      # Deep rich red for STOP button
        border_color = '#3f3f46'     # Border color
        button_text = '#000000'      # Black text for buttons

        # Configure styles
        style.configure('TFrame', background=bg_dark)
        style.configure('TLabel', background=bg_dark, foreground=fg_color, font=('Segoe UI', 9))
        style.configure('TButton',
                       background=bg_input,
                       foreground=fg_color,
                       bordercolor=border_color,
                       font=('Segoe UI', 9),
                       padding=4)
        style.map('TButton',
                 background=[('active', accent_color), ('pressed', accent_color)])

        style.configure('TLabelframe',
                       background=bg_dark,
                       foreground=fg_color,
                       bordercolor=border_color,
                       font=('Segoe UI', 9, 'bold'))
        style.configure('TLabelframe.Label',
                       background=bg_dark,
                       foreground=fg_color,
                       font=('Segoe UI', 9, 'bold'))

        style.configure('TNotebook',
                       background=bg_dark,
                       bordercolor=border_color,
                       padding=0)
        style.configure('TNotebook.Tab',
                       background=bg_darker,
                       foreground=fg_color,
                       bordercolor=border_color,
                       font=('Segoe UI', 9),
                       padding=[12, 4])
        style.map('TNotebook.Tab',
                 background=[('selected', bg_dark)],
                 foreground=[('selected', fg_color)])

        style.configure('TEntry',
                       fieldbackground=bg_input,
                       foreground=fg_color,
                       bordercolor=border_color,
                       insertcolor=fg_color)

        style.configure('TCombobox',
                       fieldbackground=bg_input,
                       background=bg_input,
                       foreground=fg_color,
                       bordercolor=border_color,
                       arrowcolor=fg_color,
                       insertcolor=fg_color)
        style.map('TCombobox',
                 fieldbackground=[('readonly', bg_input)],
                 selectbackground=[('readonly', bg_input)])

        style.configure('TCheckbutton',
                       background=bg_dark,
                       foreground=fg_color,
                       font=('Segoe UI', 9))
        style.map('TCheckbutton',
                 background=[('active', bg_dark)])

        style.configure('TRadiobutton',
                       background=bg_dark,
                       foreground=fg_color,
                       font=('Segoe UI', 9))
        style.map('TRadiobutton',
                 background=[('active', bg_dark)])

        style.configure('Horizontal.TProgressbar',
                       background=accent_color,
                       troughcolor=bg_input,
                       bordercolor=border_color)

        # Custom button styles with black text
        style.configure('Start.TButton',
                       font=('Segoe UI', 9, 'bold'),
                       background=success_color,
                       foreground=button_text)
        style.map('Start.TButton',
                 background=[('active', '#0a5c3a'), ('pressed', '#085030')],
                 foreground=[('active', button_text), ('pressed', button_text)])

        style.configure('Stop.TButton',
                       font=('Segoe UI', 9, 'bold'),
                       background=error_color,
                       foreground=button_text)
        style.map('Stop.TButton',
                 background=[('active', '#9a2f1a'), ('pressed', '#7a2515')],
                 foreground=[('active', button_text), ('pressed', button_text)])

        # Store colors for later use
        self.colors = {
            'bg_dark': bg_dark,
            'bg_darker': bg_darker,
            'bg_input': bg_input,
            'fg_color': fg_color,
            'accent': accent_color,
            'success': success_color,
            'error': error_color,
            'border': border_color,
            'button_text': button_text
        }

        self.root.configure(bg=bg_dark)

    def _add_logo(self):
        """Add logo to the top of the window."""
        try:
            # Get the path to the logo
            logo_path = Path(__file__).parent.parent.parent / 'images' / 'CADalytix_Call_Generator.png'

            if logo_path.exists():
                # Load and resize the logo
                logo_image = Image.open(logo_path)

                # Resize to fit nicely (max height 60px)
                aspect_ratio = logo_image.width / logo_image.height
                new_height = 50
                new_width = int(new_height * aspect_ratio)
                logo_image = logo_image.resize((new_width, new_height), Image.Resampling.LANCZOS)

                # Convert to PhotoImage
                self.logo_photo = ImageTk.PhotoImage(logo_image)

                # Create frame for logo
                logo_frame = ttk.Frame(self.root)
                logo_frame.pack(fill=tk.X, padx=3, pady=(3, 0))

                # Add logo label
                logo_label = ttk.Label(logo_frame, image=self.logo_photo)
                logo_label.pack(pady=5)
        except Exception as e:
            # If logo fails to load, just continue without it
            print(f"Could not load logo: {e}")

    def _build_ui(self):
        """Build the user interface."""
        # Add logo at the top
        self._add_logo()

        # Create notebook (tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)
        
        # Create tabs
        self.run_tab = ttk.Frame(self.notebook)
        self.mode_tab = ttk.Frame(self.notebook)
        self.output_tab = ttk.Frame(self.notebook)

        self.notebook.add(self.run_tab, text="Run")
        self.notebook.add(self.mode_tab, text="Mode & Knobs")
        self.notebook.add(self.output_tab, text="Output")

        # Build each tab
        self._build_run_tab()
        self._build_mode_tab()
        self._build_output_tab()
        
        # Menu bar
        self._build_menu()
    
    def _build_menu(self):
        """Build menu bar."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Save Config...", command=self._save_config)
        file_menu.add_command(label="Load Config...", command=self._load_config)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
    
    def _build_run_tab(self):
        """Build the Run tab."""
        # Control frame
        control_frame = ttk.LabelFrame(self.run_tab, text="Control", padding=6)
        control_frame.pack(fill=tk.X, padx=3, pady=3)

        # Start/Stop buttons
        btn_frame = ttk.Frame(control_frame)
        btn_frame.pack(fill=tk.X)

        self.start_btn = ttk.Button(btn_frame, text="START", command=self._start_engine, style='Start.TButton')
        self.start_btn.pack(side=tk.LEFT, padx=3)

        self.stop_btn = ttk.Button(btn_frame, text="STOP", command=self._stop_engine, state=tk.DISABLED, style='Stop.TButton')
        self.stop_btn.pack(side=tk.LEFT, padx=3)

        self.status_label = ttk.Label(btn_frame, text="Status: Stopped", foreground=self.colors['error'], font=('Segoe UI', 9, 'bold'))
        self.status_label.pack(side=tk.LEFT, padx=12)

        # Stats frame
        stats_frame = ttk.LabelFrame(self.run_tab, text="Statistics", padding=6)
        stats_frame.pack(fill=tk.X, padx=3, pady=3)

        self.stats_labels = {}
        for i, (key, label) in enumerate([
            ('generated', 'Generated:'),
            ('written', 'Written:'),
            ('errors', 'Errors:'),
            ('last_error', 'Last Error:')
        ]):
            ttk.Label(stats_frame, text=label).grid(row=i, column=0, sticky=tk.W, padx=3, pady=1)
            self.stats_labels[key] = ttk.Label(stats_frame, text="0")
            self.stats_labels[key].grid(row=i, column=1, sticky=tk.W, padx=3, pady=1)

        # Progress bar (for campaign mode)
        ttk.Label(stats_frame, text="Progress:").grid(row=4, column=0, sticky=tk.W, padx=3, pady=1)
        self.progress_bar = ttk.Progressbar(stats_frame, mode='determinate', length=250)
        self.progress_bar.grid(row=4, column=1, sticky=tk.W, padx=3, pady=1)

        # Log frame
        log_frame = ttk.LabelFrame(self.run_tab, text="Log", padding=6)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)

        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            height=10,
            state=tk.DISABLED,
            font=('Consolas', 8),
            bg=self.colors['bg_input'],
            fg=self.colors['fg_color'],
            insertbackground=self.colors['fg_color']
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)
    
    def _build_mode_tab(self):
        """Build the Mode & Knobs tab."""
        # Mode selection
        mode_frame = ttk.LabelFrame(self.mode_tab, text="Generation Mode", padding=6)
        mode_frame.pack(fill=tk.X, padx=3, pady=3)

        self.mode_var = tk.StringVar(value="Continuous")
        ttk.Radiobutton(mode_frame, text="Continuous", variable=self.mode_var,
                       value="Continuous", command=self._on_mode_change).pack(anchor=tk.W, pady=1)
        ttk.Radiobutton(mode_frame, text="Campaign", variable=self.mode_var,
                       value="Campaign", command=self._on_mode_change).pack(anchor=tk.W, pady=1)

        # General settings
        general_frame = ttk.LabelFrame(self.mode_tab, text="General Settings", padding=6)
        general_frame.pack(fill=tk.X, padx=3, pady=3)
        
        ttk.Label(general_frame, text="Seed:").grid(row=0, column=0, sticky=tk.W, padx=3, pady=1)
        self.seed_var = tk.StringVar(value="")
        ttk.Entry(general_frame, textvariable=self.seed_var, width=15).grid(row=0, column=1, sticky=tk.W, padx=3, pady=1)

        self.randomize_seed_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(general_frame, text="Randomize seed each start",
                       variable=self.randomize_seed_var).grid(row=0, column=2, sticky=tk.W, padx=3, pady=1)

        ttk.Label(general_frame, text="Batch Size:").grid(row=1, column=0, sticky=tk.W, padx=3, pady=1)
        self.batch_size_var = tk.StringVar(value="100")
        ttk.Entry(general_frame, textvariable=self.batch_size_var, width=15).grid(row=1, column=1, sticky=tk.W, padx=3, pady=1)

        self.dry_run_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(general_frame, text="Dry Run (no writes)",
                       variable=self.dry_run_var).grid(row=1, column=2, sticky=tk.W, padx=3, pady=1)

        # Continuous mode settings
        self.continuous_frame = ttk.LabelFrame(self.mode_tab, text="Continuous Mode Settings", padding=6)
        self.continuous_frame.pack(fill=tk.X, padx=3, pady=3)
        
        ttk.Label(self.continuous_frame, text="Rate (calls/sec):").grid(row=0, column=0, sticky=tk.W, padx=3, pady=1)
        self.rate_var = tk.StringVar(value="0.5")
        ttk.Entry(self.continuous_frame, textvariable=self.rate_var, width=15).grid(row=0, column=1, sticky=tk.W, padx=3, pady=1)

        self.sporadic_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(self.continuous_frame, text="Enable sporadic bursts/lulls",
                       variable=self.sporadic_var, command=self._on_sporadic_change).grid(row=1, column=0, columnspan=2, sticky=tk.W, padx=3, pady=1)

        # Sporadic settings (initially disabled)
        self.sporadic_settings_frame = ttk.Frame(self.continuous_frame)
        self.sporadic_settings_frame.grid(row=2, column=0, columnspan=3, sticky=tk.W, padx=15, pady=2)

        ttk.Label(self.sporadic_settings_frame, text="Burst chance:").grid(row=0, column=0, sticky=tk.W, padx=3, pady=1)
        self.burst_chance_var = tk.StringVar(value="0.1")
        ttk.Entry(self.sporadic_settings_frame, textvariable=self.burst_chance_var, width=10).grid(row=0, column=1, sticky=tk.W, padx=3, pady=1)

        ttk.Label(self.sporadic_settings_frame, text="Burst calls (min-max):").grid(row=0, column=2, sticky=tk.W, padx=3, pady=1)
        self.burst_min_var = tk.StringVar(value="3")
        ttk.Entry(self.sporadic_settings_frame, textvariable=self.burst_min_var, width=5).grid(row=0, column=3, sticky=tk.W, padx=2, pady=1)
        self.burst_max_var = tk.StringVar(value="10")
        ttk.Entry(self.sporadic_settings_frame, textvariable=self.burst_max_var, width=5).grid(row=0, column=4, sticky=tk.W, padx=2, pady=1)

        ttk.Label(self.sporadic_settings_frame, text="Lull chance:").grid(row=1, column=0, sticky=tk.W, padx=3, pady=1)
        self.lull_chance_var = tk.StringVar(value="0.1")
        ttk.Entry(self.sporadic_settings_frame, textvariable=self.lull_chance_var, width=10).grid(row=1, column=1, sticky=tk.W, padx=3, pady=1)

        ttk.Label(self.sporadic_settings_frame, text="Lull seconds (min-max):").grid(row=1, column=2, sticky=tk.W, padx=3, pady=1)
        self.lull_min_var = tk.StringVar(value="30")
        ttk.Entry(self.sporadic_settings_frame, textvariable=self.lull_min_var, width=5).grid(row=1, column=3, sticky=tk.W, padx=2, pady=1)
        self.lull_max_var = tk.StringVar(value="120")
        ttk.Entry(self.sporadic_settings_frame, textvariable=self.lull_max_var, width=5).grid(row=1, column=4, sticky=tk.W, padx=2, pady=1)

        self._on_sporadic_change()

        # Campaign mode settings
        self.campaign_frame = ttk.LabelFrame(self.mode_tab, text="Campaign Mode Settings", padding=6)
        self.campaign_frame.pack(fill=tk.X, padx=3, pady=3)

        ttk.Label(self.campaign_frame, text="Total Calls:").grid(row=0, column=0, sticky=tk.W, padx=3, pady=1)
        self.campaign_calls_var = tk.StringVar(value="100")
        ttk.Entry(self.campaign_frame, textvariable=self.campaign_calls_var, width=15).grid(row=0, column=1, sticky=tk.W, padx=3, pady=1)

        ttk.Label(self.campaign_frame, text="Timeframe (sec):").grid(row=1, column=0, sticky=tk.W, padx=3, pady=1)
        self.campaign_timeframe_var = tk.StringVar(value="3600")
        ttk.Entry(self.campaign_frame, textvariable=self.campaign_timeframe_var, width=15).grid(row=1, column=1, sticky=tk.W, padx=3, pady=1)

        ttk.Label(self.campaign_frame, text="Pace:").grid(row=2, column=0, sticky=tk.W, padx=3, pady=1)
        self.campaign_pace_var = tk.StringVar(value="FAST")
        pace_combo = ttk.Combobox(self.campaign_frame, textvariable=self.campaign_pace_var,
                                  values=["FAST", "REAL_TIME"], state="readonly", width=12)
        pace_combo.grid(row=2, column=1, sticky=tk.W, padx=3, pady=1)

        ttk.Label(self.campaign_frame, text="Arrival Model:").grid(row=3, column=0, sticky=tk.W, padx=3, pady=1)
        self.campaign_arrival_var = tk.StringVar(value="Poisson")
        arrival_combo = ttk.Combobox(self.campaign_frame, textvariable=self.campaign_arrival_var,
                                     values=["Poisson", "Uniform"], state="readonly", width=12)
        arrival_combo.grid(row=3, column=1, sticky=tk.W, padx=3, pady=1)

        ttk.Label(self.campaign_frame, text="Start Time (ISO, optional):").grid(row=4, column=0, sticky=tk.W, padx=3, pady=1)
        self.campaign_start_var = tk.StringVar(value="")
        ttk.Entry(self.campaign_frame, textvariable=self.campaign_start_var, width=30).grid(row=4, column=1, sticky=tk.W, padx=3, pady=1)

        self._on_mode_change()

    def _build_output_tab(self):
        """Build the Output tab (combines Database and Files)."""
        # ===== DATABASE SECTION =====
        db_section = ttk.LabelFrame(self.output_tab, text="Database Output", padding=6)
        db_section.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)

        # Enable checkbox
        self.db_enabled_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(db_section, text="Output to Database",
                       variable=self.db_enabled_var).pack(anchor=tk.W, padx=6, pady=3)

        self.db_create_table_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(db_section, text="Create table if missing",
                       variable=self.db_create_table_var).pack(anchor=tk.W, padx=6, pady=3)

        # Connection profile
        profile_frame = ttk.LabelFrame(db_section, text="Connection Profile", padding=6)
        profile_frame.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)

        # Dialect selection
        ttk.Label(profile_frame, text="Dialect:").grid(row=0, column=0, sticky=tk.W, padx=3, pady=1)
        self.db_dialect_var = tk.StringVar(value="postgresql")
        dialect_combo = ttk.Combobox(profile_frame, textvariable=self.db_dialect_var,
                                     values=["postgresql", "mssql", "mysql", "sqlite", "custom-url"],
                                     state="readonly", width=15)
        dialect_combo.grid(row=0, column=1, sticky=tk.W, padx=3, pady=1)

        # SQLAlchemy URL (preferred)
        ttk.Label(profile_frame, text="SQLAlchemy URL:").grid(row=1, column=0, sticky=tk.W, padx=3, pady=1)
        self.db_url_var = tk.StringVar(value="")
        ttk.Entry(profile_frame, textvariable=self.db_url_var, width=60).grid(row=1, column=1, columnspan=3, sticky=tk.W, padx=3, pady=1)

        # ODBC connection string
        ttk.Label(profile_frame, text="ODBC String:").grid(row=2, column=0, sticky=tk.W, padx=3, pady=1)
        self.db_odbc_var = tk.StringVar(value="")
        ttk.Entry(profile_frame, textvariable=self.db_odbc_var, width=60).grid(row=2, column=1, columnspan=3, sticky=tk.W, padx=3, pady=1)

        ttk.Button(profile_frame, text="Build URL from ODBC",
                  command=self._build_url_from_odbc).grid(row=2, column=4, sticky=tk.W, padx=3, pady=1)

        # Separator
        ttk.Separator(profile_frame, orient=tk.HORIZONTAL).grid(row=3, column=0, columnspan=5, sticky=tk.EW, pady=5)

        # Connection parameters
        ttk.Label(profile_frame, text="Host:").grid(row=4, column=0, sticky=tk.W, padx=3, pady=1)
        self.db_host_var = tk.StringVar(value="localhost")
        ttk.Entry(profile_frame, textvariable=self.db_host_var, width=20).grid(row=4, column=1, sticky=tk.W, padx=3, pady=1)

        ttk.Label(profile_frame, text="Port:").grid(row=4, column=2, sticky=tk.W, padx=3, pady=1)
        self.db_port_var = tk.StringVar(value="")
        ttk.Entry(profile_frame, textvariable=self.db_port_var, width=10).grid(row=4, column=3, sticky=tk.W, padx=3, pady=1)

        ttk.Label(profile_frame, text="Username:").grid(row=5, column=0, sticky=tk.W, padx=3, pady=1)
        self.db_username_var = tk.StringVar(value="")
        ttk.Entry(profile_frame, textvariable=self.db_username_var, width=20).grid(row=5, column=1, sticky=tk.W, padx=3, pady=1)

        ttk.Label(profile_frame, text="Password:").grid(row=5, column=2, sticky=tk.W, padx=3, pady=1)
        self.db_password_var = tk.StringVar(value="")
        ttk.Entry(profile_frame, textvariable=self.db_password_var, width=20, show="*").grid(row=5, column=3, sticky=tk.W, padx=3, pady=1)

        ttk.Label(profile_frame, text="Database:").grid(row=6, column=0, sticky=tk.W, padx=3, pady=1)
        self.db_database_var = tk.StringVar(value="")
        ttk.Entry(profile_frame, textvariable=self.db_database_var, width=20).grid(row=6, column=1, sticky=tk.W, padx=3, pady=1)

        ttk.Button(profile_frame, text="Build URL from Params",
                  command=self._build_url_from_params).grid(row=6, column=3, sticky=tk.W, padx=3, pady=1)

        # Table name
        ttk.Label(profile_frame, text="Table Name:").grid(row=7, column=0, sticky=tk.W, padx=3, pady=1)
        self.db_table_var = tk.StringVar(value="staging_calls")
        ttk.Entry(profile_frame, textvariable=self.db_table_var, width=30).grid(row=7, column=1, sticky=tk.W, padx=3, pady=1)

        # Test connection
        test_frame = ttk.Frame(profile_frame)
        test_frame.grid(row=8, column=0, columnspan=5, sticky=tk.W, padx=3, pady=5)

        ttk.Button(test_frame, text="Test Connection", command=self._test_connection).pack(side=tk.LEFT, padx=3)
        self.db_test_label = ttk.Label(test_frame, text="")
        self.db_test_label.pack(side=tk.LEFT, padx=6)

        # ===== FILES SECTION =====
        files_section = ttk.LabelFrame(self.output_tab, text="File Output", padding=6)
        files_section.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)

        # Enable checkbox
        self.files_enabled_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(files_section, text="Output to Files",
                       variable=self.files_enabled_var, command=self._on_files_enabled_change).pack(anchor=tk.W, padx=6, pady=3)

        # File settings
        files_frame = ttk.LabelFrame(files_section, text="File Settings", padding=6)
        files_frame.pack(fill=tk.X, padx=3, pady=3)

        # Output directory
        ttk.Label(files_frame, text="Output Directory:").grid(row=0, column=0, sticky=tk.W, padx=3, pady=1)
        self.files_dir_var = tk.StringVar(value="./output")
        ttk.Entry(files_frame, textvariable=self.files_dir_var, width=40).grid(row=0, column=1, sticky=tk.W, padx=3, pady=1)
        ttk.Button(files_frame, text="Browse...", command=self._browse_output_dir).grid(row=0, column=2, sticky=tk.W, padx=3, pady=1)

        # Prefix
        ttk.Label(files_frame, text="Filename Prefix:").grid(row=1, column=0, sticky=tk.W, padx=3, pady=1)
        self.files_prefix_var = tk.StringVar(value="calls")
        ttk.Entry(files_frame, textvariable=self.files_prefix_var, width=20).grid(row=1, column=1, sticky=tk.W, padx=3, pady=1)

        # File Type
        ttk.Label(files_frame, text="File Type:").grid(row=2, column=0, sticky=tk.W, padx=3, pady=1)
        self.files_type_var = tk.StringVar(value="JSONL")
        file_type_combo = ttk.Combobox(files_frame, textvariable=self.files_type_var,
                                       values=["JSONL", "JSON", "CSV"],
                                       state="readonly", width=15)
        file_type_combo.grid(row=2, column=1, sticky=tk.W, padx=3, pady=1)
        file_type_combo.bind("<<ComboboxSelected>>", lambda e: self._update_filename_preview())

        # Rotation
        ttk.Label(files_frame, text="Rotation:").grid(row=3, column=0, sticky=tk.W, padx=3, pady=1)
        self.files_rotation_var = tk.StringVar(value="Day")
        rotation_combo = ttk.Combobox(files_frame, textvariable=self.files_rotation_var,
                                      values=["None", "Day", "Week", "Month"],
                                      state="readonly", width=15)
        rotation_combo.grid(row=3, column=1, sticky=tk.W, padx=3, pady=1)
        rotation_combo.bind("<<ComboboxSelected>>", lambda e: self._update_filename_preview())

        # Filename preview
        ttk.Label(files_frame, text="Example Filename:").grid(row=4, column=0, sticky=tk.W, padx=3, pady=1)
        self.files_preview_label = ttk.Label(files_frame, text="", foreground=self.colors['accent'])
        self.files_preview_label.grid(row=4, column=1, sticky=tk.W, padx=3, pady=1)

        # Bind events to update preview
        self.files_prefix_var.trace_add("write", lambda *args: self._update_filename_preview())
        self.files_type_var.trace_add("write", lambda *args: self._update_filename_preview())

        self._update_filename_preview()

    # Event handlers

    def _on_mode_change(self):
        """Handle mode change."""
        mode = self.mode_var.get()
        if mode == "Continuous":
            self.continuous_frame.pack(fill=tk.X, padx=5, pady=5)
            self.campaign_frame.pack_forget()
        else:
            self.continuous_frame.pack_forget()
            self.campaign_frame.pack(fill=tk.X, padx=5, pady=5)

    def _on_sporadic_change(self):
        """Handle sporadic checkbox change."""
        if self.sporadic_var.get():
            for child in self.sporadic_settings_frame.winfo_children():
                child.configure(state=tk.NORMAL)
        else:
            for child in self.sporadic_settings_frame.winfo_children():
                if isinstance(child, (ttk.Entry, ttk.Button)):
                    child.configure(state=tk.DISABLED)

    def _on_files_enabled_change(self):
        """Handle files enabled checkbox change."""
        self._update_filename_preview()

    def _browse_output_dir(self):
        """Browse for output directory."""
        directory = filedialog.askdirectory(initialdir=self.files_dir_var.get())
        if directory:
            self.files_dir_var.set(directory)
            self._update_filename_preview()

    def _update_filename_preview(self):
        """Update the filename preview."""
        if not self.files_enabled_var.get():
            self.files_preview_label.config(text="(disabled)")
            return

        # Create a temporary FileSink to get preview
        try:
            sink = FileSink(
                self.files_dir_var.get(),
                self.files_prefix_var.get(),
                self.files_rotation_var.get()
            )
            example_date = datetime.now(timezone.utc)
            preview = sink.get_preview_filename(example_date)

            # Update extension based on file type
            file_type = self.files_type_var.get()
            if file_type == "JSONL":
                preview = preview.replace(".jsonl", ".jsonl")  # Already correct
            elif file_type == "JSON":
                preview = preview.replace(".jsonl", ".json")
            elif file_type == "CSV":
                preview = preview.replace(".jsonl", ".csv")

            self.files_preview_label.config(text=preview)
        except Exception as e:
            self.files_preview_label.config(text=f"Error: {str(e)}")

    def _build_url_from_params(self):
        """Build SQLAlchemy URL from parameters."""
        url = build_sqlalchemy_url(
            self.db_dialect_var.get(),
            self.db_host_var.get(),
            self.db_port_var.get(),
            self.db_username_var.get(),
            self.db_password_var.get(),
            self.db_database_var.get()
        )
        self.db_url_var.set(url)
        messagebox.showinfo("URL Built", f"SQLAlchemy URL:\n{url}")

    def _build_url_from_odbc(self):
        """Build SQLAlchemy URL from ODBC string."""
        odbc_str = self.db_odbc_var.get()
        if not odbc_str:
            messagebox.showwarning("No ODBC String", "Please enter an ODBC connection string.")
            return

        url = build_url_from_odbc(odbc_str)
        self.db_url_var.set(url)
        messagebox.showinfo("URL Built", f"SQLAlchemy URL:\n{url}")

    def _test_connection(self):
        """Test database connection."""
        url = self.db_url_var.get()
        if not url:
            messagebox.showwarning("No URL", "Please enter a SQLAlchemy URL or build one from parameters.")
            return

        self.db_test_label.config(text="Testing...", foreground="blue")
        self.root.update()

        success, message = test_connection(url)

        if success:
            self.db_test_label.config(text=message, foreground="green")
        else:
            self.db_test_label.config(text=message, foreground="red")

    def _save_config(self):
        """Save configuration to file."""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filepath:
            try:
                self._update_config_from_ui()
                self.config.save(filepath)
                messagebox.showinfo("Success", f"Configuration saved to:\n{filepath}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save configuration:\n{str(e)}")

    def _load_config(self):
        """Load configuration from file."""
        filepath = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filepath:
            try:
                self.config = AppConfig.load(filepath)
                self._update_ui_from_config()
                messagebox.showinfo("Success", f"Configuration loaded from:\n{filepath}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load configuration:\n{str(e)}")

    def _update_config_from_ui(self):
        """Update config object from UI values."""
        # Generator config
        self.config.generator.mode = self.mode_var.get()

        seed_str = self.seed_var.get()
        self.config.generator.seed = int(seed_str) if seed_str else None
        self.config.generator.randomize_seed = self.randomize_seed_var.get()

        self.config.generator.rate_per_sec = float(self.rate_var.get())
        self.config.generator.sporadic_enabled = self.sporadic_var.get()
        self.config.generator.burst_chance = float(self.burst_chance_var.get())
        self.config.generator.burst_min_calls = int(self.burst_min_var.get())
        self.config.generator.burst_max_calls = int(self.burst_max_var.get())
        self.config.generator.lull_chance = float(self.lull_chance_var.get())
        self.config.generator.lull_min_sec = int(self.lull_min_var.get())
        self.config.generator.lull_max_sec = int(self.lull_max_var.get())

        # Campaign config
        self.config.generator.campaign.total_calls = int(self.campaign_calls_var.get())
        self.config.generator.campaign.timeframe_sec = int(self.campaign_timeframe_var.get())
        self.config.generator.campaign.pace = self.campaign_pace_var.get()
        self.config.generator.campaign.arrival_model = self.campaign_arrival_var.get()
        start_time = self.campaign_start_var.get()
        self.config.generator.campaign.start_time_iso = start_time if start_time else None

        # Output config
        self.config.output.batch_size = int(self.batch_size_var.get())
        self.config.output.dry_run = self.dry_run_var.get()

        # DB config
        self.config.output.db.enabled = self.db_enabled_var.get()
        self.config.output.db.dialect = self.db_dialect_var.get()
        self.config.output.db.sqlalchemy_url = self.db_url_var.get()
        self.config.output.db.odbc_string = self.db_odbc_var.get()
        self.config.output.db.host = self.db_host_var.get()
        self.config.output.db.port = self.db_port_var.get()
        self.config.output.db.username = self.db_username_var.get()
        self.config.output.db.password = self.db_password_var.get()
        self.config.output.db.database = self.db_database_var.get()
        self.config.output.db.table_name = self.db_table_var.get()
        self.config.output.db.create_table = self.db_create_table_var.get()

        # Files config
        self.config.output.files.enabled = self.files_enabled_var.get()
        self.config.output.files.output_dir = self.files_dir_var.get()
        self.config.output.files.prefix = self.files_prefix_var.get()
        self.config.output.files.file_type = self.files_type_var.get()
        self.config.output.files.rotation = self.files_rotation_var.get()

    def _update_ui_from_config(self):
        """Update UI values from config object."""
        # Generator config
        self.mode_var.set(self.config.generator.mode)

        if self.config.generator.seed is not None:
            self.seed_var.set(str(self.config.generator.seed))
        else:
            self.seed_var.set("")
        self.randomize_seed_var.set(self.config.generator.randomize_seed)

        self.rate_var.set(str(self.config.generator.rate_per_sec))
        self.sporadic_var.set(self.config.generator.sporadic_enabled)
        self.burst_chance_var.set(str(self.config.generator.burst_chance))
        self.burst_min_var.set(str(self.config.generator.burst_min_calls))
        self.burst_max_var.set(str(self.config.generator.burst_max_calls))
        self.lull_chance_var.set(str(self.config.generator.lull_chance))
        self.lull_min_var.set(str(self.config.generator.lull_min_sec))
        self.lull_max_var.set(str(self.config.generator.lull_max_sec))

        # Campaign config
        self.campaign_calls_var.set(str(self.config.generator.campaign.total_calls))
        self.campaign_timeframe_var.set(str(self.config.generator.campaign.timeframe_sec))
        self.campaign_pace_var.set(self.config.generator.campaign.pace)
        self.campaign_arrival_var.set(self.config.generator.campaign.arrival_model)
        if self.config.generator.campaign.start_time_iso:
            self.campaign_start_var.set(self.config.generator.campaign.start_time_iso)
        else:
            self.campaign_start_var.set("")

        # Output config
        self.batch_size_var.set(str(self.config.output.batch_size))
        self.dry_run_var.set(self.config.output.dry_run)

        # DB config
        self.db_enabled_var.set(self.config.output.db.enabled)
        self.db_dialect_var.set(self.config.output.db.dialect)
        self.db_url_var.set(self.config.output.db.sqlalchemy_url)
        self.db_odbc_var.set(self.config.output.db.odbc_string)
        self.db_host_var.set(self.config.output.db.host)
        self.db_port_var.set(self.config.output.db.port)
        self.db_username_var.set(self.config.output.db.username)
        self.db_password_var.set(self.config.output.db.password)
        self.db_database_var.set(self.config.output.db.database)
        self.db_table_var.set(self.config.output.db.table_name)
        self.db_create_table_var.set(self.config.output.db.create_table)

        # Files config
        self.files_enabled_var.set(self.config.output.files.enabled)
        self.files_dir_var.set(self.config.output.files.output_dir)
        self.files_prefix_var.set(self.config.output.files.prefix)
        self.files_type_var.set(self.config.output.files.file_type)
        self.files_rotation_var.set(self.config.output.files.rotation)

        # Update UI state
        self._on_mode_change()
        self._on_sporadic_change()
        self._update_filename_preview()

    def _start_engine(self):
        """Start the generation engine."""
        # Validate configuration
        try:
            self._update_config_from_ui()
        except ValueError as e:
            messagebox.showerror("Invalid Configuration", f"Please check your settings:\n{str(e)}")
            return

        # Check that at least one output is enabled
        if not self.config.output.dry_run and not self.config.output.db.enabled and not self.config.output.files.enabled:
            messagebox.showwarning("No Output", "Please enable at least one output (Database or Files) or enable Dry Run.")
            return

        # Update engine config
        self.engine.config = self.config

        # Clear log
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)

        # Start engine
        self.engine.start()

        # Update UI
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.status_label.config(text="Status: Running", foreground=self.colors['success'])

    def _stop_engine(self):
        """Stop the generation engine."""
        self.engine.stop()

        # Update UI
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.status_label.config(text="Status: Stopped", foreground=self.colors['error'])

    def _update_ui(self):
        """Periodic UI update (called via after())."""
        # Update stats
        stats = self.engine.stats.get_snapshot()
        self.stats_labels['generated'].config(text=str(stats['generated']))
        self.stats_labels['written'].config(text=str(stats['written']))
        self.stats_labels['errors'].config(text=str(stats['errors']))
        self.stats_labels['last_error'].config(text=stats['last_error'][:50])

        # Update progress bar
        progress = stats['progress'] * 100
        self.progress_bar['value'] = progress

        # Update log
        messages = self.log_queue.get_all()
        if messages:
            self.log_text.config(state=tk.NORMAL)
            for msg in messages:
                self.log_text.insert(tk.END, msg + '\n')
            self.log_text.see(tk.END)
            self.log_text.config(state=tk.DISABLED)

        # Check if engine stopped (campaign complete)
        if not self.engine.is_running() and self.stop_btn['state'] == tk.NORMAL:
            self._stop_engine()

        # Schedule next update
        self.root.after(100, self._update_ui)


def run_app():
    """Run the application."""
    # Fix DPI scaling BEFORE creating Tk window
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        try:
            # Fallback for older Windows versions
            from ctypes import windll
            windll.user32.SetProcessDPIAware()
        except:
            pass

    root = tk.Tk()
    app = CallGeneratorApp(root)
    root.mainloop()

