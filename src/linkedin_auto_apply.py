#!/usr/bin/env python3
"""
LinkedIn Auto-Apply Script - Improved Version
Automatically applies to LinkedIn Easy Apply jobs using Playwright
"""

import asyncio
import time
import json
import os
import re
from playwright.async_api import async_playwright, Browser, Page
import argparse

# Global flag to track if personal info has been loaded
PERSONAL_INFO_LOADED = False
USER_DATA = None

def load_user_data():
    """Load user data from the shared config file"""
    global USER_DATA
    data_file = os.path.join("config", "user_data.json")
    try:
        if os.path.exists(data_file):
            with open(data_file, 'r', encoding='utf-8') as f:
                USER_DATA = json.load(f)
                return True
        else:
            print("⚠️ user_data.json not found! Please run 'python3 tools/update_personal_info.py' first.")
            return False
    except Exception as e:
        print(f"⚠️ Could not load user data: {e}")
        return False

def add_unanswered_question(question_text, question_type, field_id, options=None):
    """Add an unanswered question to the tracking system"""
    global USER_DATA
    
    if not USER_DATA:
        print("⚠️ Cannot add unanswered question - user data not loaded")
        return
    
    # Create a unique key for the question
    question_key = f"{question_type}_{field_id}_{int(time.time())}"
    
    # Add to unanswered questions
    if "unanswered_questions" not in USER_DATA:
        USER_DATA["unanswered_questions"] = {}
    
    USER_DATA["unanswered_questions"][question_key] = {
        "question": question_text,
        "type": question_type,
        "field_id": field_id,
        "options": options or [],
        "count": 1,
        "first_seen": time.strftime("%Y-%m-%d %H:%M:%S")
    }
    
    # Save to file
    try:
        data_file = os.path.join("config", "user_data.json")
        with open(data_file, 'w', encoding='utf-8') as f:
            json.dump(USER_DATA, f, indent=2, ensure_ascii=False)
        print(f"    📝 Added unanswered question: '{question_text}'")
    except Exception as e:
        print(f"    ⚠️ Could not save unanswered question: {e}")

def smart_answer_question(question_text, question_type, options=None):
    """Provide intelligent answers to questions based on regex patterns"""
    global USER_DATA
    
    if not USER_DATA:
        return None
    
    # Get question mappings
    question_mappings = USER_DATA.get("question_mappings", {})
    
    # Check for exact matches first
    if question_text in question_mappings:
        return question_mappings[question_text]
    
    # Check for partial matches using regex patterns
    import re
    
    # Personal info patterns
    personal_patterns = [
        (r'name', USER_DATA.get("personal_info", {}).get("name", "")),
        (r'email', USER_DATA.get("personal_info", {}).get("email", "")),
        (r'phone', USER_DATA.get("personal_info", {}).get("phone", "")),
        (r'location|city|state|country', USER_DATA.get("personal_info", {}).get("location", "")),
        (r'linkedin', USER_DATA.get("personal_info", {}).get("linkedin_profile", "")),
        (r'github', USER_DATA.get("personal_info", {}).get("github", ""))
    ]
    
    # Education patterns
    education_patterns = [
        (r'degree|major|field.*study', USER_DATA.get("education", {}).get("degree", "")),
        (r'university|college|school', USER_DATA.get("education", {}).get("university", "")),
        (r'graduation|expected.*graduation', USER_DATA.get("education", {}).get("graduation_year", "")),
        (r'gpa', USER_DATA.get("education", {}).get("gpa", ""))
    ]
    
    # Work experience patterns
    work_patterns = [
        (r'experience|years.*experience', USER_DATA.get("work_experience", {}).get("total_years", "")),
        (r'current.*role|position', USER_DATA.get("work_experience", {}).get("current_role", "")),
        (r'company|employer', USER_DATA.get("work_experience", {}).get("current_company", ""))
    ]
    
    # Skills patterns
    skills = USER_DATA.get("skills", {})
    skill_patterns = []
    for skill_type, skill_list in skills.items():
        if isinstance(skill_list, list):
            for skill in skill_list:
                skill_patterns.append((re.escape(skill.lower()), skill))
    
    # Check all patterns
    all_patterns = personal_patterns + education_patterns + work_patterns + skill_patterns
    
    for pattern, answer in all_patterns:
        if re.search(pattern, question_text.lower()) and answer:
            return answer
    
    return None

async def login_with_credentials(page: Page, email: str, password: str) -> bool:
    """Login to LinkedIn with email and password"""
    try:
        print("🔐 Logging in to LinkedIn...")
        
        # Navigate to login page
        await page.goto("https://www.linkedin.com/login")
        await page.wait_for_load_state("networkidle", timeout=5000)
        
        # Fill in credentials
        await page.fill("#username", email)
        await page.fill("#password", password)
        
        # Click sign in button
        await page.click("button[type='submit']")
        
        # Wait for login to complete
        try:
            await page.wait_for_url("https://www.linkedin.com/feed/", timeout=10000)
            print("✅ Login successful!")
            return True
        except:
            # Check if we're on a different page but still logged in
            try:
                profile_elements = page.locator("img[alt*='profile'], .global-nav__me-photo")
                if await profile_elements.count() > 0:
                    print("✅ Login successful (different page)!")
                    return True
            except:
                pass
            
            print("❌ Login failed - could not verify successful login")
            return False
            
    except Exception as e:
        print(f"❌ Login error: {e}")
        return False

async def find_job_cards(page: Page):
    """Find all job cards on the page"""
    print("    🔍 Looking for job cards...")
    
    # Try multiple selectors to find job cards
    selectors = [
        ".job-card-job-posting-card-wrapper",  # Primary selector from HTML
        ".jobs-search-results__list-item",     # Alternative selector
        ".job-card-container",                 # Another alternative
        ".job-card",                          # Generic job card
        ".job-search-card",                   # Alternative search card
        "li[class*='job']",                   # List items with job in class
        "[data-job-id]"                       # Elements with job ID
    ]
    
    for selector in selectors:
        try:
            job_cards = page.locator(selector)
            count = await job_cards.count()
            if count > 0:
                print(f"    ✅ Found {count} job cards using selector: {selector}")
                return job_cards
        except Exception as e:
            print(f"    ⚠️ Selector {selector} failed: {e}")
            continue
    
    # If no jobs found with selectors, try to find any clickable job elements
    print("    🔍 Trying alternative job detection...")
    try:
        # Look for any elements that might be jobs
        potential_jobs = page.locator("a[href*='/jobs/view/'], a[href*='/jobs/'], .job-search-results__list-item")
        potential_count = await potential_jobs.count()
        if potential_count > 0:
            print(f"    ✅ Found {potential_count} potential job elements")
            return potential_jobs
    except Exception as e:
        print(f"    ⚠️ Alternative job detection failed: {e}")
    
    print("    ❌ No job cards found with any method")
    return None

async def scroll_to_load_jobs(page: Page) -> int:
    """Scroll down to load more jobs"""
    print("    📜 Scrolling to load jobs...")
    
    jobs_loaded = 0
    last_job_count = 0
    scroll_attempts = 0
    max_scroll_attempts = 15  # Increased attempts
    
    while scroll_attempts < max_scroll_attempts:
        # Count current jobs using multiple selectors
        job_cards = await find_job_cards(page)
        if job_cards:
            current_job_count = await job_cards.count()
        else:
            current_job_count = 0
        
        if current_job_count > last_job_count:
            print(f"    📋 Loaded {current_job_count} jobs so far...")
            last_job_count = current_job_count
            scroll_attempts = 0  # Reset counter when we find new jobs
        else:
            scroll_attempts += 1
        
        # Scroll down
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await asyncio.sleep(2)  # Increased wait time
        
        # Check if we've reached the end
        if scroll_attempts >= 5 and current_job_count == last_job_count:
            print(f"    ✅ Finished loading jobs. Total: {current_job_count}")
            break
    
    return last_job_count

async def is_easy_apply_job(page: Page, job_card) -> bool:
    """Check if a job supports Easy Apply"""
    try:
        # Look for Easy Apply button using exact selector from HTML
        easy_apply_button = job_card.locator("button[data-live-test-job-apply-button], button:has-text('Easy Apply')")
        button_count = await easy_apply_button.count()
        
        if button_count > 0:
            return True
        
        # Also check for Easy Apply text in the card
        card_text = await job_card.inner_text()
        if "easy apply" in card_text.lower():
            return True
            
        return False
        
    except Exception as e:
        print(f"    ⚠️ Error checking Easy Apply status: {e}")
        return False

async def auto_fill_form_fields(page: Page) -> int:
    """Auto-fill form fields and return count of filled fields"""
    filled_fields = 0
    unanswered_questions = []
    
    print(f"    🔍 Auto-filling form fields...")
    
    # Handle radio button questions
    radio_groups = page.locator(".jobs-easy-apply-modal input[type='radio']")
    radio_count = await radio_groups.count()
    print(f"    🔍 Found {radio_count} radio button fields")
    
    # Group radio buttons by name attribute
    radio_names = set()
    for i in range(radio_count):
        try:
            name = await radio_groups.nth(i).get_attribute("name")
            if name:
                radio_names.add(name)
        except:
            continue
    
    for name in radio_names:
        try:
            # Get all radio buttons with this name
            radio_elements = page.locator(f"input[name='{name}'][type='radio']")
            option_count = await radio_elements.count()
            
            if option_count > 0:
                # Get the first radio button to find its label
                first_radio = radio_elements.first
                label_element = first_radio.locator("xpath=following-sibling::label | xpath=preceding-sibling::label")
                label_count = await label_element.count()
                
                if label_count > 0:
                    question_text = await label_element.first.inner_text().strip()
                    print(f"    🔍 Radio group: '{question_text}'")
                    
                    # Get all options
                    options = []
                    for j in range(option_count):
                        option = radio_elements.nth(j)
                        option_label = option.locator("xpath=following-sibling::label | xpath=preceding-sibling::label")
                        if await option_label.count() > 0:
                            option_text = await option_label.first.inner_text().strip()
                            options.append(option_text)
                    
                    answer = smart_answer_question(question_text, "radio", options)
                    if answer and answer in options:
                        # Find the radio button with matching label
                        for j in range(option_count):
                            option = radio_elements.nth(j)
                            option_label = option.locator("xpath=following-sibling::label | xpath=preceding-sibling::label")
                            if await option_label.count() > 0:
                                option_text = await option_label.first.inner_text().strip()
                                if option_text == answer:
                                    await option.check()
                                    filled_fields += 1
                                    print(f"    ✅ Radio: '{question_text}' -> '{answer}'")
                                    break
                    else:
                        add_unanswered_question(question_text, "radio", name, options)
                        unanswered_questions.append(question_text)
        except Exception as e:
            continue

    # Handle text input questions
    form_inputs = page.locator(".jobs-easy-apply-modal input[type='text'], .jobs-easy-apply-modal input[type='email'], .jobs-easy-apply-modal input[type='tel'], .jobs-easy-apply-modal input[type='number']")
    text_count = await form_inputs.count()
    print(f"    🔍 Found {text_count} text input fields")
    
    for i in range(text_count):
        try:
            input_field = form_inputs.nth(i)
            
            # Skip disabled or hidden fields
            is_disabled = await input_field.get_attribute("disabled")
            is_hidden = await input_field.get_attribute("aria-hidden")
            if is_disabled or is_hidden == "true":
                continue
            
            current_value = await input_field.input_value()
            if current_value and current_value not in ["", "Enter", "Type here", "Your answer"]:
                continue
            
            # Find label for this field
            label = None
            input_id = await input_field.get_attribute("id")
            if input_id:
                label_element = page.locator(f"label[for='{input_id}']")
                if await label_element.count() > 0:
                    label = await label_element.first.inner_text().strip()
            
            if not label:
                placeholder = await input_field.get_attribute("placeholder")
                if placeholder:
                    label = placeholder
            
            if not label:
                aria_label = await input_field.get_attribute("aria-label")
                if aria_label:
                    label = aria_label
            
            if label:
                answer = smart_answer_question(label, "text")
                if answer:
                    await input_field.fill(answer)
                    filled_fields += 1
                    print(f"    ✅ Text: '{label}' -> '{answer}'")
                else:
                    add_unanswered_question(label, "text", f"text_input_{i}")
                    unanswered_questions.append(label)
                    
        except Exception as e:
            continue

    # Handle textarea questions
    form_textareas = page.locator(".jobs-easy-apply-modal textarea")
    textarea_count = await form_textareas.count()
    print(f"    🔍 Found {textarea_count} textarea fields")
    
    for i in range(textarea_count):
        try:
            textarea = form_textareas.nth(i)
            
            is_hidden = await textarea.get_attribute("aria-hidden")
            if is_hidden == "true":
                continue
            
            current_value = await textarea.input_value()
            if current_value and current_value not in ["", "Enter", "Type here", "Your answer", "Tell us more"]:
                continue
            
            # Find label for this textarea
            label = None
            textarea_id = await textarea.get_attribute("id")
            if textarea_id:
                label_element = page.locator(f"label[for='{textarea_id}']")
                if await label_element.count() > 0:
                    label = await label_element.first.inner_text().strip()
            
            if not label:
                placeholder = await textarea.get_attribute("placeholder")
                if placeholder:
                    label = placeholder
            
            if label:
                answer = smart_answer_question(label, "textarea")
                if answer:
                    await textarea.fill(answer)
                    filled_fields += 1
                    print(f"    ✅ Textarea: '{label}' -> '{answer}'")
                else:
                    add_unanswered_question(label, "textarea", f"textarea_{i}")
                    unanswered_questions.append(label)
                    
        except Exception as e:
            continue

    # Handle dropdown/select questions
    form_selects = page.locator(".jobs-easy-apply-modal select")
    select_count = await form_selects.count()
    print(f"    🔍 Found {select_count} select fields")
    
    for i in range(select_count):
        try:
            select = form_selects.nth(i)
            
            is_hidden = await select.get_attribute("aria-hidden")
            if is_hidden == "true":
                continue
            
            current_value = await select.input_value()
            if current_value and current_value not in ["", "Select", "Choose"]:
                continue
            
            # Find label for this select
            label = None
            select_id = await select.get_attribute("id")
            if select_id:
                label_element = page.locator(f"label[for='{select_id}']")
                if await label_element.count() > 0:
                    label = await label_element.first.inner_text().strip()
            
            if not label:
                # Try to find label by proximity
                label_element = select.locator("xpath=preceding-sibling::label | preceding-sibling::span | preceding-sibling::div")
                if await label_element.count() > 0:
                    label = await label_element.first.inner_text().strip()
            
            if label:
                # Get all options
                options = []
                option_elements = select.locator("option")
                option_count = await option_elements.count()
                
                for j in range(option_count):
                    option = option_elements.nth(j)
                    option_value = await option.inner_text().strip()
                    if option_value:
                        options.append(option_value)
                
                answer = smart_answer_question(label, "select", options)
                if answer and answer in options:
                    await select.select_option(answer)
                    filled_fields += 1
                    print(f"    ✅ Select: '{label}' -> '{answer}'")
                else:
                    add_unanswered_question(label, "select", f"select_{i}", options)
                    unanswered_questions.append(label)
                    
        except Exception as e:
            continue

    print(f"    ✅ Filled {filled_fields} fields automatically")
    if unanswered_questions:
        print(f"    ❓ {len(unanswered_questions)} questions need manual answers")
    
    return filled_fields

async def apply_to_job(page: Page, job_card, job_index: int) -> bool:
    """Apply to a specific job"""
    try:
        print(f"    🚀 Applying to job {job_index + 1}...")
        
        # Click on the job card to open it
        await job_card.click()
        await asyncio.sleep(2)  # Wait for job details to load
        
        # Look for Easy Apply button using exact selectors from HTML
        easy_apply_selectors = [
            "#jobs-apply-button-id",  # Primary selector from HTML
            "button[data-live-test-job-apply-button]",
            "button:has-text('Easy Apply')",
            ".jobs-apply-button"
        ]
        
        easy_apply_button = None
        for selector in easy_apply_selectors:
            try:
                button = page.locator(selector)
                button_count = await button.count()
                if button_count > 0:
                    easy_apply_button = button
                    print(f"    🔍 Found Easy Apply button with selector: {selector}")
                    break
            except:
                continue
        
        if not easy_apply_button:
            print(f"    ⚠️ No Easy Apply button found for job {job_index + 1}")
            return False
        
        print(f"    🔍 Clicking Easy Apply button...")
        
        # Try to click the button
        try:
            await easy_apply_button.first.click()
            print(f"    ✅ Easy Apply button clicked")
        except Exception as e:
            print(f"    ⚠️ Error clicking button: {e}")
            # Try alternative click method
            try:
                await page.evaluate("arguments[0].click()", easy_apply_button.first)
                print(f"    ✅ Easy Apply button clicked (alternative method)")
            except Exception as e2:
                print(f"    ❌ Alternative click also failed: {e2}")
                return False
        
        # Wait for the application modal to appear
        print(f"    🔍 Waiting for application modal...")
        try:
            await page.wait_for_selector(".jobs-easy-apply-modal", timeout=10000)
            print(f"    ✅ Application modal opened")
        except:
            print(f"    ⚠️ Application modal did not appear for job {job_index + 1}")
            # Try to find any modal that might have opened
            modal_selectors = [
                ".jobs-easy-apply-modal",
                ".jobs-apply-modal", 
                "[data-test-modal]",
                ".artdeco-modal"
            ]
            
            for modal_selector in modal_selectors:
                try:
                    modal = page.locator(modal_selector)
                    if await modal.count() > 0:
                        print(f"    ✅ Found modal with selector: {modal_selector}")
                        break
                except:
                    continue
            else:
                print(f"    ❌ No application modal found")
                return False
        
        # Auto-fill the first page
        filled_fields = await auto_fill_form_fields(page)
        
        # Process through application steps
        current_step = 1
        max_steps = 10  # Prevent infinite loops
        
        while current_step <= max_steps:
            print(f"    📋 Processing step {current_step}...")
            
            # Look for Next button using exact selectors from HTML
            next_button = page.locator("button[data-live-test-easy-apply-next-button], button[aria-label='Continue to next step']")
            next_count = await next_button.count()
            
            if next_count > 0:
                print(f"    🔍 Found Next button on step {current_step}, clicking...")
                await next_button.first.click()
                
                # Wait for next page to load (minimal wait)
                await asyncio.sleep(1)
                
                # Auto-fill next page
                new_filled_fields = await auto_fill_form_fields(page)
                
                # If no new fields were filled, wait for manual input
                if new_filled_fields == 0:
                    print(f"    ⏰ No new fields filled, waiting 10 seconds for manual input...")
                    await asyncio.sleep(10)
                
                # Check if we've reached the Review button
                review_button = page.locator("button[data-live-test-easy-apply-review-button], button[aria-label='Review your application']")
                review_count = await review_button.count()
                if review_count > 0:
                    print(f"    🔍 Found Review button on step {current_step + 1}, proceeding to review...")
                    break
                
                current_step += 1
            else:
                print(f"    ⚠️ No Next button found on step {current_step}, checking for Review button...")
                break
        
        # Look for Review button OR Submit button (some forms skip Review)
        review_button = page.locator("button[data-live-test-easy-apply-review-button], button[aria-label='Review your application']")
        submit_button = page.locator("button[data-live-test-easy-apply-submit-button], button[aria-label='Submit application']")
        
        review_count = await review_button.count()
        submit_count = await submit_button.count()
        
        if review_count > 0:
            print(f"    🔍 Found Review button, clicking...")
            await review_button.first.click()
            
            # Wait for review page to load
            await asyncio.sleep(1)
            
            # Now look for Submit button
            submit_button = page.locator("button[data-live-test-easy-apply-submit-button], button[aria-label='Submit application']")
            submit_count = await submit_button.count()
        
        if submit_count > 0:
            print(f"    🔍 Found Submit button, clicking...")
            await submit_button.first.click()
            
            # Wait for submission to complete and Done button to appear
            print(f"    🔍 Waiting for submission to complete and Done button to appear...")
            await asyncio.sleep(3)  # Wait for submission processing
            
            # Look for Done button to close the form
            print(f"    🔍 Looking for Done button to close form...")
            done_button = page.locator("button:has-text('Done'), button[aria-label*='Done'], button:has-text('Close')")
            done_count = await done_button.count()
            
            if done_count > 0:
                print(f"    🔍 Found Done button, clicking to close form...")
                await done_button.first.click()
                await asyncio.sleep(2)  # Wait for form to close
                print(f"    🎉 Successfully applied to job {job_index + 1}!")
                return True
            else:
                # Check if the form closed automatically (which usually means success)
                try:
                    form_container = page.locator(".jobs-easy-apply-modal")
                    if await form_container.count() == 0:
                        print(f"    🎉 Form closed automatically, application submitted successfully for job {job_index + 1}!")
                        return True
                except:
                    pass
                
                # Wait a bit more for Done button to appear
                print(f"    ⏰ Waiting a bit more for Done button...")
                await asyncio.sleep(3)
                
                # Try to find Done button again
                done_button = page.locator("button:has-text('Done'), button[aria-label*='Done'], button:has-text('Close')")
                done_count = await done_button.count()
                
                if done_count > 0:
                    print(f"    🔍 Found Done button on second attempt, clicking...")
                    await done_button.first.click()
                    await asyncio.sleep(2)
                    print(f"    🎉 Successfully applied to job {job_index + 1}!")
                    return True
                else:
                    print(f"    ⚠️ Done button not found, but application likely submitted for job {job_index + 1}")
                    return True
        else:
            print(f"    ⚠️ No Submit button found for job {job_index + 1}")
            return False
            
    except Exception as e:
        print(f"    ❌ Error applying to job {job_index + 1}: {e}")
        return False

async def main():
    """Main function to run the LinkedIn auto-apply script"""
    parser = argparse.ArgumentParser(description="LinkedIn Auto-Apply Script")
    parser.add_argument("--headed", action="store_true", help="Run in headed mode (show browser)")
    parser.add_argument("--max-jobs", type=int, default=5, help="Maximum number of jobs to apply to")
    parser.add_argument("--email", type=str, help="LinkedIn email")
    parser.add_argument("--password", type=str, help="LinkedIn password")
    parser.add_argument("--search-query", type=str, default="intern", help="Job search query")
    parser.add_argument("--location", type=str, default="India", help="Job location")
    parser.add_argument("--storage-state", type=str, default="storage_state.json", help="Path to storage state file")
    
    args = parser.parse_args()
    
    # Load user data
    if not load_user_data():
        print("❌ Failed to load user data. Please run 'python3 tools/update_personal_info.py' first.")
        return
    
    print("🚀 Starting LinkedIn Auto-Apply Script")
    print(f"📊 Loaded {len(USER_DATA.get('question_mappings', {}))} question mappings")
    print(f"🎯 Target: {args.max_jobs} jobs")
    print(f"🔍 Search: {args.search_query} in {args.location}")
    
    async with async_playwright() as p:
        # Launch browser
        browser_type = p.firefox
        browser = await browser_type.launch(headless=not args.headed)
        
        # Try to load storage state for persistent login
        storage_state_path = args.storage_state
        if os.path.exists(storage_state_path):
            try:
                context = await browser.new_context(storage_state=storage_state_path)
                print(f"✅ Loaded storage state from {storage_state_path}")
            except Exception as e:
                print(f"⚠️ Could not load storage state: {e}")
                context = await browser.new_context()
        else:
            print(f"⚠️ No storage state found at {storage_state_path}")
            context = await browser.new_context()
        
        page = await context.new_page()
        
        try:
            # Check if we're already logged in
            await page.goto("https://www.linkedin.com/")
            try:
                await page.wait_for_load_state("networkidle", timeout=5000)
            except:
                pass
            
            # Check if we're logged in by looking for profile elements
            profile_elements = page.locator("img[alt*='profile'], .global-nav__me-photo, .nav-item__profile-member-photo")
            profile_count = await profile_elements.count()
            
            if profile_count > 0:
                print("✅ Already logged in using storage state!")
                logged_in = True
            else:
                print("⚠️ Not logged in, will need to login manually")
                logged_in = False
                
        except Exception as e:
            print(f"⚠️ Could not check login status: {e}")
            logged_in = False
        
        try:
            # Login
            if logged_in:
                print("✅ Using existing login session")
            elif args.email and args.password:
                if not await login_with_credentials(page, args.email, args.password):
                    print("❌ Login failed. Exiting.")
                    return
                else:
                    # Save the updated storage state after successful login
                    try:
                        await context.storage_state(path=storage_state_path)
                        print(f"✅ Updated storage state saved to {storage_state_path}")
                    except Exception as e:
                        print(f"⚠️ Could not save storage state: {e}")
            else:
                print("⚠️ No credentials provided. Please login manually.")
                await page.goto("https://www.linkedin.com/login")
                input("Press Enter after logging in manually...")
            
            # Navigate to jobs page (removed Easy Apply filter for now)
            print(f"🔍 Searching for jobs: {args.search_query} in {args.location}")
            
            # Search URL without Easy Apply filter to see all jobs first
            search_url = f"https://www.linkedin.com/jobs/search/?keywords={args.search_query.replace(' ', '%20')}&location={args.location.replace(' ', '%20')}"
            await page.goto(search_url)
            
            # Wait for page to load
            try:
                await page.wait_for_load_state("networkidle", timeout=15000)  # Increased timeout
            except:
                print("    ⏰ Page load timeout, continuing anyway...")
            
            await asyncio.sleep(3)  # Increased wait time
            
            # Debug: Check what's on the page
            print("    🔍 Debug: Checking page content...")
            try:
                page_title = await page.title()
                print(f"    📄 Page title: {page_title}")
                
                # Look for any job-related text
                page_text = await page.inner_text("body")
                if "job" in page_text.lower() or "position" in page_text.lower():
                    print("    ✅ Page contains job-related content")
                else:
                    print("    ⚠️ Page doesn't seem to contain job content")
                    
                # Check for specific job elements
                job_list = page.locator(".jobs-search-results__list")
                if await job_list.count() > 0:
                    print("    ✅ Found jobs list container")
                else:
                    print("    ⚠️ No jobs list container found")
                    
            except Exception as e:
                print(f"    ⚠️ Could not analyze page content: {e}")
            
            # Scroll to load jobs
            total_jobs = await scroll_to_load_jobs(page)
            
            if total_jobs == 0:
                print("    ⚠️ No jobs loaded initially, trying to find existing ones...")
            
            # Find job cards
            job_cards = await find_job_cards(page)
            if not job_cards:
                print("    ⚠️ No job cards found, waiting a bit more...")
                await asyncio.sleep(5)
                job_cards = await find_job_cards(page)
                
            if not job_cards:
                print("    ❌ No job cards found. Exiting.")
                return
            
            # Apply to jobs
            applied_count = 0
            job_count = await job_cards.count()
            
            print(f"    📋 Found {job_count} total jobs, checking for Easy Apply...")
            
            # Process jobs to find Easy Apply ones
            easy_apply_jobs = []
            for i in range(min(job_count, args.max_jobs * 3)):  # Check more jobs
                job_card = job_cards.nth(i)
                
                # Check if it's an Easy Apply job
                if await is_easy_apply_job(page, job_card):
                    easy_apply_jobs.append(job_card)
                    print(f"    ✅ Easy Apply Job {len(easy_apply_jobs)} found")
                else:
                    print(f"    ⏭️ Skipping job {i + 1} (no Easy Apply)")
                
                if len(easy_apply_jobs) >= args.max_jobs:
                    break
            
            print(f"    🎯 Found {len(easy_apply_jobs)} Easy Apply jobs out of {job_count} total jobs")
            
            # Apply to Easy Apply jobs
            for job_index, job_card in enumerate(easy_apply_jobs):
                print(f"    🚀 Processing Easy Apply job {job_index + 1}/{len(easy_apply_jobs)}...")
                
                if await apply_to_job(page, job_card, job_index):
                    applied_count += 1
                    if applied_count >= args.max_jobs:
                        break
                
                # Small delay between applications
                await asyncio.sleep(2)
            
            print(f"\n🎉 Auto-apply session completed!")
            print(f"📊 Jobs applied to: {applied_count}/{args.max_jobs}")
            
            if applied_count > 0:
                print(f"💡 Check your unanswered questions with: python3 tools/answer_questions.py")
            
        except Exception as e:
            print(f"❌ Error during execution: {e}")
        
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
