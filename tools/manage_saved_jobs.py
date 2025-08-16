#!/usr/bin/env python3
"""
Tool to manage saved jobs from LinkedIn applications that were closed due to unanswered questions.
"""

import json
import os
import webbrowser
from datetime import datetime

def load_user_data():
    """Load user data from the shared config file"""
    data_file = os.path.join("config", "user_data.json")
    try:
        if os.path.exists(data_file):
            with open(data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            print("❌ user_data.json not found!")
            print("💡 Please run 'python3 tools/update_personal_info.py' first to create the data file.")
            return None
    except Exception as e:
        print(f"⚠️ Could not load user data: {e}")
        return None

def save_user_data(data):
    """Save user data to the shared config file"""
    data_file = os.path.join("config", "user_data.json")
    try:
        os.makedirs(os.path.dirname(data_file), exist_ok=True)
        with open(data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"⚠️ Could not save user data: {e}")
        return False

def view_saved_jobs():
    """View all saved jobs"""
    data = load_user_data()
    if not data:
        return
    
    saved_jobs = data.get("saved_jobs", {})
    
    if not saved_jobs:
        print("✅ No saved jobs found!")
        print("💡 This means either:")
        print("   - You haven't encountered any jobs with unanswered questions yet")
        print("   - All saved jobs have been processed")
        return
    
    print("💾 Saved Jobs (Pending Answers)")
    print("=" * 60)
    print(f"Total saved jobs: {len(saved_jobs)}")
    print()
    
    for i, (key, job_data) in enumerate(saved_jobs.items(), 1):
        print(f"{i}. {job_data['title']}")
        print(f"   Company: {job_data['company']}")
        print(f"   Saved: {job_data['saved_date']}")
        print(f"   Status: {job_data['status']}")
        print(f"   Questions needed: {len(job_data['questions_needed'])}")
        
        # Show the questions that need answers
        if job_data['questions_needed']:
            print("   Questions:")
            for j, question in enumerate(job_data['questions_needed'], 1):
                print(f"     {j}. {question}")
        
        print(f"   URL: {job_data['url']}")
        print()

def open_job_in_browser():
    """Open a specific saved job in the browser"""
    data = load_user_data()
    if not data:
        return
    
    saved_jobs = data.get("saved_jobs", {})
    
    if not saved_jobs:
        print("❌ No saved jobs to open")
        return
    
    # Show available jobs
    print("💾 Available Saved Jobs:")
    print("-" * 40)
    
    job_keys = list(saved_jobs.keys())
    for i, key in enumerate(job_keys, 1):
        job = saved_jobs[key]
        print(f"{i}. {job['title']} at {job['company']}")
    
    try:
        choice = int(input(f"\nChoose a job to open (1-{len(job_keys)}): ")) - 1
        if 0 <= choice < len(job_keys):
            selected_key = job_keys[choice]
            selected_job = saved_jobs[selected_key]
            
            print(f"🌐 Opening {selected_job['title']} at {selected_job['company']}...")
            webbrowser.open(selected_job['url'])
            
            # Update status to "viewed"
            selected_job['status'] = 'viewed'
            selected_job['last_viewed'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            if save_user_data(data):
                print("✅ Job status updated to 'viewed'")
            else:
                print("⚠️ Could not update job status")
        else:
            print("❌ Invalid choice")
    except ValueError:
        print("❌ Please enter a valid number")

def mark_job_as_applied():
    """Mark a saved job as applied to"""
    data = load_user_data()
    if not data:
        return
    
    saved_jobs = data.get("saved_jobs", {})
    
    if not saved_jobs:
        print("❌ No saved jobs to mark")
        return
    
    # Show available jobs
    print("💾 Available Saved Jobs:")
    print("-" * 40)
    
    job_keys = list(saved_jobs.keys())
    for i, key in enumerate(job_keys, 1):
        job = saved_jobs[key]
        print(f"{i}. {job['title']} at {job['company']}")
    
    try:
        choice = int(input(f"\nChoose a job to mark as applied (1-{len(job_keys)}): ")) - 1
        if 0 <= choice < len(job_keys):
            selected_key = job_keys[choice]
            selected_job = saved_jobs[selected_key]
            
            print(f"✅ Marking {selected_job['title']} at {selected_job['company']} as applied...")
            
            # Update status
            selected_job['status'] = 'applied'
            selected_job['applied_date'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            if save_user_data(data):
                print("✅ Job marked as applied!")
            else:
                print("⚠️ Could not update job status")
        else:
            print("❌ Invalid choice")
    except ValueError:
        print("❌ Please enter a valid number")

def remove_saved_job():
    """Remove a saved job from the list"""
    data = load_user_data()
    if not data:
        return
    
    saved_jobs = data.get("saved_jobs", {})
    
    if not saved_jobs:
        print("❌ No saved jobs to remove")
        return
    
    # Show available jobs
    print("💾 Available Saved Jobs:")
    print("-" * 40)
    
    job_keys = list(saved_jobs.keys())
    for i, key in enumerate(job_keys, 1):
        job = saved_jobs[key]
        print(f"{i}. {job['title']} at {job['company']}")
    
    try:
        choice = int(input(f"\nChoose a job to remove (1-{len(job_keys)}): ")) - 1
        if 0 <= choice < len(job_keys):
            selected_key = job_keys[choice]
            selected_job = saved_jobs[selected_key]
            
            confirm = input(f"⚠️ Are you sure you want to remove '{selected_job['title']}' at {selected_job['company']}? (yes/no): ").lower().strip()
            if confirm == "yes":
                del saved_jobs[selected_key]
                
                if save_user_data(data):
                    print("✅ Job removed successfully!")
                else:
                    print("⚠️ Could not remove job")
            else:
                print("❌ Operation cancelled")
        else:
            print("❌ Invalid choice")
    except ValueError:
        print("❌ Please enter a valid number")

def clear_all_saved_jobs():
    """Clear all saved jobs"""
    data = load_user_data()
    if not data:
        return
    
    saved_jobs = data.get("saved_jobs", {})
    
    if not saved_jobs:
        print("❌ No saved jobs to clear")
        return
    
    confirm = input(f"⚠️ Are you sure you want to clear ALL {len(saved_jobs)} saved jobs? (yes/no): ").lower().strip()
    if confirm == "yes":
        data["saved_jobs"] = {}
        
        if save_user_data(data):
            print("✅ All saved jobs cleared successfully!")
        else:
            print("⚠️ Could not clear saved jobs")
    else:
        print("❌ Operation cancelled")

def main():
    print("💾 Saved Jobs Manager")
    print("=" * 40)
    print("1. View saved jobs")
    print("2. Open job in browser")
    print("3. Mark job as applied")
    print("4. Remove saved job")
    print("5. Clear all saved jobs")
    print("6. Exit")
    
    choice = input("\nChoose an option (1-6): ").strip()
    
    if choice == "1":
        view_saved_jobs()
    elif choice == "2":
        open_job_in_browser()
    elif choice == "3":
        mark_job_as_applied()
    elif choice == "4":
        remove_saved_job()
    elif choice == "5":
        clear_all_saved_jobs()
    elif choice == "6":
        print("👋 Goodbye!")
    else:
        print("❌ Invalid choice. Please try again.")

if __name__ == "__main__":
    main() 