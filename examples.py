"""
FlowMind AI - Example workflows and test cases
"""

EXAMPLE_WORKFLOWS = [
    {
        "name": "Daily Email Digest",
        "description": "Every Monday at 9am, summarize my unread emails and send me a Slack digest with the key points",
        "expected_steps": ["email_fetch", "summarize", "slack_send"],
        "trigger": "schedule",
    },
    {
        "name": "Form to Spreadsheet",
        "description": "When someone submits a form, save their data to a Google Sheet and send a notification to the sales team",
        "expected_steps": ["webhook_receive", "spreadsheet_append", "slack_notify"],
        "trigger": "webhook",
    },
    {
        "name": "Social Media Auto-Post",
        "description": "When I publish a new blog post, automatically post it to Twitter with relevant hashtags and post on LinkedIn",
        "expected_steps": ["webhook_detect", "format_content", "twitter_post", "linkedin_post"],
        "trigger": "webhook",
    },
    {
        "name": "Meeting Reminder",
        "description": "Send me a Slack message 15 minutes before each calendar event with the meeting link and attendees",
        "expected_steps": ["calendar_check", "message_format", "slack_send"],
        "trigger": "schedule",
    },
    {
        "name": "Customer Support Ticket",
        "description": "Create a ticket in Jira when an important email arrives, assign to support team, and notify them on Slack",
        "expected_steps": ["email_filter", "jira_create", "slack_assign"],
        "trigger": "email",
    },
]

# Test API calls
TEST_API_CALLS = {
    "parse_workflow": {
        "endpoint": "POST /api/workflows/parse",
        "payload": {
            "description": "Send me an email digest every Monday at 9am"
        },
        "expected_response": {
            "success": True,
            "steps_count": 2,
        }
    },
    "list_workflows": {
        "endpoint": "GET /api/workflows/workflows",
        "expected_status": 200,
    },
    "execute_workflow": {
        "endpoint": "POST /api/workflows/execute/{workflow_id}",
        "payload": {
            "context": {},
            "dry_run": True
        },
        "expected_response": {
            "status": "success",
        }
    },
}


def print_examples():
    """Print example workflows for testing."""
    print("\n" + "="*60)
    print("FlowMind AI - Example Workflows")
    print("="*60 + "\n")
    
    for idx, workflow in enumerate(EXAMPLE_WORKFLOWS, 1):
        print(f"{idx}. {workflow['name']}")
        print(f"   Description: {workflow['description']}")
        print(f"   Trigger: {workflow['trigger']}")
        print()


if __name__ == "__main__":
    print_examples()
