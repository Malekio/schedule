import datetime
import time
import json
import os

class ScheduleApp:
    def __init__(self, schedule_file="schedule.json"):
        self.schedule_file = schedule_file
        self.schedule = self.load_schedule()
    
    def load_schedule(self):
        """Load schedule from JSON file or create default if not exists"""
        if os.path.exists(self.schedule_file):
            try:
                with open(self.schedule_file, 'r') as f:
                    return json.load(f)
            except:
                print("Error loading schedule file. Creating default schedule.")
        
    def save_schedule(self, schedule=None):
        """Save schedule to JSON file"""
        if schedule is None:
            schedule = self.schedule
        with open(self.schedule_file, 'w') as f:
            json.dump(schedule, f, indent=2)
    
    def get_current_task(self):
        """Get the current task based on current time - finds the most recent task until next one starts"""
        now = datetime.datetime.now()
        current_time = now.strftime("%H:%M")
        current_day = now.strftime("%a").lower()
        
        # Get all tasks for today
        today_tasks = [task for task in self.schedule["tasks"] if current_day in task["days"]]
        
        if not today_tasks:
            return None
        
        # Sort tasks by time
        today_tasks.sort(key=lambda x: x["time"])
        
        # Find the most recent task (last task that started before current time)
        current_task = None
        for task in today_tasks:
            if task["time"] <= current_time:
                current_task = task
            else:
                # We've passed the current time, so stop looking
                break
        
        # If it's late at night, the current task should be the last task of the previous day
        # or the last task of today if no task found
        if current_task is None:
            # No task found for current time, probably very early morning
            # Get the last task from yesterday
            yesterday = (now - datetime.timedelta(days=1)).strftime("%a").lower()
            yesterday_tasks = [task for task in self.schedule["tasks"] if yesterday in task["days"]]
            if yesterday_tasks:
                yesterday_tasks.sort(key=lambda x: x["time"])
                current_task = yesterday_tasks[-1]  # Last task of yesterday
        else:
            # Check if we're between the last task of yesterday and first task of today
            # This handles the overnight case (like sleep tasks)
            task_index = today_tasks.index(current_task)
            if task_index == len(today_tasks) - 1:  # This is the last task of today
                # It might be an overnight task that continues until tomorrow
                # Check if there are tasks from yesterday that might still be active
                yesterday = (now - datetime.timedelta(days=1)).strftime("%a").lower()
                yesterday_tasks = [task for task in self.schedule["tasks"] if yesterday in task["days"]]
                if yesterday_tasks:
                    yesterday_tasks.sort(key=lambda x: x["time"])
                    last_yesterday_task = yesterday_tasks[-1]
                    # If the last yesterday task is later than today's last task, use it
                    # This handles cases where "Prepare for bed" at 23:00 is more relevant than earlier tasks
                    if last_yesterday_task["time"] > current_task["time"]:
                        current_task = last_yesterday_task
        
        return current_task
    
    def get_next_task(self):
        """Get the next upcoming task"""
        now = datetime.datetime.now()
        current_time = now.strftime("%H:%M")
        current_day = now.strftime("%a").lower()
        
        upcoming_tasks = []
        for task in self.schedule["tasks"]:
            task_time = task["time"]
            if current_day in task["days"] and task_time > current_time:
                upcoming_tasks.append(task)
        
        if upcoming_tasks:
            return min(upcoming_tasks, key=lambda x: x["time"])
        return None
    
    def add_task(self, time, task, days):
        """Add a new task to the schedule"""
        new_task = {
            "time": time,
            "task": task,
            "days": days
        }
        self.schedule["tasks"].append(new_task)
        # Sort tasks by time
        self.schedule["tasks"].sort(key=lambda x: x["time"])
        self.save_schedule()
        print(f"Task added: {time} - {task}")
    
    def show_schedule(self):
        """Display the entire schedule"""
        print("\n" + "="*50)
        print("YOUR SCHEDULE")
        print("="*50)
        
        days_order = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
        day_names = {
            "mon": "Monday", "tue": "Tuesday", "wed": "Wednesday",
            "thu": "Thursday", "fri": "Friday", "sat": "Saturday", "sun": "Sunday"
        }
        
        for day in days_order:
            day_tasks = [t for t in self.schedule["tasks"] if day in t["days"]]
            if day_tasks:
                print(f"\n{day_names[day]}:")
                for task in day_tasks:
                    print(f"  {task['time']} - {task['task']}")
    
    def run_live_mode(self):
        """Run in live mode showing current task continuously"""
        print("Live mode started. Press Ctrl+C to stop.")
        try:
            while True:
                current = self.get_current_task()
                next_task = self.get_next_task()
                
                os.system('cls' if os.name == 'nt' else 'clear')
                print("="*60)
                print(f"Current time: {datetime.datetime.now().strftime('%H:%M:%S')}")
                print("="*60)
                
                if current:
                    print(f"📌 CURRENT TASK: {current['task']} (since {current['time']})")
                else:
                    print("📌 No scheduled task for this time")
                
                if next_task:
                    print(f"⏭️  NEXT TASK: {next_task['task']} at {next_task['time']}")
                
                print("\n" + "="*60)
                time.sleep(5)  # Update every 5 seconds
                
        except KeyboardInterrupt:
            print("\nLive mode stopped.")

def main():
    app = ScheduleApp()
    
    while True:
        print("\n" + "="*40)
        print("SCHEDULE APP - What should I do now?")
        print("="*40)
        print("1. What should I do now?")
        print("2. Show full schedule")
        print("3. Add new task")
        print("4. Live mode (continuous updates)")
        print("5. Exit")
        
        choice = input("\nChoose an option (1-5): ").strip()
        
        if choice == "1":
            current = app.get_current_task()
            next_task = app.get_next_task()
            
            print(f"\nCurrent time: {datetime.datetime.now().strftime('%H:%M on %A')}")
            print("-" * 30)
            
            if current:
                print(f"✅ NOW: {current['task']}")
            else:
                print("✅ No specific task scheduled for this time")
            
            if next_task:
                print(f"⏭️  NEXT: {next_task['task']} at {next_task['time']}")
        
        elif choice == "2":
            app.show_schedule()
        
        elif choice == "3":
            print("\nAdd a new task:")
            time_input = input("Time (HH:MM format, e.g., 14:30): ").strip()
            task_input = input("Task description: ").strip()
            print("Days (enter comma-separated: mon,tue,wed,thu,fri,sat,sun): ")
            days_input = input("Or 'all' for every day: ").strip().lower()
            
            if days_input == "all":
                days = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
            else:
                days = [day.strip() for day in days_input.split(",")]
            
            app.add_task(time_input, task_input, days)
        
        elif choice == "4":
            app.run_live_mode()
        
        elif choice == "5":
            print("Goodbye!")
            break
        
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()