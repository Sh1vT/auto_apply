# LinkedIn Auto-Apply System

An automated LinkedIn job application system that uses Playwright to apply to Easy Apply jobs with your personal information.

## 🆕 **NEW: Enhanced Form Filling with AI**

The system now includes:
- 🤖 **Smart Question Detection**: Uses regex patterns to identify and answer questions
- 📝 **Unanswered Questions Tracking**: Automatically saves questions it can't answer
- 🔄 **Continuous Learning**: Improves over time as you provide answers to new questions
- 🎯 **Multiple Question Types**: Handles radio buttons, text inputs, textareas, and more
- 💾 **Auto-Save Jobs**: Automatically saves jobs with too many unanswered questions for later application
- 🚪 **Smart Popup Closing**: Closes LinkedIn popups when questions need manual input

## 🗂️ **Project Structure**

```
linkedin-auto-apply/
├── src/
│   ├── linkedin_auto_apply.py      # Main LinkedIn automation script
│   └── personal_info_mapper.py     # Legacy file (replaced by user_data.json)
├── config/
│   ├── user_data.json              # 🆕 SHARED DATA FILE - All user info, skills, and questions
│   ├── requirements.txt            # Python dependencies
│   └── storage_state.json          # LinkedIn session cookies (optional)
├── tools/
│   ├── update_personal_info.py     # Update personal info in shared data file
│   ├── answer_questions.py         # Answer unanswered questions from job apps
│   ├── manage_questions.py        # View and manage question tracking
│   └── manage_saved_jobs.py       # 🆕 Manage jobs saved due to unanswered questions
├── run_linkedin_apply.py          # Main entry point
└── README.md                       # This file
```

## 🎯 **Quick Start**

### 1. **Setup (One-time)**
```bash
# Install dependencies
pip install -r config/requirements.txt

# Install Playwright browsers
playwright install firefox

# Update your personal information
python3 tools/update_personal_info.py
```

### 2. **Run Job Applications**
```bash
# Run with browser visible (recommended for first time)
python3 run_linkedin_apply.py --headed --max-jobs 2

# Run in background (after testing)
python3 run_linkedin_apply.py --max-jobs 5
```

### 3. **Handle Unanswered Questions**
```bash
# Answer questions the system couldn't handle
python3 tools/answer_questions.py
```

## 🔧 **Usage**

### **Basic Job Application**
```bash
python3 run_linkedin_apply.py --headed --max-jobs 3
```

### **Custom Search**
```bash
python3 run_linkedin_apply.py \
  --headed \
  --max-jobs 5 \
  --search-query "python developer" \
  --location "Bangalore, India"
```

### **With Credentials**
```bash
python3 run_linkedin_apply.py \
  --headed \
  --max-jobs 3 \
  --email "your.email@example.com" \
  --password "your_password"
```

## 📝 **Personal Information Management**

### **Update Your Info**
```bash
python3 tools/update_personal_info.py
```
**What it updates:**
- Personal details (name, email, phone, location)
- Education (degree, university, graduation year, GPA)
- Work experience (years, current role, company)
- Skills (programming languages, frameworks, tools)
- Projects (name, description, technologies, links)

### **Answer Unanswered Questions**
```bash
python3 tools/answer_questions.py
```

### **Manage Saved Jobs**
```bash
# View and manage jobs saved due to unanswered questions
python3 tools/manage_saved_jobs.py
```
**What it does:**
- 📋 View all saved jobs with their questions
- 🌐 Open saved jobs in browser
- ✅ Mark jobs as applied to
- 🗑️ Remove jobs from saved list
- 📊 Track job application status
**What it does:**
- Shows questions from job applications that couldn't be auto-answered
- Groups questions by type (radio, text, textarea, select)
- Saves your answers to the shared data file
- Removes answered questions from tracking

### **View Questions**
```bash
python3 tools/manage_questions.py
```
**What it shows:**
- Statistics about unanswered questions
- Question details and frequency
- Option to clear all questions

## 🆕 **Shared Data System**

**All tools now use the same data file: `config/user_data.json`**

This file contains:
- **Personal Info**: Name, email, phone, location, profiles
- **Education**: Degree, university, graduation, GPA, courses
- **Work Experience**: Years, current role, company, previous roles
- **Skills**: Programming languages, frameworks, databases, tools
- **Projects**: Name, description, technologies, links, features
- **Question Mappings**: 80+ pre-configured Q&A pairs
- **Unanswered Questions**: Questions from job applications

**Benefits:**
- ✅ **Single source of truth** for all data
- ✅ **No more duplicate files** or sync issues
- ✅ **Easier to manage** and backup
- ✅ **Consistent data** across all tools
- ✅ **Automatic updates** when you change info

## 🚀 **Features**

### **Smart Form Filling**
- **Automatic detection** of common question types
- **Regex-based matching** for intelligent answers
- **Fallback handling** for unknown questions
- **Question tracking** for continuous improvement

### **Question Types Supported**
- **Radio buttons**: Yes/No, multiple choice
- **Text inputs**: Names, emails, phone numbers
- **Textareas**: Descriptions, experiences, motivations
- **Dropdowns**: Education, experience levels, locations

### **Pre-configured Answers**
- **80+ common questions** already mapped
- **Personal information** auto-fills
- **Skills and experience** automatically populated
- **Project descriptions** ready to use

### **Continuous Learning**
- **Tracks unanswered questions** from applications
- **Easy to add new answers** for future use
- **Improves over time** as you use the system
- **No more repeating** the same answers

## ⚠️ **Important Notes**

### **Data Persistence**
- All data is stored in `config/user_data.json`
- **Backup this file** regularly
- **Don't delete** this file - it contains all your information
- **Version control** this file if you want to track changes

### **Security**
- **Never commit** `storage_state.json` to version control
- **Keep your credentials** secure
- **Use environment variables** for sensitive data in production

### **LinkedIn Terms**
- **Respect rate limits** - don't apply to too many jobs too quickly
- **Follow LinkedIn's terms** of service
- **Use responsibly** and ethically
- **Don't spam** applications

## 🔍 **Troubleshooting**

### **Common Issues**

#### **"user_data.json not found"**
```bash
# Run the personal info updater first
python3 tools/update_personal_info.py
```

#### **"No job cards found"**
- Check if you're logged into LinkedIn
- Verify the search query and location
- Try refreshing the page manually

#### **"Login failed"**
- Check your credentials
- LinkedIn might require 2FA
- Try logging in manually first

#### **"No Easy Apply button"**
- Not all jobs have Easy Apply
- Some require external applications
- The script will skip these automatically

### **Debug Mode**
```bash
# Run with browser visible to see what's happening
python3 run_linkedin_apply.py --headed --max-jobs 1
```

### **Check Data**
```bash
# View your current data
python3 tools/answer_questions.py
# Choose option 3: "View all question mappings"
```

## 📚 **Advanced Usage**

### **Custom Question Mappings**
Edit `config/user_data.json` directly to add custom Q&A pairs:

```json
{
  "question_mappings": {
    "Your custom question": "Your custom answer",
    "Another question": "Another answer"
  }
}
```

### **Batch Processing**
```bash
# Apply to many jobs in one session
python3 run_linkedin_apply.py --max-jobs 20 --search-query "software engineer"
```

### **Multiple Searches**
```bash
# Run different searches in sequence
python3 run_linkedin_apply.py --max-jobs 5 --search-query "python developer"
python3 run_linkedin_apply.py --max-jobs 5 --search-query "javascript developer"
```

## 🤝 **Contributing**

Feel free to:
- **Report bugs** or issues
- **Suggest improvements** to question mappings
- **Add new features** or tools
- **Improve documentation**

## 📄 **License**

This project is for educational and personal use. Please respect LinkedIn's terms of service. 