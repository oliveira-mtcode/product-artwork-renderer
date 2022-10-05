"""
Tkinter GUI for IRV Calculator
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import threading
from typing import List, Dict, Any, Optional, Callable
import logging

class IRVCalculatorGUI:
    """
    Main GUI class for the IRV Calculator application
    """
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Automated IRV Calculator")
        self.root.geometry("800x700")
        self.root.resizable(True, True)
        
        # Configuration
        self.config = {}
        self.insured_homes_file = None
        self.comparable_sales_files = []
        
        # Callbacks for processing
        self.process_callback = None
        
        # Setup logging
        self.setup_logging()
        
        # Create GUI
        self.create_widgets()
        
    def setup_logging(self):
        """Setup logging for the GUI"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
    
    def create_widgets(self):
        """Create all GUI widgets"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Automated Insurance Replacement Value Calculator", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # File Selection Section
        self.create_file_selection_section(main_frame, row=1)
        
        # Configuration Section
        self.create_configuration_section(main_frame, row=2)
        
        # Processing Section
        self.create_processing_section(main_frame, row=3)
        
        # Log Section
        self.create_log_section(main_frame, row=4)
        
        # Status Bar
        self.create_status_bar(main_frame, row=5)
    
    def create_file_selection_section(self, parent, row):
        """Create file selection widgets"""
        # File selection frame
        file_frame = ttk.LabelFrame(parent, text="File Selection", padding="10")
        file_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(1, weight=1)
        
        # Insured homes file
        ttk.Label(file_frame, text="Insured Homes File:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.insured_homes_var = tk.StringVar()
        insured_homes_entry = ttk.Entry(file_frame, textvariable=self.insured_homes_var, state='readonly')
        insured_homes_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(5, 5), pady=(0, 5))
        ttk.Button(file_frame, text="Browse", command=self.select_insured_homes_file).grid(row=0, column=2, pady=(0, 5))
        
        # Comparable sales files
        ttk.Label(file_frame, text="Comparable Sales Files:").grid(row=1, column=0, sticky=tk.W, pady=(5, 5))
        self.comps_var = tk.StringVar()
        comps_entry = ttk.Entry(file_frame, textvariable=self.comps_var, state='readonly')
        comps_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(5, 5), pady=(5, 5))
        ttk.Button(file_frame, text="Browse", command=self.select_comparable_sales_files).grid(row=1, column=2, pady=(5, 5))
        
        # File list for comps
        self.comps_listbox = tk.Listbox(file_frame, height=3)
        self.comps_listbox.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=(0, 5), pady=(5, 0))
        ttk.Button(file_frame, text="Remove", command=self.remove_comp_file).grid(row=2, column=2, pady=(5, 0))
    
    def create_configuration_section(self, parent, row):
        """Create configuration widgets"""
        # Configuration frame
        config_frame = ttk.LabelFrame(parent, text="Configuration", padding="10")
        config_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        config_frame.columnconfigure(1, weight=1)
        
        # Search radius
        ttk.Label(config_frame, text="Search Radius (miles):").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.radius_var = tk.DoubleVar(value=1.0)
        radius_frame = ttk.Frame(config_frame)
        radius_frame.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(5, 0), pady=(0, 5))
        radius_frame.columnconfigure(0, weight=1)
        
        radius_scale = ttk.Scale(radius_frame, from_=0.5, to=2.0, variable=self.radius_var, orient=tk.HORIZONTAL)
        radius_scale.grid(row=0, column=0, sticky=(tk.W, tk.E))
        radius_label = ttk.Label(radius_frame, textvariable=self.radius_var)
        radius_label.grid(row=0, column=1, padx=(5, 0))
        
        # Minimum comps required
        ttk.Label(config_frame, text="Minimum Comps Required:").grid(row=1, column=0, sticky=tk.W, pady=(5, 5))
        self.min_comps_var = tk.IntVar(value=1)
        min_comps_spinbox = ttk.Spinbox(config_frame, from_=1, to=10, textvariable=self.min_comps_var, width=10)
        min_comps_spinbox.grid(row=1, column=1, sticky=tk.W, padx=(5, 0), pady=(5, 5))
        
        # Maximum comps used
        ttk.Label(config_frame, text="Maximum Comps Used:").grid(row=2, column=0, sticky=tk.W, pady=(5, 5))
        self.max_comps_var = tk.IntVar(value=10)
        max_comps_spinbox = ttk.Spinbox(config_frame, from_=1, to=50, textvariable=self.max_comps_var, width=10)
        max_comps_spinbox.grid(row=2, column=1, sticky=tk.W, padx=(5, 0), pady=(5, 5))
        
        # Adjustment factors
        ttk.Label(config_frame, text="Adjustment Factors:").grid(row=3, column=0, sticky=tk.W, pady=(5, 0))
        ttk.Button(config_frame, text="Edit Adjustments", command=self.edit_adjustments).grid(row=3, column=1, sticky=tk.W, padx=(5, 0), pady=(5, 0))
    
    def create_processing_section(self, parent, row):
        """Create processing widgets"""
        # Processing frame
        process_frame = ttk.LabelFrame(parent, text="Processing", padding="10")
        process_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(process_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Process button
        self.process_button = ttk.Button(process_frame, text="Start IRV Calculation", 
                                        command=self.start_processing, state='disabled')
        self.process_button.grid(row=1, column=0, padx=(0, 5))
        
        # Cancel button
        self.cancel_button = ttk.Button(process_frame, text="Cancel", 
                                       command=self.cancel_processing, state='disabled')
        self.cancel_button.grid(row=1, column=1, padx=(5, 0))
        
        # Processing status
        self.status_var = tk.StringVar(value="Ready")
        status_label = ttk.Label(process_frame, textvariable=self.status_var)
        status_label.grid(row=2, column=0, columnspan=2, pady=(10, 0))
    
    def create_log_section(self, parent, row):
        """Create log display widgets"""
        # Log frame
        log_frame = ttk.LabelFrame(parent, text="Processing Log", padding="10")
        log_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        parent.rowconfigure(row, weight=1)
        
        # Log text area
        self.log_text = scrolledtext.ScrolledText(log_frame, height=10, state='disabled')
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Clear log button
        ttk.Button(log_frame, text="Clear Log", command=self.clear_log).grid(row=1, column=0, pady=(5, 0))
    
    def create_status_bar(self, parent, row):
        """Create status bar"""
        self.status_bar = ttk.Label(parent, text="Ready", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
    
    def select_insured_homes_file(self):
        """Select insured homes file"""
        file_path = filedialog.askopenfilename(
            title="Select Insured Homes File",
            filetypes=[("Excel files", "*.xlsx *.xls"), ("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if file_path:
            self.insured_homes_file = file_path
            self.insured_homes_var.set(os.path.basename(file_path))
            self.log_message(f"Selected insured homes file: {file_path}")
            self.update_process_button_state()
    
    def select_comparable_sales_files(self):
        """Select comparable sales files"""
        file_paths = filedialog.askopenfilenames(
            title="Select Comparable Sales Files",
            filetypes=[("Excel files", "*.xlsx *.xls"), ("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if file_paths:
            self.comparable_sales_files.extend(file_paths)
            self.update_comps_display()
            self.log_message(f"Added {len(file_paths)} comparable sales files")
            self.update_process_button_state()
    
    def remove_comp_file(self):
        """Remove selected comparable sales file"""
        selection = self.comps_listbox.curselection()
        if selection:
            index = selection[0]
            removed_file = self.comparable_sales_files.pop(index)
            self.update_comps_display()
            self.log_message(f"Removed file: {os.path.basename(removed_file)}")
            self.update_process_button_state()
    
    def update_comps_display(self):
        """Update the comparable sales files display"""
        self.comps_listbox.delete(0, tk.END)
        for file_path in self.comparable_sales_files:
            self.comps_listbox.insert(tk.END, os.path.basename(file_path))
        
        if self.comparable_sales_files:
            self.comps_var.set(f"{len(self.comparable_sales_files)} files selected")
        else:
            self.comps_var.set("No files selected")
    
    def edit_adjustments(self):
        """Open adjustment factors dialog"""
        dialog = AdjustmentDialog(self.root, self.config)
        self.root.wait_window(dialog.dialog)
        if dialog.result:
            self.config.update(dialog.result)
            self.log_message("Adjustment factors updated")
    
    def update_process_button_state(self):
        """Update the state of the process button"""
        can_process = (self.insured_homes_file is not None and 
                      len(self.comparable_sales_files) > 0)
        self.process_button.config(state='normal' if can_process else 'disabled')
    
    def start_processing(self):
        """Start the IRV calculation process"""
        if not self.insured_homes_file or not self.comparable_sales_files:
            messagebox.showerror("Error", "Please select both insured homes and comparable sales files")
            return
        
        # Update UI state
        self.process_button.config(state='disabled')
        self.cancel_button.config(state='normal')
        self.progress_var.set(0)
        self.status_var.set("Processing...")
        
        # Get configuration
        config = {
            'search_radius_miles': self.radius_var.get(),
            'min_comps_required': self.min_comps_var.get(),
            'max_comps_used': self.max_comps_var.get(),
            'adjustments': self.config.get('adjustments', {}),
        }
        
        # Start processing in separate thread
        self.processing_thread = threading.Thread(
            target=self.run_processing,
            args=(self.insured_homes_file, self.comparable_sales_files, config)
        )
        self.processing_thread.daemon = True
        self.processing_thread.start()
    
    def run_processing(self, insured_homes_file, comp_files, config):
        """Run the IRV calculation process"""
        try:
            if self.process_callback:
                self.process_callback(insured_homes_file, comp_files, config, self)
            else:
                self.log_message("No processing callback set")
        except Exception as e:
            self.log_message(f"Processing error: {str(e)}")
            self.root.after(0, lambda: messagebox.showerror("Processing Error", str(e)))
        finally:
            self.root.after(0, self.processing_complete)
    
    def processing_complete(self):
        """Called when processing is complete"""
        self.process_button.config(state='normal')
        self.cancel_button.config(state='disabled')
        self.progress_var.set(100)
        self.status_var.set("Processing complete")
        self.log_message("IRV calculation completed")
    
    def cancel_processing(self):
        """Cancel the current processing"""
        self.status_var.set("Cancelling...")
        self.log_message("Cancellation requested")
        # Note: Actual cancellation would need to be implemented in the processing logic
    
    def log_message(self, message):
        """Add a message to the log"""
        self.log_text.config(state='normal')
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')
        self.root.update_idletasks()
    
    def clear_log(self):
        """Clear the log display"""
        self.log_text.config(state='normal')
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state='disabled')
    
    def update_progress(self, value):
        """Update the progress bar"""
        self.progress_var.set(value)
        self.root.update_idletasks()
    
    def set_process_callback(self, callback):
        """Set the callback function for processing"""
        self.process_callback = callback
    
    def run(self):
        """Start the GUI main loop"""
        self.root.mainloop()


class AdjustmentDialog:
    """Dialog for editing adjustment factors"""
    
    def __init__(self, parent, current_config):
        self.result = None
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Adjustment Factors")
        self.dialog.geometry("500x400")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        self.create_widgets(current_config)
    
    def create_widgets(self, current_config):
        """Create dialog widgets"""
        main_frame = ttk.Frame(self.dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        ttk.Label(main_frame, text="Adjustment Factors", font=('Arial', 12, 'bold')).pack(pady=(0, 10))
        
        # Create notebook for different adjustment categories
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Construction type adjustments
        self.create_construction_frame(notebook, current_config)
        
        # Feature adjustments
        self.create_features_frame(notebook, current_config)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="OK", command=self.ok_clicked).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(button_frame, text="Cancel", command=self.cancel_clicked).pack(side=tk.RIGHT)
    
    def create_construction_frame(self, parent, current_config):
        """Create construction type adjustments frame"""
        frame = ttk.Frame(parent)
        parent.add(frame, text="Construction Type")
        
        # Construction type adjustments
        construction_types = ['frame', 'brick', 'stucco', 'concrete', 'steel']
        self.construction_vars = {}
        
        for i, const_type in enumerate(construction_types):
            ttk.Label(frame, text=f"{const_type.title()}:").grid(row=i, column=0, sticky=tk.W, padx=(10, 5), pady=5)
            var = tk.DoubleVar(value=current_config.get('adjustments', {}).get('construction_type', {}).get(const_type, 0.0))
            self.construction_vars[const_type] = var
            ttk.Entry(frame, textvariable=var, width=10).grid(row=i, column=1, sticky=tk.W, padx=(0, 5), pady=5)
            ttk.Label(frame, text="(multiplier)").grid(row=i, column=2, sticky=tk.W, pady=5)
    
    def create_features_frame(self, parent, current_config):
        """Create feature adjustments frame"""
        frame = ttk.Frame(parent)
        parent.add(frame, text="Features")
        
        # Feature adjustments
        features = ['pool', 'outbuildings', 'garage', 'fireplace', 'central_air', 'hardwood_floors']
        self.feature_vars = {}
        
        for i, feature in enumerate(features):
            ttk.Label(frame, text=f"{feature.replace('_', ' ').title()}:").grid(row=i, column=0, sticky=tk.W, padx=(10, 5), pady=5)
            var = tk.DoubleVar(value=current_config.get('adjustments', {}).get(feature, 0.0))
            self.feature_vars[feature] = var
            ttk.Entry(frame, textvariable=var, width=10).grid(row=i, column=1, sticky=tk.W, padx=(0, 5), pady=5)
            ttk.Label(frame, text="($)").grid(row=i, column=2, sticky=tk.W, pady=5)
    
    def ok_clicked(self):
        """Handle OK button click"""
        self.result = {
            'adjustments': {
                'construction_type': {k: v.get() for k, v in self.construction_vars.items()},
                **{k: v.get() for k, v in self.feature_vars.items()}
            }
        }
        self.dialog.destroy()
    
    def cancel_clicked(self):
        """Handle Cancel button click"""
        self.dialog.destroy()


