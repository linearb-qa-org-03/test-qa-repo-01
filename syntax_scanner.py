"""
Syntax error scanner that reports to Datadog.
Scans Python files for syntax errors and sends metrics/events to Datadog.
"""

import ast
import os
import sys
from pathlib import Path
from typing import List, Dict, Any
from datadog_api_client import ApiClient, Configuration
from datadog_api_client.v1.api.metrics_api import MetricsApi
from datadog_api_client.v1.api.events_api import EventsApi
from datadog_api_client.v1.model.metrics_payload import MetricsPayload
from datadog_api_client.v1.model.series import Series
from datadog_api_client.v1.model.event_create_request import EventCreateRequest


class SyntaxScanner:
    """Scanner for Python syntax errors with Datadog integration."""

    def __init__(self, api_key: str = None, app_key: str = None):
        """
        Initialize scanner with Datadog credentials.

        Args:
            api_key: Datadog API key (or set DD_API_KEY env var)
            app_key: Datadog Application key (or set DD_APP_KEY env var)
        """
        self.api_key = api_key or os.getenv("DD_API_KEY")
        self.app_key = app_key or os.getenv("DD_APP_KEY")

        if not self.api_key:
            raise ValueError("Datadog API key required (DD_API_KEY env var or api_key parameter)")

        # Configure Datadog client
        self.configuration = Configuration()
        self.configuration.api_key["apiKeyAuth"] = self.api_key
        if self.app_key:
            self.configuration.api_key["appKeyAuth"] = self.app_key

    def scan_file(self, filepath: str) -> Dict[str, Any]:
        """
        Scan a Python file for syntax errors.

        Args:
            filepath: Path to Python file

        Returns:
            Dictionary with scan results
        """
        result = {
            "filepath": filepath,
            "has_error": False,
            "error_type": None,
            "error_message": None,
            "line_number": None
        }

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                source = f.read()

            # Try to parse the file
            ast.parse(source, filename=filepath)

        except SyntaxError as e:
            result["has_error"] = True
            result["error_type"] = "SyntaxError"
            result["error_message"] = str(e.msg)
            result["line_number"] = e.lineno

        except Exception as e:
            result["has_error"] = True
            result["error_type"] = type(e).__name__
            result["error_message"] = str(e)

        return result

    def scan_directory(self, directory: str = ".") -> List[Dict[str, Any]]:
        """
        Scan all Python files in a directory.

        Args:
            directory: Directory to scan

        Returns:
            List of scan results
        """
        results = []

        for root, dirs, files in os.walk(directory):
            # Skip common directories
            dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', 'venv', 'env', '.venv']]

            for file in files:
                if file.endswith('.py'):
                    filepath = os.path.join(root, file)
                    result = self.scan_file(filepath)
                    results.append(result)

        return results

    def send_metrics(self, results: List[Dict[str, Any]]) -> None:
        """
        Send syntax error metrics to Datadog.

        Args:
            results: List of scan results
        """
        with ApiClient(self.configuration) as api_client:
            api_instance = MetricsApi(api_client)

            # Count errors
            total_files = len(results)
            files_with_errors = sum(1 for r in results if r["has_error"])

            # Prepare metrics
            series = [
                Series(
                    metric="syntax_scanner.total_files",
                    type="gauge",
                    points=[[int(os.time.time()), total_files]],
                    tags=["env:production", "service:syntax-scanner"]
                ),
                Series(
                    metric="syntax_scanner.files_with_errors",
                    type="gauge",
                    points=[[int(os.time.time()), files_with_errors]],
                    tags=["env:production", "service:syntax-scanner"]
                ),
                Series(
                    metric="syntax_scanner.error_rate",
                    type="gauge",
                    points=[[int(os.time.time()), files_with_errors / total_files if total_files > 0 else 0]],
                    tags=["env:production", "service:syntax-scanner"]
                )
            ]

            # Send metrics
            body = MetricsPayload(series=series)
            api_instance.submit_metrics(body=body)
            print(f"✓ Sent metrics to Datadog: {total_files} files scanned, {files_with_errors} errors")

    def send_events(self, results: List[Dict[str, Any]]) -> None:
        """
        Send syntax error events to Datadog.

        Args:
            results: List of scan results
        """
        with ApiClient(self.configuration) as api_client:
            api_instance = EventsApi(api_client)

            # Send event for each error
            for result in results:
                if result["has_error"]:
                    event = EventCreateRequest(
                        title=f"Syntax Error: {result['filepath']}",
                        text=f"**File:** {result['filepath']}\n"
                             f"**Error Type:** {result['error_type']}\n"
                             f"**Line:** {result['line_number']}\n"
                             f"**Message:** {result['error_message']}",
                        tags=["syntax-error", "python", f"file:{Path(result['filepath']).name}"],
                        alert_type="error"
                    )
                    api_instance.create_event(body=event)
                    print(f"✓ Sent event for {result['filepath']}")

    def run_scan(self, directory: str = ".", send_to_datadog: bool = True) -> List[Dict[str, Any]]:
        """
        Run complete scan and optionally send to Datadog.

        Args:
            directory: Directory to scan
            send_to_datadog: Whether to send results to Datadog

        Returns:
            List of scan results
        """
        print(f"Scanning directory: {directory}")
        results = self.scan_directory(directory)

        # Print summary
        total = len(results)
        errors = sum(1 for r in results if r["has_error"])
        print(f"\nScan complete: {total} files, {errors} errors")

        # Print errors
        if errors > 0:
            print("\nFiles with errors:")
            for result in results:
                if result["has_error"]:
                    print(f"  - {result['filepath']} (line {result['line_number']}): {result['error_message']}")

        # Send to Datadog
        if send_to_datadog and self.api_key:
            print("\nSending results to Datadog...")
            self.send_metrics(results)
            self.send_events(results)

        return results


if __name__ == "__main__":
    # Get directory from command line or use current directory
    directory = sys.argv[1] if len(sys.argv) > 1 else "."

    # Create scanner
    scanner = SyntaxScanner()

    # Run scan
    results = scanner.run_scan(directory)

    # Exit with error code if syntax errors found
    sys.exit(1 if any(r["has_error"] for r in results) else 0)
