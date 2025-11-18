"""
Script to create Datadog monitors for syntax error detection.
"""

import json
import os
from datadog_api_client import ApiClient, Configuration
from datadog_api_client.v1.api.monitors_api import MonitorsApi
from datadog_api_client.v1.model.monitor import Monitor


def create_monitors_from_file(config_file: str = "datadog_monitors.json"):
    """
    Create Datadog monitors from JSON configuration file.

    Args:
        config_file: Path to monitors configuration file
    """
    # Get Datadog credentials
    api_key = os.getenv("DD_API_KEY")
    app_key = os.getenv("DD_APP_KEY")

    if not api_key or not app_key:
        raise ValueError("DD_API_KEY and DD_APP_KEY environment variables required")

    # Load monitor configurations
    with open(config_file, 'r') as f:
        config = json.load(f)

    # Configure Datadog client
    configuration = Configuration()
    configuration.api_key["apiKeyAuth"] = api_key
    configuration.api_key["appKeyAuth"] = app_key

    created_monitors = []

    with ApiClient(configuration) as api_client:
        api_instance = MonitorsApi(api_client)

        for monitor_config in config["monitors"]:
            print(f"\nCreating monitor: {monitor_config['name']}")

            # Create monitor
            monitor = Monitor(
                name=monitor_config["name"],
                type=monitor_config["type"],
                query=monitor_config["query"],
                message=monitor_config["message"],
                tags=monitor_config.get("tags", []),
                options=monitor_config.get("options", {}),
                priority=monitor_config.get("priority")
            )

            try:
                response = api_instance.create_monitor(body=monitor)
                print(f"✓ Created monitor ID: {response.id}")
                created_monitors.append({
                    "name": monitor_config["name"],
                    "id": response.id,
                    "url": f"https://app.datadoghq.com/monitors/{response.id}"
                })
            except Exception as e:
                print(f"✗ Failed to create monitor: {e}")

    # Print summary
    print(f"\n{'='*60}")
    print(f"Monitor Creation Summary")
    print(f"{'='*60}")
    print(f"Total monitors created: {len(created_monitors)}\n")

    for monitor in created_monitors:
        print(f"Monitor: {monitor['name']}")
        print(f"  ID: {monitor['id']}")
        print(f"  URL: {monitor['url']}\n")

    return created_monitors


def delete_all_syntax_monitors():
    """
    Delete all syntax scanner monitors (cleanup utility).
    """
    api_key = os.getenv("DD_API_KEY")
    app_key = os.getenv("DD_APP_KEY")

    if not api_key or not app_key:
        raise ValueError("DD_API_KEY and DD_APP_KEY environment variables required")

    configuration = Configuration()
    configuration.api_key["apiKeyAuth"] = api_key
    configuration.api_key["appKeyAuth"] = app_key

    with ApiClient(configuration) as api_client:
        api_instance = MonitorsApi(api_client)

        # List all monitors
        monitors = api_instance.list_monitors(tags="service:syntax-scanner")

        print(f"Found {len(monitors)} syntax scanner monitors to delete")

        for monitor in monitors:
            try:
                api_instance.delete_monitor(monitor.id)
                print(f"✓ Deleted monitor: {monitor.name} (ID: {monitor.id})")
            except Exception as e:
                print(f"✗ Failed to delete monitor {monitor.id}: {e}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "delete":
        print("Deleting all syntax scanner monitors...")
        delete_all_syntax_monitors()
    else:
        print("Creating Datadog monitors for syntax error detection...")
        create_monitors_from_file()
