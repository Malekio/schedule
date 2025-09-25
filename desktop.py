import datetime
import time
import json
import os
import tkinter as tk
from tkinter import ttk, messagebox

class SimpleScheduleApp:
    def __init__(self, schedule_file="schedule.json"):
        self.schedule_file = schedule_file
        self.schedule = self.load_schedule()
        self.live_mode = False
        self.setup_gui()
        
    def load_schedule(self):
        """Load schedule from JSON file or create default if not exists"""
        if os.path.exists(self.schedule_file):
            try:
                with open(self.schedule_file, 'r') as f:
                    return json.load(f)
            except:
                print("Error loading schedule file. Creating default schedule.")
        
        default_schedule = {"tasks": []}
        self.save_schedule(default_schedule)
        return default_schedule
        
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
        
        today_tasks = [task for task in self.schedule["tasks"] if current_day in task["days"]]
        
        if not today_tasks:
            return None
        
        today_tasks.sort(key=lambda x: x["time"])
        
        current_task = None
        for task in today_tasks:
            if task["time"] <= current_time:
                current_task = task
            else:
                break
        
        if current_task is None:
            yesterday = (now - datetime.timedelta(days=1)).strftime("%a").lower()
            yesterday_tasks = [task for task in self.schedule["tasks"] if yesterday in task["days"]]
            if yesterday_tasks:
                yesterday_tasks.sort(key=lambda x: x["time"])
                current_task = yesterday_tasks[-1]
        else:
            task_index = today_tasks.index(current_task)
            if task_index == len(today_tasks) - 1:
                yesterday = (now - datetime.timedelta(days=1)).strftime("%a").lower()
                yesterday_tasks = [task for task in self.schedule["tasks"] if yesterday in task["days"]]
                if yesterday_tasks:
                    yesterday_tasks.sort(key=lambda x: x["time"])
                    last_yesterday_task = yesterday_tasks[-1]
                    if last_yesterday_task["time"] > current_task["time"]:
                        current_task = last_yesterday_task
        
        return current_task

    def get_previous_task(self):
        """Get the most recent previous task, handling overnight tasks"""
        now = datetime.datetime.now()
        current_time = now.strftime("%H:%M")
        current_day = now.strftime("%a").lower()
        
        all_recent_tasks = []
        
        for days_back in [1, 0]:
            day = (now - datetime.timedelta(days=days_back)).strftime("%a").lower()
            day_tasks = [task for task in self.schedule["tasks"] if day in task["days"]]
            for task in day_tasks:
                if days_back == 1:
                    adjusted_time = str(int(task["time"][:2]) + 24) + task["time"][2:]
                    all_recent_tasks.append({
                        "original_task": task,
                        "adjusted_time": adjusted_time,
                        "is_yesterday": True
                    })
                else:
                    all_recent_tasks.append({
                        "original_task": task,
                        "adjusted_time": task["time"],
                        "is_yesterday": False
                    })
        
        if not all_recent_tasks:
            return None
        
        all_recent_tasks.sort(key=lambda x: x["adjusted_time"])
        
        current_hour = int(current_time[:2])
        if current_hour < 6:
            adjusted_current_time = str(current_hour + 24) + current_time[2:]
        else:
            adjusted_current_time = current_time
        
        previous_task = None
        for task_info in all_recent_tasks:
            if task_info["adjusted_time"] < adjusted_current_time:
                previous_task = task_info["original_task"]
            else:
                break
    
        return previous_task
    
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
        self.schedule["tasks"].sort(key=lambda x: x["time"])
        self.save_schedule()
    
    def setup_gui(self):
        """Setup modern and simple GUI"""
        self.root = tk.Tk()
        self.root.title("Simple Schedule App")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f8f9fa')
        
        # Modern color scheme
        self.colors = {
            'primary': '#007bff',
            'secondary': '#6c757d',
            'success': '#28a745',
            'info': '#17a2b8',
            'warning': '#ffc107',
            'light': '#f8f9fa',
            'dark': '#343a40',
            'card_bg': '#ffffff'
        }
        
        self.create_header()
        self.create_current_task_display()
        self.create_control_panel()
        self.create_schedule_display()
        
        self.update_display()
        self.start_periodic_updates()
    
    def create_header(self):
        """Create the header section"""
        header_frame = tk.Frame(self.root, bg=self.colors['primary'], height=100)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # App title
        title_label = tk.Label(header_frame, text="⏰ Simple Schedule App", 
                              font=('Arial', 24, 'bold'), 
                              bg=self.colors['primary'], fg='white')
        title_label.pack(side=tk.LEFT, padx=30, pady=30)
        
        # Current time
        self.time_label = tk.Label(header_frame, text="", 
                                  font=('Arial', 14), 
                                  bg=self.colors['primary'], fg='white')
        self.time_label.pack(side=tk.RIGHT, padx=30, pady=30)
    
    def create_current_task_display(self):
        """Create the main current task display"""
        main_frame = tk.Frame(self.root, bg=self.colors['light'])
        main_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # Current task card
        current_card = tk.Frame(main_frame, bg=self.colors['card_bg'], relief='raised', bd=2)
        current_card.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(current_card, text="🎯 WHAT SHOULD I DO NOW?", 
                font=('Arial', 16, 'bold'), bg=self.colors['card_bg'], 
                fg=self.colors['primary']).pack(pady=(15, 5))
        
        self.current_task_label = tk.Label(current_card, text="Loading...", 
                                         font=('Arial', 18), bg=self.colors['card_bg'], 
                                         fg=self.colors['success'], wraplength=800)
        self.current_task_label.pack(pady=10)
        
        # Next task info
        next_frame = tk.Frame(main_frame, bg=self.colors['light'])
        next_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.next_task_label = tk.Label(next_frame, text="", font=('Arial', 12), 
                                      bg=self.colors['light'], fg=self.colors['info'])
        self.next_task_label.pack()
    
    def create_control_panel(self):
        """Create the control button panel"""
        control_frame = tk.Frame(self.root, bg=self.colors['light'])
        control_frame.pack(fill=tk.X, padx=20, pady=10)
        
        buttons = [
            ("1. 🔄 What should I do now?", self.update_display, self.colors['primary']),
            ("2. 📅 Show full schedule", self.show_full_schedule, self.colors['success']),
            ("3. ➕ Add new task", self.add_task_dialog, '#28a745'),
            ("4. ⚡ Live mode", self.toggle_live_mode, '#dc3545'),
            ("5. ❌ Exit", self.root.quit, '#6c757d')
        ]
        
        for i, (text, command, color) in enumerate(buttons):
            btn = tk.Button(control_frame, text=text, command=command,
                          bg=color, fg='white', font=('Arial', 12, 'bold'),
                          relief='flat', bd=0, padx=20, pady=12, width=20)
            btn.pack(side=tk.LEFT, padx=5, pady=5)
            
            # Add hover effect
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg=self.darken_color(b.cget('bg'))))
            btn.bind("<Leave>", lambda e, b=btn, c=color: b.configure(bg=c))
    
    def create_schedule_display(self):
        """Create the schedule display section with visual calendar"""
        display_frame = tk.Frame(self.root, bg=self.colors['light'])
        display_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Schedule title
        title_label = tk.Label(display_frame, text="📅 FULL SCHEDULE", 
                             font=('Arial', 16, 'bold'), bg=self.colors['light'],
                             fg=self.colors['dark'])
        title_label.pack(pady=(0, 10))
        
        # Create a canvas with scrollbar for the schedule
        canvas_frame = tk.Frame(display_frame, bg=self.colors['light'])
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(canvas_frame, bg=self.colors['light'], highlightthickness=0)
        scrollbar = tk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        scrollable_frame = tk.Frame(self.canvas, bg=self.colors['light'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Mouse wheel scrolling
        self.canvas.bind("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        
        self.schedule_frame = scrollable_frame
    
    def darken_color(self, color):
        """Darken color for hover effect"""
        r = int(color[1:3], 16)
        g = int(color[3:5], 16)
        b = int(color[5:7], 16)
        
        r = max(0, r - 30)
        g = max(0, g - 30)
        b = max(0, b - 30)
        
        return f'#{r:02x}{g:02x}{b:02x}'
    
    def update_display(self):
        """Update the display with current information"""
        current_time = datetime.datetime.now().strftime('%H:%M on %A, %B %d')
        self.time_label.config(text=f"⏰ {current_time}")
        
        current_task = self.get_current_task()
        next_task = self.get_next_task()
        
        # Update current task
        if current_task:
            self.current_task_label.config(text=f"✅ {current_task['task']}\n⏰ Started at: {current_task['time']}")
        else:
            self.current_task_label.config(text="✅ No specific task scheduled for this time\nEnjoy your free time!")
        
        # Update next task
        if next_task:
            # Calculate time until next task
            next_time = datetime.datetime.strptime(next_task['time'], '%H:%M')
            current_time_obj = datetime.datetime.strptime(datetime.datetime.now().strftime('%H:%M'), '%H:%M')
            time_diff = next_time - current_time_obj
            hours, remainder = divmod(time_diff.seconds, 3600)
            minutes = remainder // 60
            
            time_until = f"in {hours}h {minutes}m" if hours > 0 else f"in {minutes}m"
            self.next_task_label.config(text=f"⏭️ Next: {next_task['task']} at {next_task['time']} ({time_until})")
        else:
            self.next_task_label.config(text="⏭️ No more tasks scheduled for today")
    
    def show_full_schedule(self):
        """Display full schedule in a visual calendar format"""
        # Clear previous schedule display
        for widget in self.schedule_frame.winfo_children():
            widget.destroy()
        
        days_order = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
        day_names = {
            "mon": "MONDAY", "tue": "TUESDAY", "wed": "WEDNESDAY",
            "thu": "THURSDAY", "fri": "FRIDAY", "sat": "SATURDAY", "sun": "SUNDAY"
        }
        
        today = datetime.datetime.now().strftime("%a").lower()
        
        for day in days_order:
            day_tasks = [t for t in self.schedule["tasks"] if day in t["days"]]
            
            # Create day card
            day_card = tk.Frame(self.schedule_frame, bg=self.colors['card_bg'], 
                              relief='solid', bd=1, padx=15, pady=10)
            day_card.pack(fill=tk.X, padx=10, pady=5)
            
            # Day header - highlight today
            if day == today:
                day_header = tk.Frame(day_card, bg=self.colors['primary'])
                day_header.pack(fill=tk.X)
                day_label = tk.Label(day_header, text=f"📅 {day_names[day]} • TODAY", 
                                   font=('Arial', 14, 'bold'), bg=self.colors['primary'], 
                                   fg='white', padx=10, pady=8)
                day_label.pack(fill=tk.X)
            else:
                day_header = tk.Frame(day_card, bg='#e9ecef')
                day_header.pack(fill=tk.X)
                day_label = tk.Label(day_header, text=f"📅 {day_names[day]}", 
                                   font=('Arial', 12, 'bold'), bg='#e9ecef', 
                                   fg=self.colors['dark'], padx=10, pady=6)
                day_label.pack(fill=tk.X)
            
            # Tasks for this day
            if day_tasks:
                tasks_frame = tk.Frame(day_card, bg=self.colors['card_bg'])
                tasks_frame.pack(fill=tk.X, padx=5, pady=5)
                
                for i, task in enumerate(day_tasks):
                    task_frame = tk.Frame(tasks_frame, bg=self.colors['card_bg'])
                    task_frame.pack(fill=tk.X, pady=2)
                    
                    # Time badge
                    time_badge = tk.Label(task_frame, text=f"⏰ {task['time']}", 
                                        font=('Arial', 10, 'bold'), bg=self.colors['info'], 
                                        fg='white', padx=8, pady=2)
                    time_badge.pack(side=tk.LEFT, padx=(0, 10))
                    
                    # Task description
                    task_label = tk.Label(task_frame, text=task['task'], 
                                        font=('Arial', 11), bg=self.colors['card_bg'],
                                        fg=self.colors['dark'], justify=tk.LEFT, anchor='w')
                    task_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
            else:
                no_tasks_label = tk.Label(day_card, text="No tasks scheduled", 
                                        font=('Arial', 10), bg=self.colors['card_bg'],
                                        fg=self.colors['secondary'], pady=10)
                no_tasks_label.pack()
        
        # Update canvas scrollregion
        self.schedule_frame.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        
        # Scroll to top
        self.canvas.yview_moveto(0.0)
    
    def start_periodic_updates(self):
        """Start periodic display updates"""
        self.update_display()
        interval = 5000 if self.live_mode else 30000
        self.root.after(interval, self.start_periodic_updates)
    
    def add_task_dialog(self):
        """Modern add task dialog"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add New Task")
        dialog.geometry("400x400")
        dialog.configure(bg='white')
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (dialog.winfo_screenheight() // 2) - (400 // 2)
        dialog.geometry(f"400x400+{x}+{y}")
        
        tk.Label(dialog, text="➕ Add New Task", font=('Arial', 18, 'bold'), 
                bg='white', fg=self.colors['primary']).pack(pady=20)
        
        # Time input
        time_frame = tk.Frame(dialog, bg='white')
        time_frame.pack(fill=tk.X, padx=30, pady=10)
        
        tk.Label(time_frame, text="Time (HH:MM):", font=('Arial', 11, 'bold'), 
                bg='white').pack(anchor=tk.W)
        time_entry = tk.Entry(time_frame, font=('Arial', 12), relief='solid', bd=1)
        time_entry.pack(fill=tk.X, pady=5)
        time_entry.insert(0, "09:00")
        
        # Task input
        task_frame = tk.Frame(dialog, bg='white')
        task_frame.pack(fill=tk.X, padx=30, pady=10)
        
        tk.Label(task_frame, text="Task Description:", font=('Arial', 11, 'bold'), 
                bg='white').pack(anchor=tk.W)
        task_entry = tk.Text(task_frame, height=3, font=('Arial', 11), 
                           relief='solid', bd=1)
        task_entry.pack(fill=tk.X, pady=5)
        
        # Days selection
        days_frame = tk.Frame(dialog, bg='white')
        days_frame.pack(fill=tk.X, padx=30, pady=10)
        
        tk.Label(days_frame, text="Select Days:", font=('Arial', 11, 'bold'), 
                bg='white').pack(anchor=tk.W)
        
        days_vars = {}
        days_list = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
        day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        
        days_check_frame = tk.Frame(days_frame, bg='white')
        days_check_frame.pack(fill=tk.X, pady=5)
        
        for i, (day, day_name) in enumerate(zip(days_list, day_names)):
            var = tk.BooleanVar()
            chk = tk.Checkbutton(days_check_frame, text=day_name, variable=var,
                               bg='white', font=('Arial', 10))
            chk.grid(row=i, column=0, sticky=tk.W, padx=5, pady=2)
            days_vars[day] = var
        
        # Buttons
        btn_frame = tk.Frame(dialog, bg='white')
        btn_frame.pack(fill=tk.X, padx=30, pady=20)
        
        def save_task():
            time_str = time_entry.get().strip()
            task_str = task_entry.get(1.0, tk.END).strip()
            selected_days = [day for day, var in days_vars.items() if var.get()]
            
            if not time_str or not task_str or not selected_days:
                messagebox.showerror("Error", "Please fill in all fields")
                return
            
            self.add_task(time_str, task_str, selected_days)
            messagebox.showinfo("Success", "Task added successfully!")
            self.update_display()
            dialog.destroy()
        
        tk.Button(btn_frame, text="💾 Save Task", command=save_task,
                 bg=self.colors['success'], fg='white', font=('Arial', 12, 'bold'),
                 relief='flat', padx=20, pady=8).pack(side=tk.RIGHT, padx=5)
        
        tk.Button(btn_frame, text="❌ Cancel", command=dialog.destroy,
                 bg=self.colors['secondary'], fg='white', font=('Arial', 12),
                 relief='flat', padx=20, pady=8).pack(side=tk.RIGHT)
    
    def toggle_live_mode(self):
        """Toggle live mode on/off"""
        self.live_mode = not self.live_mode
        status = "ON" if self.live_mode else "OFF"
        color = "green" if self.live_mode else "red"
        
        messagebox.showinfo("Live Mode", f"Live mode is now {status}\nUpdates every 5 seconds" if self.live_mode else "Live mode is now OFF\nUpdates every 30 seconds")
        
        # Force immediate update
        self.update_display()
    
    def run(self):
        """Start the application"""
        self.root.mainloop()

def main():
    app = SimpleScheduleApp()
    app.run()

if __name__ == "__main__":
    main()