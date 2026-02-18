import json
import csv
from PyQt5.QtWidgets import QFileDialog
from matplotlib.backends.backend_pdf import PdfPages

class ExportManager:
    @staticmethod
    def export_to_json(data, filename):
        try:
            with open(filename, 'w') as f:
                json.dump(data, f, indent=4)
            return True
        except Exception as e:
            print(f"JSON Export Error: {e}")
            return False

    @staticmethod
    def export_to_csv(data, filename):
        try:
            if not data:
                return False
            
            keys = data[0].keys()
            with open(filename, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=keys)
                writer.writeheader()
                writer.writerows(data)
            return True
        except Exception as e:
            print(f"CSV Export Error: {e}")
            return False

    @staticmethod
    def export_to_pdf(figures, filename):
        try:
            with PdfPages(filename) as pdf:
                for fig in figures:
                    pdf.savefig(fig)
            return True
        except Exception as e:
            print(f"PDF Export Error: {e}")
            return False
