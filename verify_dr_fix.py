from app import create_app
from models import Doctor
from datetime import datetime
import re

def verify():
    app = create_app()
    with app.app_context():
        total_doctors = Doctor.query.count()
        print(f"Total doctors: {total_doctors}")
        
        today_weekday = datetime.now().strftime('%a')
        print(f"Today is: {today_weekday}")
        
        all_doctors = Doctor.query.all()
        doctors_on_duty = 0
        
        days_map = {'Mon': 0, 'Tue': 1, 'Wed': 2, 'Thu': 3, 'Fri': 4, 'Sat': 5, 'Sun': 6}
        today_idx = days_map.get(today_weekday)
        
        on_duty_names = []
        for dr in all_doctors:
            if not dr.available_days:
                continue
            
            # Check for simple inclusion
            if today_weekday in dr.available_days:
                doctors_on_duty += 1
                on_duty_names.append(dr.name)
                continue
            
            # Check for ranges
            range_matches = re.findall(r'(\w{3})[–-](\w{3})', dr.available_days)
            found = False
            for start_day, end_day in range_matches:
                if start_day in days_map and end_day in days_map:
                    start_idx = days_map[start_day]
                    end_idx = days_map[end_day]
                    if start_idx <= end_idx:
                        if start_idx <= today_idx <= end_idx:
                            found = True
                            break
                    else: # Wrap around
                        if today_idx >= start_idx or today_idx <= end_idx:
                            found = True
                            break
            if found:
                doctors_on_duty += 1
                on_duty_names.append(dr.name)
        
        print(f"Doctors On Duty: {doctors_on_duty}")
        print(f"Names: {', '.join(on_duty_names)}")

if __name__ == "__main__":
    verify()
