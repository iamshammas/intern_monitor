from datetime import date, datetime, timedelta
import requests


def get_leetcode_data(username, week_start):
    url = "https://leetcode.com/graphql"

    query = """
    query getUserProfile($username: String!) {
        matchedUser(username: $username) {
            submitStats {
                acSubmissionNum {
                    difficulty
                    count
                }
            }
        }
        recentSubmissionList(username: $username, limit: 50) {
            timestamp
        }
    }
    """

    response = requests.post(
        url,
        json={
            "query": query,
            "variables": {"username": username}
        },
        headers={"Content-Type": "application/json"}
    )

    if response.status_code != 200:
        return 0, 0

    data = response.json().get("data", {})

    # ✅ Total solved
    stats = data.get("matchedUser", {}).get("submitStats", {}).get("acSubmissionNum", [])
    total_solved = sum(item["count"] for item in stats if item["difficulty"] != "All")

    # ✅ Weekly submissions
    submissions = data.get("recentSubmissionList", [])
    week_end = week_start + timedelta(days=6)

    weekly_count = 0

    for sub in submissions:
        ts = int(sub["timestamp"])
        sub_date = datetime.fromtimestamp(ts).date()

        if week_start <= sub_date <= week_end:
            weekly_count += 1

    return weekly_count, total_solved


def get_linkedin_last_post(linkedin_url):
    # TODO: Replace with real logic later
    return date(2026, 4, 18)


def generate_weekly_data(student, week_start):
    lc_count, total_solved = get_leetcode_data(student.leetcode_username, week_start)
    last_post = get_linkedin_last_post(student.linkedin_url)

    today = date.today()
    seven_days_ago = today - timedelta(days=7)

    leetcode_ok = lc_count >= 3
    linkedin_ok = last_post and (seven_days_ago <= last_post <= today)

    reasons = []

    if not leetcode_ok:
        reasons.append(f"LeetCode count is {lc_count}, below required 3")

    if not linkedin_ok:
        reasons.append(f"Haven't posted in last 7 days (last posted on {last_post})")

    status = "OK" if (leetcode_ok and linkedin_ok) else "NOT_OK"

    return {
        "leetcode_count": lc_count,
        "total_solved": total_solved,
        "linkedin_posted": linkedin_ok,
        "linkedin_last_post_date": last_post,
        "status": status,
        "reason": " | ".join(reasons)
    }