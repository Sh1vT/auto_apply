#!/usr/bin/env python3
"""
Check if your personal information updates were saved to the file.
"""

import sys
import os

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

def check_updates():
    print("🔍 Checking Personal Information Updates")
    print("=" * 50)
    
    try:
        # Import the updated mapper
        from personal_info_mapper import PERSONAL_INFO, EDUCATION, WORK_EXPERIENCE, SKILLS, PROJECTS
        
        print("\n📝 Personal Information:")
        print(f"Name: {PERSONAL_INFO['name']}")
        print(f"Email: {PERSONAL_INFO['email']}")
        print(f"Phone: {PERSONAL_INFO['phone']}")
        print(f"Location: {PERSONAL_INFO['location']}")
        print(f"LinkedIn: {PERSONAL_INFO['linkedin_profile']}")
        print(f"GitHub: {PERSONAL_INFO['github']}")
        
        print("\n🎓 Education:")
        print(f"Degree: {EDUCATION['degree']}")
        print(f"University: {EDUCATION['university']}")
        print(f"Graduation Year: {EDUCATION['graduation_year']}")
        print(f"GPA: {EDUCATION['gpa']}")
        
        print("\n💼 Work Experience:")
        print(f"Total Years: {WORK_EXPERIENCE['total_years']}")
        print(f"Current Role: {WORK_EXPERIENCE['current_role']}")
        print(f"Current Company: {WORK_EXPERIENCE['current_company']}")
        
        print("\n🛠️ Skills:")
        print(f"Programming Languages: {', '.join(SKILLS['programming_languages'])}")
        print(f"Frameworks: {', '.join(SKILLS['frameworks'])}")
        print(f"Databases: {', '.join(SKILLS['databases'])}")
        print(f"Tools: {', '.join(SKILLS['tools'])}")
        
        print("\n🚀 Projects:")
        for i, project in enumerate(PROJECTS, 1):
            print(f"Project {i}: {project['name']}")
            print(f"  Description: {project['description']}")
            print(f"  Technologies: {', '.join(project['technologies'])}")
            print(f"  GitHub: {project['github_link']}")
            if project['live_link']:
                print(f"  Live: {project['live_link']}")
            print()
        
        print("✅ All information loaded successfully!")
        
        # Test the question mapper
        print("\n🧪 Testing Question Mapper:")
        test_questions = [
            "What is your name?",
            "What programming languages do you know?",
            "When can you start?",
            "What's your current role?"
        ]
        
        for question in test_questions:
            from personal_info_mapper import get_answer
            answer = get_answer(question)
            print(f"❓ {question}")
            print(f"💡 {answer}")
            print()
            
    except ImportError as e:
        print(f"❌ Error importing: {e}")
        print("💡 Make sure personal_info_mapper.py exists and has no syntax errors")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    check_updates() 