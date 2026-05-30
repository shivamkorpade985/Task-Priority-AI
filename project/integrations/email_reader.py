from nlp.task_extractor import extract_tasks
from nlp.time_parser import bind_times


MOCK_INBOX = [
    {
        "from": "professor@university.edu",
        "subject": "Assignment Due",
        "body": "Please submit your assignment by tomorrow evening.",
    },
    {
        "from": "manager@work.com",
        "subject": "Weekly Sync",
        "body": "We have a team meeting next Monday at 10am.",
    },
    {
        "from": "hr@company.com",
        "subject": "Performance Review",
        "body": "Your performance review is scheduled for next Friday.",
    },
]


def fetch_mock_emails() -> list[dict]:
    return MOCK_INBOX


def extract_tasks_from_email(email: dict) -> list[dict]:
    text = f"{email['subject']}. {email['body']}"
    tasks = extract_tasks(text)
    tasks = bind_times(tasks)
    for task in tasks:
        task["source"] = f"email:{email['from']}"
    return tasks


def process_inbox() -> list[dict]:
    all_tasks = []
    emails = fetch_mock_emails()
    for email in emails:
        tasks = extract_tasks_from_email(email)
        all_tasks.extend(tasks)
    return all_tasks


def print_inbox_summary() -> None:
    emails = fetch_mock_emails()
    print(f"\n📧 Mock Inbox ({len(emails)} emails):")
    for i, email in enumerate(emails, 1):
        print(f"  [{i}] From: {email['from']} | Subject: {email['subject']}")
