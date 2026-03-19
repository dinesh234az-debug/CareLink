import re
from datetime import datetime

def is_on_duty(available_days, today_weekday):
    days_map = {'Mon': 0, 'Tue': 1, 'Wed': 2, 'Thu': 3, 'Fri': 4, 'Sat': 5, 'Sun': 6}
    if today_weekday not in days_map:
        return False
    
    today_idx = days_map[today_weekday]
    
    # Check for simple inclusion (e.g., "Mon, Wed, Fri")
    if today_weekday in available_days:
        return True
    
    # Check for ranges (e.g., "Mon–Fri" or "Mon-Fri")
    # Using [–-] to catch both hyphen and en-dash
    range_matches = re.findall(r'(\w{3})[–-](\w{3})', available_days)
    for start_day, end_day in range_matches:
        if start_day in days_map and end_day in days_map:
            start_idx = days_map[start_day]
            end_idx = days_map[end_day]
            if start_idx <= end_idx:
                if start_idx <= today_idx <= end_idx:
                    return True
            else: # Wrap around range?
                if today_idx >= start_idx or today_idx <= end_idx:
                    return True
    return False

# Test cases
test_days = [
    ("Mon, Wed, Fri (10:00 AM – 2:00 PM)", "Mon", True),
    ("Mon, Wed, Fri (10:00 AM – 2:00 PM)", "Tue", False),
    ("Wed–Sat (2:00 PM – 6:00 PM)", "Thu", True),
    ("Wed–Sat (2:00 PM – 6:00 PM)", "Mon", False),
    ("Tue–Sat (11:00 AM – 3:00 PM)", "Thu", True),
    ("Tue, Thu, Sat (10:00 AM – 1:00 PM)", "Thu", True),
    ("Mon–Thu (9:30 AM – 1:30 PM)", "Thu", True),
    ("Mon–Sat (10:00 AM – 4:00 PM)", "Thu", True),
    ("Mon–Fri (10:00 AM – 4:00 PM)", "Thu", True),
    ("Sat–Mon", "Sun", True),
    ("Sat–Mon", "Tue", False),
]

for days, today, expected in test_days:
    result = is_on_duty(days, today)
    print(f"Days: {days:35} | Today: {today} | Result: {result} | Expected: {expected} | {'PASS' if result == expected else 'FAIL'}")
