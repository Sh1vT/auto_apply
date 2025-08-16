#!/usr/bin/env python3
"""
Tool to view and manage unanswered questions from LinkedIn job applications.
"""

import json
import os

def view_unanswered_questions():
    """View all unanswered questions"""
    questions_file = os.path.join("config", "unanswered_questions.json")
    
    if not os.path.exists(questions_file):
        print("❌ No unanswered questions file found.")
        print("💡 This means either:")
        print("   - You haven't run any job applications yet")
        print("   - All questions were answered successfully")
        return
    
    try:
        with open(questions_file, 'r', encoding='utf-8') as f:
            questions = json.load(f)
        
        if not questions:
            print("✅ No unanswered questions found!")
            return
        
        print("❓ Unanswered Questions from Job Applications")
        print("=" * 60)
        print(f"Total questions: {len(questions)}")
        print()
        
        for i, (key, question_data) in enumerate(questions.items(), 1):
            print(f"{i}. Question: {question_data['question']}")
            print(f"   Type: {question_data['type']}")
            if question_data.get('options'):
                print(f"   Options: {', '.join(question_data['options'])}")
            print(f"   First seen: {question_data['first_seen']}")
            print(f"   Encountered: {question_data['count']} times")
            print(f"   Field selector: {question_data['field_selector']}")
            print()
        
        # Show statistics
        question_types = {}
        for q in questions.values():
            q_type = q['type']
            question_types[q_type] = question_types.get(q_type, 0) + 1
        
        print("📊 Statistics:")
        for q_type, count in question_types.items():
            print(f"   {q_type}: {count} questions")
        
        print(f"\n💡 To answer these questions, run:")
        print(f"   python3 tools/update_personal_info.py")
        
    except Exception as e:
        print(f"❌ Error reading questions file: {e}")

def clear_unanswered_questions():
    """Clear all unanswered questions (use with caution)"""
    questions_file = os.path.join("config", "unanswered_questions.json")
    
    if not os.path.exists(questions_file):
        print("❌ No unanswered questions file found.")
        return
    
    confirm = input("⚠️ Are you sure you want to clear ALL unanswered questions? (yes/no): ").lower().strip()
    if confirm == "yes":
        try:
            os.remove(questions_file)
            print("✅ Cleared all unanswered questions.")
        except Exception as e:
            print(f"❌ Error clearing questions: {e}")
    else:
        print("❌ Operation cancelled.")

def main():
    print("🔍 Unanswered Questions Manager")
    print("=" * 40)
    print("1. View unanswered questions")
    print("2. Clear all questions")
    print("3. Exit")
    
    choice = input("\nChoose an option (1-3): ").strip()
    
    if choice == "1":
        view_unanswered_questions()
    elif choice == "2":
        clear_unanswered_questions()
    elif choice == "3":
        print("👋 Goodbye!")
    else:
        print("❌ Invalid choice. Please try again.")

if __name__ == "__main__":
    main() 