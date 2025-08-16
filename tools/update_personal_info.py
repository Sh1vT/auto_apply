#!/usr/bin/env python3
"""
Helper script to update personal information in the shared data file.
Run this to quickly update your details and save them to the shared data file.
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
            print("❌ user_data.json not found! Creating default file...")
            return create_default_data()
    except Exception as e:
        print(f"⚠️ Could not load user data: {e}")
        return create_default_data()

def save_user_data(data):
    """Save user data to the shared config file"""
    data_file = os.path.join("config", "user_data.json")
    try:
        os.makedirs(os.path.dirname(data_file), exist_ok=True)
        with open(data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"✅ Data saved to {data_file}")
        return True
    except Exception as e:
        print(f"❌ Error saving data: {e}")
        return False

def create_default_data():
    """Create default data structure if file doesn't exist"""
    return {
        "personal_info": {
            "name": "Your Full Name",
            "email": "your.email@example.com",
            "phone": "+91-XXXXXXXXXX",
            "location": "Your City, State, India",
            "linkedin_profile": "https://www.linkedin.com/in/yourprofile",
            "github": "https://github.com/yourusername",
            "portfolio": "https://yourportfolio.com",
            "website": "https://yourwebsite.com"
        },
        "education": {
            "degree": "Bachelor of Technology in Computer Science",
            "university": "Your University Name",
            "graduation_year": "2025",
            "gpa": "8.5/10",
            "relevant_courses": [
                "Data Structures and Algorithms",
                "Object-Oriented Programming",
                "Database Management Systems",
                "Web Development",
                "Machine Learning",
                "Computer Networks"
            ]
        },
        "work_experience": {
            "total_years": "2 years",
            "current_role": "Software Developer Intern",
            "current_company": "Current Company Name",
            "previous_roles": []
        },
        "skills": {
            "programming_languages": ["Python", "JavaScript", "Java", "C++", "SQL"],
            "frameworks": ["React", "Node.js", "Django", "Flask", "Express.js"],
            "databases": ["MySQL", "PostgreSQL", "MongoDB", "Redis"],
            "tools": ["Git", "Docker", "AWS", "VS Code", "Postman"],
            "soft_skills": ["Problem Solving", "Team Collaboration", "Communication", "Time Management"]
        },
        "projects": [],
        "question_mappings": {},
        "unanswered_questions": {}
    }

def update_personal_info(data):
    """Update personal information section"""
    print("\n📝 Personal Information:")
    data["personal_info"]["name"] = input("Full Name: ").strip() or data["personal_info"]["name"]
    data["personal_info"]["email"] = input("Email: ").strip() or data["personal_info"]["email"]
    data["personal_info"]["phone"] = input("Phone: ").strip() or data["personal_info"]["phone"]
    data["personal_info"]["location"] = input("Location (City, State, India): ").strip() or data["personal_info"]["location"]
    data["personal_info"]["linkedin_profile"] = input("LinkedIn Profile URL: ").strip() or data["personal_info"]["linkedin_profile"]
    data["personal_info"]["github"] = input("GitHub Profile URL: ").strip() or data["personal_info"]["github"]

def update_education(data):
    """Update education section"""
    print("\n🎓 Education:")
    data["education"]["degree"] = input("Degree: ").strip() or data["education"]["degree"]
    data["education"]["university"] = input("University: ").strip() or data["education"]["university"]
    data["education"]["graduation_year"] = input("Graduation Year: ").strip() or data["education"]["graduation_year"]
    data["education"]["gpa"] = input("GPA: ").strip() or data["education"]["gpa"]

def update_work_experience(data):
    """Update work experience section"""
    print("\n💼 Work Experience:")
    data["work_experience"]["total_years"] = input("Total Years of Experience: ").strip() or data["work_experience"]["total_years"]
    data["work_experience"]["current_role"] = input("Current Role: ").strip() or data["work_experience"]["current_role"]
    data["work_experience"]["current_company"] = input("Current Company: ").strip() or data["work_experience"]["current_company"]

def update_skills(data):
    """Update skills section"""
    print("\n🛠️ Skills:")
    print("Current programming languages:", ", ".join(data["skills"]["programming_languages"]))
    new_langs = input("New programming languages (comma-separated): ").strip()
    if new_langs:
        data["skills"]["programming_languages"] = [lang.strip() for lang in new_langs.split(",")]
    
    print("Current frameworks:", ", ".join(data["skills"]["frameworks"]))
    new_frameworks = input("New frameworks (comma-separated): ").strip()
    if new_frameworks:
        data["skills"]["frameworks"] = [fw.strip() for fw in new_frameworks.split(",")]

def update_projects(data):
    """Update projects section"""
    print("\n🚀 Projects:")
    print("Current projects:", ", ".join([p["name"] for p in data["projects"]]) if data["projects"] else "None")
    
    add_project = input("Add new project? (y/n): ").lower().strip()
    if add_project == 'y':
        project_name = input("Project name: ").strip()
        project_desc = input("Project description: ").strip()
        project_tech = input("Technologies (comma-separated): ").strip()
        project_github = input("GitHub link: ").strip()
        project_live = input("Live link (optional): ").strip()
        
        new_project = {
            "name": project_name,
            "description": project_desc,
            "technologies": [tech.strip() for tech in project_tech.split(",")] if project_tech else [],
            "github_link": project_github,
            "live_link": project_live,
            "key_features": []
        }
        
        data["projects"].append(new_project)
        print(f"✅ Added project: {project_name}")

def update_question_mappings(data):
    """Update question mappings based on current data"""
    print("\n🔄 Updating Question Mappings...")
    
    # Clear existing mappings
    data["question_mappings"] = {}
    
    # Personal Info mappings
    data["question_mappings"].update({
        "What is your name?": data["personal_info"]["name"],
        "Full Name": data["personal_info"]["name"],
        "Email Address": data["personal_info"]["email"],
        "Phone Number": data["personal_info"]["phone"],
        "Location": data["personal_info"]["location"],
        "City": data["personal_info"]["location"].split(",")[0] if "," in data["personal_info"]["location"] else data["personal_info"]["location"],
        "State": data["personal_info"]["location"].split(",")[1].strip() if "," in data["personal_info"]["location"] else "",
        "Country": "India"
    })
    
    # Education mappings
    data["question_mappings"].update({
        "What is your highest level of education?": data["education"]["degree"],
        "Degree": data["education"]["degree"],
        "University": data["education"]["university"],
        "College": data["education"]["university"],
        "School": data["education"]["university"],
        "Graduation Year": data["education"]["graduation_year"],
        "Expected Graduation": data["education"]["graduation_year"],
        "GPA": data["education"]["gpa"],
        "What did you study?": data["education"]["degree"],
        "Major": "Computer Science",
        "Field of Study": "Computer Science"
    })
    
    # Experience mappings
    data["question_mappings"].update({
        "How many years of experience do you have?": data["work_experience"]["total_years"],
        "Years of Experience": data["work_experience"]["total_years"],
        "Current Role": data["work_experience"]["current_role"],
        "Current Position": data["work_experience"]["current_role"],
        "Current Job Title": data["work_experience"]["current_role"],
        "Current Company": data["work_experience"]["current_company"],
        "Employer": data["work_experience"]["current_company"]
    })
    
    # Skills mappings
    data["question_mappings"].update({
        "What programming languages do you know?": ", ".join(data["skills"]["programming_languages"]),
        "Programming Languages": ", ".join(data["skills"]["programming_languages"]),
        "What frameworks are you familiar with?": ", ".join(data["skills"]["frameworks"]),
        "Frameworks": ", ".join(data["skills"]["frameworks"]),
        "What databases do you know?": ", ".join(data["skills"]["databases"]),
        "Databases": ", ".join(data["skills"]["databases"]),
        "What tools do you use?": ", ".join(data["skills"]["tools"]),
        "Tools": ", ".join(data["skills"]["tools"]),
        "What are your technical skills?": ", ".join(data["skills"]["programming_languages"] + data["skills"]["frameworks"]),
        "Technical Skills": ", ".join(data["skills"]["programming_languages"] + data["skills"]["frameworks"])
    })
    
    # Project mappings
    if data["projects"]:
        data["question_mappings"].update({
            "Describe a project you worked on": data["projects"][0]["description"],
            "Tell us about a project": data["projects"][0]["description"],
            "What projects have you built?": f"I've built several projects including {', '.join([p['name'] for p in data['projects']])}.",
            "Project experience": f"I have experience with {len(data['projects'])} projects including {', '.join([p['name'] for p in data['projects']])}"
        })
    
    # Common question mappings
    data["question_mappings"].update({
        "When can you start?": "Immediately",
        "Start date": "Immediately",
        "Available from": "Immediately",
        "How soon can you start?": "I can start immediately",
        "Are you available for full-time?": "Yes, I am available for full-time positions",
        "Full-time availability": "Yes, available for full-time",
        "Part-time availability": "Yes, available for part-time as well",
        "Expected salary": "Negotiable based on the role and responsibilities",
        "Salary expectations": "Open to discussion based on the opportunity",
        "Desired salary": "Market competitive and negotiable",
        "Why do you want this job?": "I'm excited about the opportunity to work on challenging projects and grow my skills in a dynamic environment",
        "Why are you interested in this position?": "This role aligns perfectly with my technical skills and career goals",
        "What interests you about this role?": "The opportunity to work with cutting-edge technologies and solve real-world problems",
        "What are your strengths?": ", ".join(data["skills"]["soft_skills"]),
        "What are you good at?": ", ".join(data["skills"]["soft_skills"]),
        "Your key strengths": ", ".join(data["skills"]["soft_skills"]),
        "What are your weaknesses?": "I'm always working to improve my skills and stay updated with the latest technologies",
        "Areas for improvement": "Continuous learning and staying current with industry trends",
        "How do you learn new technologies?": "I learn through hands-on projects, online courses, documentation, and building real applications",
        "How do you stay updated?": "I follow tech blogs, take online courses, contribute to open source, and work on personal projects",
        "Do you prefer working alone or in teams?": "I enjoy both - I can work independently on tasks and collaborate effectively in team environments",
        "Teamwork experience": "I have experience working in teams on various projects and enjoy collaborative problem-solving",
        "How do you solve problems?": "I break down complex problems into smaller parts, research solutions, and implement them step by step",
        "Problem-solving approach": "I use a systematic approach: understand the problem, research solutions, implement, test, and iterate",
        "Describe a challenge you faced": "I once had to optimize a slow database query that was affecting application performance. I analyzed the query plan, added proper indexes, and reduced response time by 80%",
        "Biggest challenge": "Learning a new framework quickly for a project deadline. I used documentation, tutorials, and built a small prototype to get up to speed",
        "What's your biggest achievement?": f"Successfully completing {data['projects'][0]['name'] if data['projects'] else 'my first'} project that solved a real problem and received positive feedback",
        "Proudest accomplishment": "Graduating with distinction while working on multiple projects and maintaining a good GPA",
        "Where do you see yourself in 5 years?": "I see myself as a senior developer leading technical projects and mentoring junior developers",
        "Career goals": "To become a full-stack developer and eventually move into technical leadership roles",
        "Long-term goals": "To work on impactful projects and contribute to open source while growing my technical expertise"
    })
    
    print(f"✅ Updated {len(data['question_mappings'])} question mappings")

def update_your_info():
    print("🔧 Personal Information Updater (Shared Data)")
    print("=" * 50)
    
    # Load existing data
    data = load_user_data()
    
    # Update each section
    update_personal_info(data)
    update_education(data)
    update_work_experience(data)
    update_skills(data)
    update_projects(data)
    
    # Update question mappings automatically
    update_question_mappings(data)
    
    # Save the updated data
    if save_user_data(data):
        print("\n✅ All information updated and saved successfully!")
        
        # Show summary
        print("\n📋 Summary of updates:")
        print(f"Name: {data['personal_info']['name']}")
        print(f"Email: {data['personal_info']['email']}")
        print(f"Location: {data['personal_info']['location']}")
        print(f"Education: {data['education']['degree']} at {data['education']['university']}")
        print(f"Experience: {data['work_experience']['total_years']}")
        print(f"Current Role: {data['work_experience']['current_role']}")
        print(f"Skills: {', '.join(data['skills']['programming_languages'])}")
        print(f"Projects: {len(data['projects'])} projects")
        print(f"Question Mappings: {len(data['question_mappings'])} questions")
        
        print(f"\n💡 Data saved to config/user_data.json")
        print(f"💡 To handle unanswered questions, run: python3 tools/answer_questions.py")
    else:
        print("❌ Failed to save data. Please check file permissions.")

if __name__ == "__main__":
    update_your_info() 