"""
Main application entry point for IRV Calculator
"""
import os
import sys
import logging
import tkinter as tk
from tkinter import messagebox, filedialog
from datetime import datetime
import traceback

# Import our modules
from config import DEFAULT_CONFIG, OUTPUT_DIR
from gui import IRVCalculatorGUI
from irv_calculator import IRVCalculator
from data_processor import DataProcessor

class IRVApplication:
    """
    Main application class that coordinates all components
    """
    
    def __init__(self):
        self.setup_logging()
        self.logger = logging.getLogger(__name__)
        
        # Initialize calculator with default config
        self.calculator = IRVCalculator(DEFAULT_CONFIG)
        self.data_processor = DataProcessor(DEFAULT_CONFIG)
        
        # Create GUI
        self.gui = IRVCalculatorGUI()
        self.gui.set_process_callback(self.process_irv_calculation)
        
        self.logger.info("IRV Calculator application initialized")
    
    def setup_logging(self):
        """Setup application logging"""
        # Create logs directory if it doesn't exist
        os.makedirs('logs', exist_ok=True)
        
        # Setup logging configuration
        log_filename = f"logs/irv_calculator_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_filename),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        # Set specific loggers
        logging.getLogger('geopy').setLevel(logging.WARNING)  # Reduce geopy verbosity
        logging.getLogger('urllib3').setLevel(logging.WARNING)  # Reduce urllib3 verbosity
    
    def process_irv_calculation(self, insured_homes_file, comp_files, config, gui):
        """
        Main processing callback for IRV calculation
        
        Args:
            insured_homes_file: Path to insured homes file
            comp_files: List of paths to comparable sales files
            config: Configuration dictionary
            gui: GUI instance for progress updates
        """
        try:
            self.logger.info("Starting IRV calculation process")
            gui.log_message("Starting IRV calculation process...")
            
            # Update calculator configuration
            self.calculator.config.update(config)
            
            # Validate input files
            if not self._validate_input_files(insured_homes_file, comp_files, gui):
                return
            
            # Run IRV calculation
            gui.log_message("Loading and processing data...")
            results = self.calculator.calculate_irv(
                insured_homes_file, 
                comp_files, 
                self._create_progress_callback(gui)
            )
            
            # Export results
            gui.log_message("Exporting results...")
            output_file = self._generate_output_filename()
            output_path = self.calculator.export_results(output_file)
            
            gui.log_message(f"Results exported to: {output_path}")
            gui.log_message("IRV calculation completed successfully!")
            
            # Show completion message
            messagebox.showinfo(
                "Calculation Complete", 
                f"IRV calculation completed successfully!\n\nResults saved to:\n{output_path}\n\n"
                f"Processed {len(results)} homes with {len(results[results['calculation_status'] == 'Success'])} successful calculations."
            )
            
        except Exception as e:
            error_msg = f"Error during IRV calculation: {str(e)}"
            self.logger.error(error_msg)
            self.logger.error(traceback.format_exc())
            gui.log_message(f"ERROR: {error_msg}")
            
            messagebox.showerror("Calculation Error", error_msg)
    
    def _validate_input_files(self, insured_homes_file, comp_files, gui):
        """Validate input files before processing"""
        try:
            gui.log_message("Validating input files...")
            
            # Check if files exist
            if not os.path.exists(insured_homes_file):
                raise FileNotFoundError(f"Insured homes file not found: {insured_homes_file}")
            
            for comp_file in comp_files:
                if not os.path.exists(comp_file):
                    raise FileNotFoundError(f"Comparable sales file not found: {comp_file}")
            
            # Validate data quality
            gui.log_message("Validating insured homes data...")
            insured_homes = self.data_processor.read_insured_homes(insured_homes_file)
            insured_validation = self.data_processor.validate_data(insured_homes, 'insured_homes')
            
            gui.log_message(f"Insured homes validation: {insured_validation['total_records']} records")
            if insured_validation['data_quality_issues']:
                gui.log_message("WARNING: Data quality issues found in insured homes:")
                for issue in insured_validation['data_quality_issues']:
                    gui.log_message(f"  - {issue}")
            
            gui.log_message("Validating comparable sales data...")
            comps = self.data_processor.read_comparable_sales(comp_files)
            comps_validation = self.data_processor.validate_data(comps, 'comparable_sales')
            
            gui.log_message(f"Comparable sales validation: {comps_validation['total_records']} records")
            if comps_validation['data_quality_issues']:
                gui.log_message("WARNING: Data quality issues found in comparable sales:")
                for issue in comps_validation['data_quality_issues']:
                    gui.log_message(f"  - {issue}")
            
            return True
            
        except Exception as e:
            error_msg = f"File validation failed: {str(e)}"
            self.logger.error(error_msg)
            gui.log_message(f"ERROR: {error_msg}")
            messagebox.showerror("Validation Error", error_msg)
            return False
    
    def _create_progress_callback(self, gui):
        """Create progress callback function for GUI updates"""
        def progress_callback(progress, message):
            gui.update_progress(progress)
            gui.log_message(message)
        
        return progress_callback
    
    def _generate_output_filename(self):
        """Generate output filename with timestamp"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"IRV_Results_{timestamp}.xlsx"
        return os.path.join(OUTPUT_DIR, filename)
    
    def run(self):
        """Start the application"""
        try:
            self.logger.info("Starting IRV Calculator application")
            self.gui.run()
        except Exception as e:
            self.logger.error(f"Application error: {e}")
            self.logger.error(traceback.format_exc())
            messagebox.showerror("Application Error", f"Application error: {str(e)}")

def main():
    """Main entry point"""
    try:
        # Create and run application
        app = IRVApplication()
        app.run()
    except Exception as e:
        print(f"Failed to start application: {e}")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()


