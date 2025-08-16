#!/usr/bin/env python3
"""
Simple tool to answer saved questions from LinkedIn job applications.
Answers are saved and used for future auto-filling.
"""

import json
import os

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

def answer_questions():
    """Answer saved questions from job applications"""
    print("❓ Answer Saved Questions from Job Applications")
    print("=" * 60)
    
    # Load user data
    data = load_user_data()
    if not data:
        return
    
    # Load unanswered questions
    unanswered_questions = data.get("unanswered_questions", {})
    
    if not unanswered_questions:
        print("✅ No unanswered questions found!")
        print("💡 This means either:")
        print("   - You haven't run any job applications yet")
        print("   - All questions were answered successfully")
        return
    
    print(f"Found {len(unanswered_questions)} unanswered questions:")
    print()
    
    # Initialize question mappings if it doesn't exist
    if "question_mappings" not in data:
        data["question_mappings"] = {}
    
    total_answered = 0
    
    # Process each question
    for key, question_data in list(unanswered_questions.items()):
        print(f"Question: {question_data['question']}")
        print(f"Type: {question_data['type']}")
        if question_data.get('options'):
            print(f"Options: {', '.join(question_data['options'])}")
        print(f"Seen {question_data['count']} times")
        print()
        
        # Get answer from user
        answer = input("Your answer (or press Enter to skip): ").strip()
        
        if answer:
            # Add to question mappings
            data["question_mappings"][question_data['question']] = answer
            print(f"    ✅ Answer saved: '{question_data['question']}' -> '{answer}'")
            
            # Remove from unanswered questions
            del unanswered_questions[key]
            total_answered += 1
        else:
            print(f"    ⏭️ Skipped")
        
        print("-" * 50)
    
    # Save updated data
    if save_user_data(data):
        print(f"\n🎉 Completed! Answered {total_answered} questions.")
        print(f"📝 {len(data['question_mappings'])} total question-answer pairs saved.")
        print(f"❓ {len(unanswered_questions)} questions remaining.")
        
        if total_answered > 0:
            print(f"\n💡 These answers will now be used to auto-fill similar questions in future job applications!")
    else:
        print("❌ Failed to save answers.")

def view_saved_answers():
    """View all saved question-answer pairs"""
    data = load_user_data()
    if not data:
        return
    
    question_mappings = data.get("question_mappings", {})
    
    if not question_mappings:
        print("❌ No saved answers found!")
        return
    
    print("📝 Saved Question-Answer Pairs")
    print("=" * 50)
    print(f"Total saved: {len(question_mappings)}")
    print()
    
    for i, (question, answer) in enumerate(question_mappings.items(), 1):
        print(f"{i}. Question: {question}")
        print(f"   Answer: {answer}")
        print()

def main():
    print("❓ LinkedIn Job Questions Answer Tool")
    print("=" * 40)
    print("1. Answer saved questions")
    print("2. View saved answers")
    print("3. Exit")
    
    choice = input("\nChoose an option (1-3): ").strip()
    
    if choice == "1":
        answer_questions()
    elif choice == "2":
        view_saved_answers()
    elif choice == "3":
        print("👋 Goodbye!")
    else:
        print("❌ Invalid choice. Please try again.")

if __name__ == "__main__":
    main() 