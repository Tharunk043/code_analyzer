import json
from pathlib import Path

class Reporter:
    def save_report(self, report, filename="report.json"):
        """Saves the report as a JSON file."""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)
        print(f"Report saved to {filename}")

    def save_comparison(self, comparison, filename="comparison.json"):
        """Saves the comparison as a JSON file."""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(comparison, f, indent=2)
        print(f"Comparison saved to {filename}")
