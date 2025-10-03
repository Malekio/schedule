import datetime
import time
import json
import os
import shutil
import sys

class ScheduleApp:
    def __init__(self, schedule_file="schedule.json"):
        self.schedule_file = schedule_file
        self.schedule = self.load_schedule()
        self.documents_dir = "documents"  # Directory to store document files
        
        # Create documents directory if it doesn't exist
        if not os.path.exists(self.documents_dir):
            os.makedirs(self.documents_dir)
    
    def load_schedule(self):
        """Load schedule from JSON file or create default if not exists"""
        if os.path.exists(self.schedule_file):
            try:
                with open(self.schedule_file, 'r') as f:
                    data = json.load(f)
                    # Initialize locations if not present
                    if "locations" not in data:
                        data["locations"] = []
                    return data
            except:
                print("Error loading schedule file. Creating default schedule.")
        
        # Default structure with locations
        return {
            "tasks": [],
            "locations": []
        }
    
    def save_schedule(self, schedule=None):
        """Save schedule to JSON file"""
        if schedule is None:
            schedule = self.schedule
        with open(self.schedule_file, 'w') as f:
            json.dump(schedule, f, indent=2)
    
    # ... (keep all your existing methods: get_current_task, get_previous_task, 
    # get_next_task, add_task, show_schedule, show_bejaia_tasks, show_blida_tasks, 
    # search_task, run_live_mode exactly as they are) ...
    def get_previous_task(self):
        now = datetime.datetime.now()
        current_time = now.strftime("%H:%M")
        current_day = now.strftime("%a").lower()
        
        past_tasks = []
        for task in self.schedule["tasks"]:
            task_time = task["time"]
            if task_time < current_time and current_day in task["days"]:
                past_tasks.append(task)
        
        if past_tasks:
            return max(past_tasks, key=lambda x: x["time"])
        return None
    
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
        
        days_order = ["sun", "mon", "tue", "wed", "thu", "fri", "sat"]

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

        finish = input("\npress 'Enter' to quit ")
    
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

    # LOCATION MANAGEMENT METHODS
    def add_location(self, name, description=""):
        """Add a new location"""
        new_location = {
            "id": len(self.schedule["locations"]) + 1,
            "name": name,
            "description": description,
            "processes": [],
            "created_at": datetime.datetime.now().isoformat()
        }
        self.schedule["locations"].append(new_location)
        self.save_schedule()
        print(f"✅ Location '{name}' added successfully!")
        return new_location
    
    def add_process(self, location_id, process_name, description=""):
        """Add a process to a location"""
        location = self.find_location_by_id(location_id)
        if not location:
            print("❌ Location not found!")
            return None
        
        new_process = {
            "id": len(location["processes"]) + 1,
            "name": process_name,
            "description": description,
            "documents": [],
            "created_at": datetime.datetime.now().isoformat()
        }
        location["processes"].append(new_process)
        self.save_schedule()
        print(f"✅ Process '{process_name}' added to location '{location['name']}'!")
        return new_process
    
    def add_document(self, location_id, process_id, document_name, description="", file_path=""):
        """Add a document to a process"""
        location = self.find_location_by_id(location_id)
        if not location:
            print("❌ Location not found!")
            return None
        
        process = self.find_process_by_id(location, process_id)
        if not process:
            print("❌ Process not found!")
            return None
        
        # Handle file copying if path is provided
        stored_file_path = ""
        if file_path and os.path.exists(file_path):
            # Copy file to documents directory
            filename = os.path.basename(file_path)
            destination = os.path.join(self.documents_dir, filename)
            
            # Handle duplicate filenames
            counter = 1
            name, ext = os.path.splitext(filename)
            while os.path.exists(destination):
                filename = f"{name}_{counter}{ext}"
                destination = os.path.join(self.documents_dir, filename)
                counter += 1
            
            shutil.copy2(file_path, destination)
            stored_file_path = destination
            print(f"📄 File copied to: {destination}")
        
        new_document = {
            "id": len(process["documents"]) + 1,
            "name": document_name,
            "description": description,
            "file_path": stored_file_path,
            "original_path": file_path,
            "file_size": os.path.getsize(stored_file_path) if stored_file_path else 0,
            "file_type": os.path.splitext(stored_file_path)[1] if stored_file_path else "",
            "created_at": datetime.datetime.now().isoformat(),
            "updated_at": datetime.datetime.now().isoformat()
        }
        process["documents"].append(new_document)
        self.save_schedule()
        print(f"✅ Document '{document_name}' added to process '{process['name']}'!")
        return new_document
    
    def find_location_by_id(self, location_id):
        """Find location by ID"""
        for location in self.schedule["locations"]:
            if location["id"] == location_id:
                return location
        return None
    
    def find_process_by_id(self, location, process_id):
        """Find process by ID within a location"""
        for process in location["processes"]:
            if process["id"] == process_id:
                return process
        return None
    
    def list_locations(self):
        """Display all locations"""
        if not self.schedule["locations"]:
            print("📌 No locations found. Add some locations first.")
            return
        
        print("\n" + "="*60)
        print("LOCATIONS")
        print("="*60)
        
        for location in self.schedule["locations"]:
            print(f"\n🏢 Location #{location['id']}: {location['name']}")
            print(f"   Description: {location['description']}")
            print(f"   Processes: {len(location['processes'])}")
            print(f"   Created: {location['created_at'][:10]}")
            print("-" * 40)
    
    def list_processes(self, location_id):
        """Display all processes in a location"""
        location = self.find_location_by_id(location_id)
        if not location:
            print("❌ Location not found!")
            return
        
        if not location["processes"]:
            print(f"📌 No processes found in location '{location['name']}'.")
            return
        
        print(f"\n" + "="*60)
        print(f"PROCESSES in {location['name']}")
        print("="*60)
        
        for process in location["processes"]:
            print(f"\n⚙️  Process #{process['id']}: {process['name']}")
            print(f"   Description: {process['description']}")
            print(f"   Documents: {len(process['documents'])}")
            print(f"   Created: {process['created_at'][:10]}")
            print("-" * 40)
    
    def list_documents(self, location_id, process_id):
        """Display all documents in a process"""
        location = self.find_location_by_id(location_id)
        if not location:
            print("❌ Location not found!")
            return
        
        process = self.find_process_by_id(location, process_id)
        if not process:
            print("❌ Process not found!")
            return
        
        if not process["documents"]:
            print(f"📌 No documents found in process '{process['name']}'.")
            return
        
        print(f"\n" + "="*60)
        print(f"DOCUMENTS in {process['name']} ({location['name']})")
        print("="*60)
        
        for document in process["documents"]:
            print(f"\n📄 Document #{document['id']}: {document['name']}")
            print(f"   Description: {document['description']}")
            if document["file_path"]:
                print(f"   File: {os.path.basename(document['file_path'])}")
                print(f"   Size: {document['file_size']} bytes")
                print(f"   Type: {document['file_type']}")
            else:
                print(f"   File: No file attached")
            print(f"   Created: {document['created_at'][:10]}")
            print("-" * 40)
    
    def open_document(self, location_id, process_id, document_id):
        """Open a document file"""
        location = self.find_location_by_id(location_id)
        if not location:
            print("❌ Location not found!")
            return
        
        process = self.find_process_by_id(location, process_id)
        if not process:
            print("❌ Process not found!")
            return
        
        document = None
        for doc in process["documents"]:
            if doc["id"] == document_id:
                document = doc
                break
        
        if not document:
            print("❌ Document not found!")
            return
        
        if not document["file_path"] or not os.path.exists(document["file_path"]):
            print("❌ File not found or no file attached!")
            return
        
        try:
            # Open file with default application
            if os.name == 'nt':  # Windows
                os.startfile(document["file_path"])
            elif os.name == 'posix':  # macOS, Linux
                os.system(f'open "{document["file_path"]}"' if sys.platform == "darwin" else f'xdg-open "{document["file_path"]}"')
            print(f"✅ Opening document: {document['name']}")
        except Exception as e:
            print(f"❌ Error opening file: {e}")

    def location_management(self):
        """Manage locations, processes, and documents"""
        while True:
            print("\n" + "="*50)
            print("LOCATION MANAGEMENT SYSTEM")
            print("="*50)
            print("1. List all locations")
            print("2. Add new location")
            print("3. Add process to location")
            print("4. Add document to process")
            print("5. View processes in location")
            print("6. View documents in process")
            print("7. Open document")
            print("8. Back to main menu")
            
            choice = input("\nChoose an option (1-8): ").strip()
            
            if choice == "1":
                self.list_locations()
            
            elif choice == "2":
                name = input("Enter location name: ").strip()
                if not name:
                    print("❌ Location name cannot be empty!")
                    continue
                description = input("Enter location description (optional): ").strip()
                self.add_location(name, description)
            
            elif choice == "3":
                self.list_locations()
                if not self.schedule["locations"]:
                    continue
                
                try:
                    loc_id = int(input("Enter location ID: ").strip())
                    process_name = input("Enter process name: ").strip()
                    if not process_name:
                        print("❌ Process name cannot be empty!")
                        continue
                    description = input("Enter process description (optional): ").strip()
                    self.add_process(loc_id, process_name, description)
                except ValueError:
                    print("❌ Please enter a valid number!")
            
            elif choice == "4":
                self.list_locations()
                if not self.schedule["locations"]:
                    continue
                
                try:
                    loc_id = int(input("Enter location ID: ").strip())
                    location = self.find_location_by_id(loc_id)
                    if not location:
                        print("❌ Location not found!")
                        continue
                    
                    self.list_processes(loc_id)
                    if not location["processes"]:
                        continue
                    
                    proc_id = int(input("Enter process ID: ").strip())
                    doc_name = input("Enter document name: ").strip()
                    if not doc_name:
                        print("❌ Document name cannot be empty!")
                        continue
                    description = input("Enter document description (optional): ").strip()
                    file_path = input("Enter file path (optional): ").strip()
                    
                    self.add_document(loc_id, proc_id, doc_name, description, file_path)
                except ValueError:
                    print("❌ Please enter valid numbers!")
            
            elif choice == "5":
                self.list_locations()
                if not self.schedule["locations"]:
                    continue
                
                try:
                    loc_id = int(input("Enter location ID: ").strip())
                    self.list_processes(loc_id)
                except ValueError:
                    print("❌ Please enter a valid number!")
            
            elif choice == "6":
                self.list_locations()
                if not self.schedule["locations"]:
                    continue
                
                try:
                    loc_id = int(input("Enter location ID: ").strip())
                    location = self.find_location_by_id(loc_id)
                    if not location:
                        print("❌ Location not found!")
                        continue
                    
                    self.list_processes(loc_id)
                    if not location["processes"]:
                        continue
                    
                    proc_id = int(input("Enter process ID: ").strip())
                    self.list_documents(loc_id, proc_id)
                except ValueError:
                    print("❌ Please enter valid numbers!")
            
            elif choice == "7":
                self.list_locations()
                if not self.schedule["locations"]:
                    continue
                
                try:
                    loc_id = int(input("Enter location ID: ").strip())
                    location = self.find_location_by_id(loc_id)
                    if not location:
                        print("❌ Location not found!")
                        continue
                    
                    self.list_processes(loc_id)
                    if not location["processes"]:
                        continue
                    
                    proc_id = int(input("Enter process ID: ").strip())
                    process = self.find_process_by_id(location, proc_id)
                    if not process:
                        print("❌ Process not found!")
                        continue
                    
                    self.list_documents(loc_id, proc_id)
                    if not process["documents"]:
                        continue
                    
                    doc_id = int(input("Enter document ID: ").strip())
                    self.open_document(loc_id, proc_id, doc_id)
                except ValueError:
                    print("❌ Please enter valid numbers!")
            
            elif choice == "8":
                break
            
            else:
                print("Invalid choice. Please try again.")

def main():
    app = ScheduleApp()
    
    while True:
        print("\n" + "="*50)
        print("SCHEDULE APP - What should I do now?")
        print("="*50)
        print("1. What should I do now?")
        print("2. Show full schedule")
        print("3. What to not forget, before going to Bejaia!")
        print("4. What to not forget, before going to Blida!")
        print("5. Add new task")
        print("6. Search a task")
        print("7. Live mode (continuous updates)")
        print("8. Location Management")
        print("9. Exit")
        
        choice = input("\nChoose an option (1-9): ").strip()
        
        if choice == "1":
            current = app.get_current_task()
            next_task = app.get_next_task()
            previous_task = app.get_previous_task()
            
            print(f"\nCurrent time: {datetime.datetime.now().strftime('%H:%M on %A')}")
            print("-" * 30)
            
            if current:
                print(f"✅ NOW: {current['task']}")
            else:
                print("✅ No specific task scheduled for this time")
            
            if next_task:
                print(f"⏭️  NEXT: {next_task['task']} at {next_task['time']}")
            
            if previous_task: 
                print(f"Previous task way--------->{previous_task['task']} at {previous_task['time']}")
        
        elif choice == "2":
            app.show_schedule()

        elif choice == "3": 
            app.show_bejaia_tasks()
        
        elif choice == "4": 
            app.show_blida_tasks()

        elif choice == "5":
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
        
        elif choice == "6": 
            app.search_task()
            
        elif choice == "7":
            app.run_live_mode()
        
        elif choice == "8":
            app.location_management()
        
        elif choice == "9":
            print("Goodbye!")
            break
        
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()