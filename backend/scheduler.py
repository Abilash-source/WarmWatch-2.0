
from datetime import datetime, timedelta
import json
import time
import sys

import storage
from handler import lambda_handler


def check_missed_checkins(grace_minutes=5):

    data = storage.get_all_data()
    now = datetime.now().astimezone()

    detected = []

    for person in data["people"]:

        for scheduled_time in person.get("scheduled_times", []):

            hour, minute = map(int, scheduled_time.split(":"))

            scheduled_datetime = now.replace(
                hour=hour,
                minute=minute,
                second=0,
                microsecond=0
            )

            deadline = scheduled_datetime + timedelta(
                minutes=grace_minutes
            )

            if now <= deadline:
                continue

            slot_key = f"{now.date()} {scheduled_time}"

            already_recorded = any(
                item["person_id"] == person["person_id"]
                and item.get("scheduled_slot") == slot_key
                for item in data["checkins"]
            )

            if already_recorded:
                continue

            detected.append({
                "person_id": person["person_id"],
                "person_name": person["name"],
                "latitude": person["latitude"],
                "longitude": person["longitude"],
                "scheduled_slot": slot_key
            })

    return detected


def process_missed_checkins():

    missed = check_missed_checkins()
    results = []

    for item in missed:

        request_body = {
            "person_id": item["person_id"],
            "person_name": item["person_name"],
            "latitude": item["latitude"],
            "longitude": item["longitude"],
            "checkin_status": "missed",
            "scheduled_slot": item["scheduled_slot"],
            "record_checkin": True
        }

        response = lambda_handler({
            "body": json.dumps(request_body)
        }, None)

        results.append({
            "person_name": item["person_name"],
            "scheduled_slot": item["scheduled_slot"],
            "status_code": response["statusCode"]
        })

    return results


# Automatic scheduler execution
def run_scheduler_forever(interval_seconds=60):

    print("WarmWatch automatic scheduler started.")
    print(f"Checking every {interval_seconds} seconds.")
    print("Press Ctrl+C to stop.\n")

    while True:

        try:

            results = process_missed_checkins()

            timestamp = datetime.now().astimezone().isoformat(
                timespec="seconds"
            )

            print(
                f"[{timestamp}] Processed slots: {len(results)}"
            )

            for result in results:
                print(result)

        except Exception as error:

            print(f"Scheduler error: {error}")

        time.sleep(interval_seconds)


# Main execution
if __name__ == "__main__":

    if "--watch" in sys.argv:

        run_scheduler_forever()

    else:

        results = process_missed_checkins()

        print("Scheduler execution results:")

        for result in results:
            print(result)

        print(f"Processed slots: {len(results)}")
