import os

import requests
import json
from datetime import datetime
from zoneinfo import ZoneInfo
from datetime import datetime, timezone, timedelta

# Configuration
LEETCODE_USERNAME = "SAHARSH_14"
NTFY_TOPIC = os.environ["NTFY_TOPIC"]

# Today's date in Indian Standard Time

IST = timezone(timedelta(hours=5, minutes=30))

today = datetime.now(IST).date()


def check_leetcode_activity():
    url = f"https://leetcode.com/graphql"

    query = """
    query userCalendar($username: String!, $year: Int!) {
        matchedUser(username: $username) {
            userCalendar(year: $year) {
                submissionCalendar
            }
        }
    }
    """

    variables = {
        "username": LEETCODE_USERNAME,
        "year": today.year
    }

    response = requests.post(
        url,
        json={"query": query, "variables": variables},
        headers={"Content-Type": "application/json"},
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    calendar = data["data"]["matchedUser"]["userCalendar"]["submissionCalendar"]

    calendar = json.loads(calendar)

    for timestamp, count in calendar.items():
        submission_date = datetime.fromtimestamp(
            int(timestamp), ZoneInfo("Asia/Kolkata")
        ).date()

        if submission_date == today and count > 0:
            return True

    return False


def send_notification():
    url = f"https://ntfy.sh/{NTFY_TOPIC}"

    response = requests.post(
        url,
        data="You haven't solved today's LeetCode problem yet! Go solve it now.".encode(),
        headers={
            "Title": "LeetCode Daily Reminder",
            "Priority": "high"
        },
        timeout=20
    )

    response.raise_for_status()

    print("Mobile notification sent!")


def main():
    print("Checking LeetCode daily activity...")

    if check_leetcode_activity():
        print("Today's submission found. No reminder needed.")
    else:
        print("No submission found. Sending reminder...")
        send_notification()


if __name__ == "__main__":
    main()
