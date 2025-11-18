# Datadog Syntax Error Monitoring Setup

Complete guide for setting up Datadog monitors to detect syntax errors in your Python codebase.

## Prerequisites

1. **Datadog Account**: Sign up at https://www.datadoghq.com/
2. **API Credentials**:
   - API Key: From Organization Settings → API Keys
   - Application Key: From Organization Settings → Application Keys

## Setup Steps

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Datadog Credentials

Set environment variables:

```bash
export DD_API_KEY="your-api-key-here"
export DD_APP_KEY="your-application-key-here"
```

Or create a `.env` file:

```bash
DD_API_KEY=your-api-key-here
DD_APP_KEY=your-application-key-here
```

### 3. Create Datadog Monitors

Run the monitor creation script:

```bash
python create_datadog_monitors.py
```

This creates 4 monitors:

1. **High Syntax Error Rate** - Alerts when >10% of files have errors
2. **Syntax Errors Detected** - Alerts on any syntax error
3. **Scanner Not Reporting** - Health check for the scanner
4. **Critical Files Have Errors** - High-priority alert for production files

### 4. Configure GitHub Secrets

Add to your GitHub repository secrets (Settings → Secrets):

- `DD_API_KEY`: Your Datadog API key
- `DD_APP_KEY`: Your Datadog Application key

### 5. Run Manual Scan

Test the scanner locally:

```bash
python syntax_scanner.py .
```

Expected output:
```
Scanning directory: .
Scan complete: 5 files, 2 errors

Files with errors:
  - ./validator.py (line 16): invalid syntax
  - ./calculator.py (line 11): invalid syntax

Sending results to Datadog...
✓ Sent metrics to Datadog: 5 files scanned, 2 errors
✓ Sent event for ./validator.py
✓ Sent event for ./calculator.py
```

## How It Works

### Syntax Scanner (`syntax_scanner.py`)

Scans Python files and sends metrics to Datadog:

**Metrics Sent:**
- `syntax_scanner.total_files` - Number of files scanned
- `syntax_scanner.files_with_errors` - Count of files with errors
- `syntax_scanner.error_rate` - Percentage of files with errors (0.0-1.0)

**Events Sent:**
- One event per syntax error with file path, line number, and error message
- Tagged with `syntax-error`, `python`, and filename

### Datadog Monitors

#### Monitor 1: High Syntax Error Rate
```
Query: avg(last_5m):avg:syntax_scanner.error_rate{env:production} > 0.1
Critical Threshold: 10% error rate
Warning Threshold: 5% error rate
```

#### Monitor 2: Syntax Errors Detected
```
Query: avg(last_5m):avg:syntax_scanner.files_with_errors{env:production} > 0
Critical Threshold: Any errors detected
```

#### Monitor 3: Scanner Not Reporting
```
Query: avg(last_15m):avg:syntax_scanner.total_files{env:production} < 1
Critical Threshold: No data for 15 minutes
```

#### Monitor 4: Critical Files Have Syntax Errors
```
Query: events with tags 'syntax-error' and 'critical-file'
Critical Threshold: Any events detected
```

### GitHub Actions Workflow

Automatically runs on:
- **Pull Requests** to main branch
- **Pushes** to main branch
- **Scheduled** every hour

Workflow steps:
1. Checkout code
2. Install Python dependencies
3. Run syntax scanner
4. Send results to Datadog
5. Comment on PR if errors found
6. Upload scan results as artifacts

## Viewing Results in Datadog

### Metrics Dashboard

Create a dashboard at https://app.datadoghq.com/dashboard/lists

Add widgets for:
- `syntax_scanner.total_files` (Timeseries)
- `syntax_scanner.files_with_errors` (Timeseries)
- `syntax_scanner.error_rate` (Query Value)

### Events Stream

View syntax error events:
1. Go to https://app.datadoghq.com/event/stream
2. Filter by tags: `syntax-error`
3. See all detected errors with details

### Monitor Status

View monitor alerts:
- https://app.datadoghq.com/monitors/manage
- Filter by `service:syntax-scanner`

## Notifications

Configure alert notifications in each monitor:

**Supported channels:**
- Email
- Slack (`@slack-alerts`)
- PagerDuty (`@pagerduty`)
- Microsoft Teams
- Webhooks
- Custom integrations

Edit monitors to add your notification channels.

## Cleanup

To delete all syntax scanner monitors:

```bash
python create_datadog_monitors.py delete
```

## Troubleshooting

### Scanner not sending data

1. Check API credentials are set correctly
2. Verify network connectivity to Datadog
3. Check logs for authentication errors

### Monitors not triggering

1. Verify metrics are being received (Metrics Explorer)
2. Check monitor query syntax
3. Ensure enough data points exist (wait 5-10 minutes)

### GitHub Action failing

1. Check repository secrets are configured
2. Verify workflow has correct permissions
3. Review workflow logs for errors

## Example Alert

When syntax errors are detected, you'll receive an alert like:

```
⚠️ High syntax error rate detected!

Current Rate: 15%
Threshold: 10%

Multiple files have syntax errors. Please review recent commits.

Files affected:
- validator.py (line 16): unexpected EOF while parsing
- calculator.py (line 11): invalid syntax
```

## Next Steps

1. ✅ Create custom dashboards for your team
2. ✅ Set up Slack notifications
3. ✅ Add more file types (JavaScript, etc.)
4. ✅ Create SLOs based on syntax error rates
5. ✅ Integrate with incident management

---

🤖 Generated with [Claude Code](https://claude.com/claude-code)
