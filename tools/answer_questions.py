#!/usr/bin/env python3
"""
Dedicated tool to answer unanswered questions from LinkedIn job applications.
This tool uses the shared user_data.json file for consistency.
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

def add_question_to_mapper(data, question_text, answer):
    """Add a new question-answer pair to the question mappings"""
    data["question_mappings"][question_text] = answer
    print(f"    ✅ Added to question mappings: '{question_text}' -> '{answer}'")
    return True

def answer_questions():
    """Main function to answer unanswered questions"""
    print("❓ Unanswered Questions Answer Tool")
    print("=" * 50)
    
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
    
    # Group questions by type for better organization
    questions_by_type = {}
    for key, question_data in unanswered_questions.items():
        q_type = question_data['type']
        if q_type not in questions_by_type:
            questions_by_type[q_type] = []
        questions_by_type[q_type].append((key, question_data))
    
    total_answered = 0
    
    # Process each question type
    for question_type, questions in questions_by_type.items():
        print(f"📝 {question_type.upper()} QUESTIONS:")
        print("-" * 30)
        
        for key, question_data in questions:
            print(f"\nQuestion: {question_data['question']}")
            if question_data.get('options'):
                print(f"Options: {', '.join(question_data['options'])}")
            print(f"Seen {question_data['count']} times")
            
            # Get answer from user
            answer = input("Your answer: ").strip()
            
            if answer:
                # Add to question mappings
                if add_question_to_mapper(data, question_data['question'], answer):
                    # Remove from unanswered questions
                    del unanswered_questions[key]
                    total_answered += 1
                    print(f"    ✅ Question answered and added to mappings!")
                else:
                    print(f"    ⚠️ Question answered but could not add to mappings")
            else:
                print(f"    ⏭️ Skipped (no answer provided)")
        
        print()
    
    # Update the data
    data["unanswered_questions"] = unanswered_questions
    
    # Save updated data
    if save_user_data(data):
        print(f"🎉 Summary:")
        print(f"   Questions answered: {total_answered}")
        print(f"   Remaining questions: {len(unanswered_questions)}")
        
        if total_answered > 0:
            print(f"\n💡 Your answers have been added to the question mappings!")
            print(f"💡 Future job applications will automatically use these answers.")
        
        if unanswered_questions:
            print(f"\n📝 Remaining unanswered questions:")
            for key, question_data in unanswered_questions.items():
                print(f"   - {question_data['question']}")
    else:
        print("❌ Failed to save data. Please check file permissions.")

def view_questions():
    """View all unanswered questions without answering them"""
    print("🔍 Viewing Unanswered Questions")
    print("=" * 40)
    
    # Load user data
    data = load_user_data()
    if not data:
        return
    
    unanswered_questions = data.get("unanswered_questions", {})
    
    if not unanswered_questions:
        print("✅ No unanswered questions found!")
        return
    
    print(f"Total questions: {len(unanswered_questions)}")
    print()
    
    for i, (key, question_data) in enumerate(unanswered_questions.items(), 1):
        print(f"{i}. {question_data['question']}")
        print(f"   Type: {question_data['type']}")
        if question_data.get('options'):
            print(f"   Options: {', '.join(question_data['options'])}")
        print(f"   Seen: {question_data['count']} times")
        print(f"   First seen: {question_data['first_seen']}")
        print()

def view_question_mappings():
    """View all current question mappings"""
    print("🗂️ Viewing Question Mappings")
    print("=" * 40)
    
    # Load user data
    data = load_user_data()
    if not data:
        return
    
    question_mappings = data.get("question_mappings", {})
    
    if not question_mappings:
        print("❌ No question mappings found!")
        return
    
    print(f"Total question mappings: {len(question_mappings)}")
    print()
    
    for i, (question, answer) in enumerate(question_mappings.items(), 1):
        print(f"{i}. Question: {question}")
        print(f"   Answer: {answer}")
        print()

def main():
    print("🔧 Unanswered Questions Tool (Shared Data)")
    print("=" * 50)
    print("1. Answer unanswered questions")
    print("2. View unanswered questions only")
    print("3. View all question mappings")
    print("4. Exit")
    
    choice = input("\nChoose an option (1-4): ").strip()
    
    if choice == "1":
        answer_questions()
    elif choice == "2":
        view_questions()
    elif choice == "3":
        view_question_mappings()
    elif choice == "4":
        print("👋 Goodbye!")
    else:
        print("❌ Invalid choice. Please try again.")

if __name__ == "__main__":
    main() 