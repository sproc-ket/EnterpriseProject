import os  # Provides operating system path utilities for file location and existence checks
import sys  # Provides access to Python runtime environment information
import tkinter as tk  # Imports the tkinter library for GUI components under the alias tk
from tkinter import filedialog, messagebox, ttk  # Imports file dialog, message box, and themed widget helpers
import numpy as np  # Imports NumPy for numerical array handling
import pandas as pd  # Imports pandas for CSV reading and DataFrame manipulation
from sklearn.linear_model import LinearRegression  # Imports linear regression for demand forecasting


class InventoryForecastApp:
    """A desktop application for inventory demand forecasting and reorder planning."""  # Class docstring explaining the app purpose

    def __init__(self, root):
        self.root = root  # Store the root Tkinter window reference
        self.root.title("Inventory Demand Forecasting System")  # Set the window title
        self.root.geometry("880x640")  # Set the initial window size
        self.root.minsize(840, 600)  # Set the minimum window size

        self.df = None  # Placeholder for the loaded sales DataFrame
        self.sales_cols = []  # List of sales column names for forecasting
        self.target_file = None  # Path to the currently loaded CSV file
        self.selected_index = None  # Index of the selected product in the listbox
        self.forecast_value = None  # Last forecasted demand value
        self.reorder_quantity = None  # Last calculated reorder quantity

        self._create_widgets()  # Build the GUI widgets
        self._update_button_states()  # Initialize button state availability

    def _create_widgets(self):
        header_frame = ttk.Frame(self.root, padding=10)  # Create header frame container
        header_frame.pack(fill=tk.X)  # Pack header across full width

        ttk.Label(header_frame, text="Inventory Demand Forecasting System", font=("Segoe UI", 16, "bold")).pack(side=tk.LEFT)  # Create title label

        button_frame = ttk.Frame(self.root, padding=10)  # Create frame for action buttons
        button_frame.pack(fill=tk.X)  # Pack button frame across full width

        ttk.Button(button_frame, text="Load Sales CSV", command=self.load_csv).pack(side=tk.LEFT, padx=(0, 10))  # Load CSV button
        ttk.Button(button_frame, text="Load Sample Data", command=self.load_sample_data).pack(side=tk.LEFT)  # Load sample data button

        self.status_label = ttk.Label(button_frame, text="No data loaded.", foreground="#333333")  # Status message label
        self.status_label.pack(side=tk.RIGHT)  # Place status label on the right side

        content_frame = ttk.Frame(self.root, padding=(10, 0, 10, 10))  # Main content frame for list and details
        content_frame.pack(fill=tk.BOTH, expand=True)  # Allow content frame to expand in both directions

        left_frame = ttk.LabelFrame(content_frame, text="Inventory Items", padding=10)  # Frame for inventory item list
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8), pady=4)  # Place left frame with padding

        self.product_list = tk.Listbox(left_frame, font=("Consolas", 10), activestyle="none", height=18)  # Product listbox widget
        self.product_list.bind("<<ListboxSelect>>", self._on_product_selected)  # Bind selection event
        self.product_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)  # Pack product list into left frame

        scrollbar = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.product_list.yview)  # Scrollbar for the listbox
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)  # Pack scrollbar to the right
        self.product_list.configure(yscrollcommand=scrollbar.set)  # Connect scrollbar to listbox

        right_frame = ttk.LabelFrame(content_frame, text="Forecast & Reorder", padding=10)  # Frame for forecast details and actions
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(8, 0), pady=4)  # Place right frame with padding

        self.details_text = tk.Text(right_frame, height=14, wrap=tk.WORD, state=tk.DISABLED, font=("Segoe UI", 10))  # Details text widget
        self.details_text.pack(fill=tk.BOTH, expand=True)  # Pack details text to fill the frame

        action_frame = ttk.Frame(right_frame, padding=(0, 10, 0, 0))  # Frame for forecast and export buttons
        action_frame.pack(fill=tk.X)  # Pack action frame across width

        self.forecast_button = ttk.Button(action_frame, text="Forecast Demand", command=self.forecast_selected)  # Forecast button
        self.forecast_button.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))  # Place forecast button left

        self.export_button = ttk.Button(action_frame, text="Export Reorder Report", command=self.export_report)  # Export button
        self.export_button.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5, 0))  # Place export button right

        log_frame = ttk.LabelFrame(self.root, text="Process Log", padding=10)  # Frame for process log output
        log_frame.pack(fill=tk.BOTH, expand=False, padx=10, pady=(0, 10))  # Pack log frame with padding

        self.log_text = tk.Text(log_frame, height=8, wrap=tk.WORD, state=tk.DISABLED, font=("Segoe UI", 10))  # Log text widget
        self.log_text.pack(fill=tk.BOTH, expand=True)  # Pack log text to fill the log frame

    def _update_button_states(self):
        has_data = self.df is not None  # Check whether data has been loaded
        self.forecast_button.config(state=tk.NORMAL if has_data else tk.DISABLED)  # Enable forecast only if data exists
        self.export_button.config(state=tk.NORMAL if has_data and self.forecast_value is not None else tk.DISABLED)  # Enable export only after forecasting

    def _log(self, message):
        self.log_text.config(state=tk.NORMAL)  # Enable log widget for editing
        self.log_text.insert(tk.END, message + "\n")  # Add log message with newline
        self.log_text.see(tk.END)  # Scroll to the latest log entry
        self.log_text.config(state=tk.DISABLED)  # Disable log widget to prevent editing

    def _set_status(self, text, success=True):
        self.status_label.config(text=text, foreground="#007ACC" if success else "#CC0000")  # Update status label text and color

    def load_csv(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])  # Open file dialog for CSV selection
        if not file_path:
            return  # Exit if the user cancelled the dialog
        self._load_file(file_path)  # Load the selected CSV file

    def load_sample_data(self):
        sample_path = os.path.join(os.path.dirname(__file__), "..", "data", "sample_sales_data.csv")  # Construct path to included sample data
        sample_path = os.path.abspath(sample_path)  # Normalize to an absolute path
        if not os.path.exists(sample_path):
            messagebox.showerror("Sample Data Missing", "Sample data file cannot be found.")  # Show error if sample data missing
            return  # Exit the method early
        self._load_file(sample_path)  # Load the sample data file

    def _load_file(self, file_path):
        try:
            df = pd.read_csv(file_path)  # Read CSV file into pandas DataFrame
        except Exception as error:
            messagebox.showerror("File Load Error", f"Unable to read CSV:\n{error}")  # Show CSV read error
            return  # Exit on load failure

        required_columns = {"ProductID", "ProductName", "Category", "CurrentStock"}  # Required columns for inventory data
        missing_columns = required_columns - set(df.columns)  # Determine if any required columns are missing
        if missing_columns:
            messagebox.showerror(
                "Invalid File",
                f"CSV must include the following columns:\n{', '.join(sorted(missing_columns))}",
            )  # Show missing columns error message
            return  # Exit if invalid file format

        sales_cols = [col for col in df.columns if col.lower().startswith("sales")]  # Find monthly sales columns
        if len(sales_cols) < 3:
            messagebox.showerror(
                "Insufficient Sales History",
                "The data must contain at least three monthly sales columns starting with 'Sales'."
            )  # Inform user when there is insufficient historical sales data
            return  # Exit when sales history is inadequate

        self.df = df.copy()  # Store a copy of the loaded dataframe
        self.sales_cols = sorted(sales_cols)  # Sort sales columns consistently
        self.target_file = file_path  # Store the CSV file path
        self.selected_index = None  # Reset selected product index
        self.forecast_value = None  # Reset forecast state
        self.reorder_quantity = None  # Reset reorder state

        self.product_list.delete(0, tk.END)  # Clear any existing product list entries
        for idx, row in self.df.iterrows():
            self.product_list.insert(
                tk.END,
                f"{row['ProductID']} | {row['ProductName']} | Stock: {int(row['CurrentStock'])}",
            )  # Add each product entry to the listbox

        self._set_status(f"Loaded: {os.path.basename(file_path)}")  # Update status with the loaded filename
        self._log(f"Loaded CSV file: {file_path}")  # Log the loaded file path
        self._log(f"Found {len(self.df)} products and {len(self.sales_cols)} sales columns.")  # Log dataset summary
        self._update_button_states()  # Refresh button availability
        self._display_details("Select an item to view history and forecast details.")  # Show initial instructions

    def _on_product_selected(self, event):
        selection = self.product_list.curselection()  # Get the selected listbox index
        if not selection or self.df is None:
            return  # Do nothing if no selection or no data loaded
        self.selected_index = selection[0]  # Store selected product index
        row = self.df.iloc[self.selected_index]  # Retrieve the selected product row
        detail_text = self._build_product_summary(row)  # Build detail summary text
        self._display_details(detail_text)  # Display the selected product details
        self.forecast_value = None  # Reset forecast value when switching selection
        self.reorder_quantity = None  # Reset reorder quantity when switching selection
        self._update_button_states()  # Update buttons after selection change

    def _build_product_summary(self, row):
        monthly_sales = [row[col] for col in self.sales_cols]  # Extract monthly sales values for the product
        summary = [
            f"Product ID: {row['ProductID']}",
            f"Name: {row['ProductName']}",
            f"Category: {row['Category']}",
            f"Current Stock: {int(row['CurrentStock'])}",
            "",
            "Sales History:",
        ]  # Build the initial summary lines
        for col in self.sales_cols:
            summary.append(f"  - {col}: {row[col]:.0f}")  # Append each sales column to the summary
        summary.append("")  # Add a blank separator line
        summary.append(
            "Forecast will use a linear trend model over historical monthly sales for this product."
        )  # Add forecast model description
        return "\n".join(summary)  # Return the summary as a single string

    def _display_details(self, text):
        self.details_text.config(state=tk.NORMAL)  # Enable details text widget for editing
        self.details_text.delete("1.0", tk.END)  # Clear existing details text
        self.details_text.insert(tk.END, text)  # Insert new text content
        self.details_text.config(state=tk.DISABLED)  # Disable editing after insertion

    def forecast_selected(self):
        if self.df is None or self.selected_index is None:
            messagebox.showwarning("Select Product", "Please select an inventory item first.")  # Warn when no item is selected
            return  # Exit without forecasting

        row = self.df.iloc[self.selected_index]  # Retrieve the selected product row for forecasting
        try:
            forecast = self._forecast_demand(row)  # Compute the demand forecast
        except ValueError as error:
            messagebox.showerror("Forecast Error", str(error))  # Display forecast computation errors
            return  # Exit on forecast failure

        safety_stock = max(5, round(forecast * 0.25))  # Calculate safety stock as at least 25% of forecast
        reorder_qty = max(0, round(forecast + safety_stock - row["CurrentStock"]))  # Compute reorder quantity
        self.forecast_value = round(forecast, 1)  # Store rounded forecast value
        self.reorder_quantity = int(reorder_qty)  # Store reorder quantity as integer

        result_text = self._build_product_summary(row)  # Start with product summary text
        result_text += "\nForecast Summary:\n"  # Add forecast section header
        result_text += f"  - Predicted next period demand: {self.forecast_value} units\n"  # Add forecast value line
        result_text += f"  - Suggested safety stock: {safety_stock} units\n"  # Add safety stock line
        result_text += f"  - Recommended reorder quantity: {self.reorder_quantity} units\n"  # Add reorder quantity line
        result_text += "\nUse Export Reorder Report to save the recommendation."  # Add export instruction note

        self._display_details(result_text)  # Display forecast summary details
        self._log(
            f"Forecast for {row['ProductName']}: {self.forecast_value} units, reorder {self.reorder_quantity}."
        )  # Log the forecasting result
        self._update_button_states()  # Refresh button states after forecasting

    def _forecast_demand(self, row):
        sales_values = []  # List to hold numeric sales values
        months = []  # List to hold month indices for regression
        for index, col in enumerate(self.sales_cols, start=1):
            value = row[col]  # Get sales value for the current month column
            if pd.notna(value):
                months.append([index])  # Add month index for regression input
                sales_values.append(value)  # Add sales value for regression output

        if len(sales_values) < 3:
            raise ValueError(
                "Forecast requires at least three monthly sales values for the selected product."
            )  # Raise error if there is insufficient historical data

        model = LinearRegression()  # Create linear regression model
        model.fit(months, sales_values)  # Fit model to historical sales data
        next_month = [[len(months) + 1]]  # Predict the next period index
        forecast = model.predict(next_month)[0]  # Predict the demand for the next period
        return max(0.0, forecast)  # Ensure forecast is not negative

    def export_report(self):
        if self.df is None or self.selected_index is None:
            messagebox.showwarning("Export Error", "Please load data and forecast a product first.")  # Warn if export is attempted too early
            return  # Exit export method
        if self.forecast_value is None:
            messagebox.showwarning("No Forecast", "Forecast demand before exporting a reorder report.")  # Warn if no forecast exists
            return  # Exit if no forecast data available

        product = self.df.iloc[self.selected_index]  # Retrieve the selected product row for export
        report = {
            "ProductID": [product["ProductID"]],
            "ProductName": [product["ProductName"]],
            "Category": [product["Category"]],
            "CurrentStock": [int(product["CurrentStock"])],
            "DemandForecast": [self.forecast_value],
            "SafetyStock": [max(5, round(self.forecast_value * 0.25))],
            "ReorderQuantity": [self.reorder_quantity],
        }  # Build a dictionary for the reorder report DataFrame
        report_df = pd.DataFrame(report)  # Convert the report dictionary to a DataFrame

        filename = f"reorder_report_{product['ProductID']}.csv"  # Default export filename
        output_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile=filename,
        )  # Ask user for export file location
        if not output_path:
            self._log("Export cancelled by user.")  # Log cancellation if no file selected
            return  # Exit without saving

        try:
            report_df.to_csv(output_path, index=False)  # Write reorder report to CSV
            self._log(f"Exported reorder report to {output_path}")  # Log successful export
            messagebox.showinfo("Export Complete", f"Reorder report saved to:\n{output_path}")  # Inform user of success
        except Exception as error:
            messagebox.showerror("Export Failed", f"Could not save file:\n{error}")  # Show error if export fails


def main():
    root = tk.Tk()  # Create the main Tkinter application window
    app = InventoryForecastApp(root)  # Instantiate the application class
    root.mainloop()  # Start the Tkinter main event loop


if __name__ == "__main__":
    main()  # Run the application when the script is executed directly
