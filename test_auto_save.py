#!/usr/bin/env python3
"""
Test script to demonstrate the new auto-save functionality for LinkedIn jobs.
This script simulates the scenario where questions can't be auto-answered.
"""

import json
import os
import time

def test_auto_save_functionality():
    """Test the auto-save functionality"""
    print("🧪 Testing Auto-Save Functionality")
    print("=" * 50)
    
    # Check if user_data.json exists
    data_file = os.path.join("config", "user_data.json")
    if not os.path.exists(data_file):
        print("❌ user_data.json not found!")
        print("💡 Please run 'python3 tools/update_personal_info.py' first")
        return
    
    # Load current data
    try:
        with open(data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"❌ Error loading user data: {e}")
        return
    
    # Simulate adding some unanswered questions
    print("📝 Simulating unanswered questions...")
    
    if "unanswered_questions" not in data:
        data["unanswered_questions"] = {}
    
    # Add some test questions
    test_questions = [
        {
            "question": "What is your expected salary for this role?",
            "type": "text",
            "field_id": "salary_expectation",
            "options": [],
            "count": 1,
            "first_seen": time.strftime("%Y-%m-%d %H:%M:%S"),
            "last_seen": time.strftime("%Y-%m-%d %H:%M:%S")
        },
        {
            "question": "How many years of experience do you have with React?",
            "type": "select",
            "field_id": "react_experience",
            "options": ["0-1 years", "1-3 years", "3-5 years", "5+ years"],
            "count": 1,
            "first_seen": time.strftime("%Y-%m-%d %H:%M:%S"),
            "last_seen": time.strftime("%Y-%m-%d %H:%M:%S")
        },
        {
            "question": "Please describe your experience with microservices architecture.",
            "type": "textarea",
            "field_id": "microservices_experience",
            "options": [],
            "count": 1,
            "first_seen": time.strftime("%Y-%m-%d %H:%M:%S"),
            "last_seen": time.strftime("%Y-%m-%d %H:%M:%S")
        }
    ]
    
    for i, question in enumerate(test_questions):
        question_key = f"test_question_{i}_{int(time.time())}"
        data["unanswered_questions"][question_key] = question
        print(f"    ✅ Added: '{question['question']}'")
    
    # Simulate saving a job for later
    print("\n💾 Simulating job save for later...")
    
    if "saved_jobs" not in data:
        data["saved_jobs"] = {}
    
    # Add a test saved job
    test_job = {
        "title": "Senior Software Engineer - Full Stack",
        "company": "TechCorp Inc.",
        "url": "https://linkedin.com/jobs/view/123456789",
        "questions_needed": [
            "What is your expected salary for this role?",
            "How many years of experience do you have with React?",
            "Please describe your experience with microservices architecture."
        ],
        "saved_date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "status": "pending_answers"
    }
    
    job_key = f"test_job_{int(time.time())}"
    data["saved_jobs"][job_key] = test_job
    print(f"    ✅ Saved job: '{test_job['title']}' at {test_job['company']}")
    
    # Save the updated data
    try:
        with open(data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print("\n✅ Test data saved successfully!")
    except Exception as e:
        print(f"❌ Error saving test data: {e}")
        return
    
    # Show current status
    print("\n📊 Current Status:")
    print(f"   Unanswered questions: {len(data['unanswered_questions'])}")
    print(f"   Saved jobs: {len(data['saved_jobs'])}")
    
    print("\n🔧 Next Steps:")
    print("1. View unanswered questions: python3 tools/manage_questions.py")
    print("2. Answer questions: python3 tools/answer_questions.py")
    print("3. Manage saved jobs: python3 tools/manage_saved_jobs.py")
    print("4. Run LinkedIn auto-apply: python3 run_linkedin_apply.py --headed --max-jobs 2")

if __name__ == "__main__":
    test_auto_save_functionality() 