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
        "first_seen": time.strftime("%Y-%m-%d %H:%M:%S"),
        "last_seen": time.strftime("%Y-%m-%d %H:%M:%S")
    }
    
    # Save to file
    try:
        data_file = os.path.join("config", "user_data.json")
        with open(data_file, 'w', encoding='utf-8') as f:
            json.dump(USER_DATA, f, indent=2, ensure_ascii=False)
        print(f"    📝 Added unanswered question: '{question_text}'")
    except Exception as e:
        print(f"    ⚠️ Could not save unanswered question: {e}")

def save_job_for_later(page, job_title, company_name, job_url, questions_needed):
    """Save job details for later application when questions are answered"""
    global USER_DATA
    
    if not USER_DATA:
        print("⚠️ Cannot save job - user data not loaded")
        return
    
    # Create saved jobs section if it doesn't exist
    if "saved_jobs" not in USER_DATA:
        USER_DATA["saved_jobs"] = {}
    
    # Create unique job key
    job_key = f"{company_name}_{int(time.time())}"
    
    # Save job details
    USER_DATA["saved_jobs"][job_key] = {
        "title": job_title,
        "company": company_name,
        "url": job_url,
        "questions_needed": questions_needed,
        "saved_date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "status": "pending_answers"
    }
    
    # Save to file
    try:
        data_file = os.path.join("config", "user_data.json")
        with open(data_file, 'w', encoding='utf-8') as f:
            json.dump(USER_DATA, f, indent=2, ensure_ascii=False)
        print(f"    💾 Job saved for later: '{job_title}' at {company_name}")
        print(f"    📝 {len(questions_needed)} questions need answers before applying")
    except Exception as e:
        print(f"    ⚠️ Could not save job: {e}")

def is_valid_question_label(label_text):
    """Check if a label text is actually a valid question that needs an answer"""
    if not label_text or len(label_text.strip()) < 3:
        return False
    
    # Convert to lowercase for easier checking
    label_lower = label_text.lower().strip()
    
    # Skip common irrelevant texts
    irrelevant_patterns = [
        # Job-related text that's not a question
        'software developer', 'developer', 'engineer', 'intern', 'student',
        'india', 'united states', 'remote', 'hybrid', 'full-time', 'part-time',
        'entry level', 'senior', 'junior', 'lead', 'principal',
        
        # Location patterns
        '/', '\\', '|', '-', '–', '—',
        
        # Button text
        'add', 'add a', 'click', 'submit', 'apply', 'save', 'cancel',
        
        # Hidden field names
        'g-recaptcha-response', 'csrf', 'token', 'session',
        
        # Common non-question text
        'required', 'optional', 'field', 'input', 'form',
        
        # File upload text
        'upload', 'attach', 'browse', 'choose file',
        
        # Date/time text
        'date', 'time', 'when', 'schedule'
    ]
    
    for pattern in irrelevant_patterns:
        if pattern in label_lower:
            return False
    
    # Check if it looks like a real question
    question_indicators = [
        'what', 'how', 'why', 'when', 'where', 'which', 'who',
        'describe', 'explain', 'tell', 'provide', 'enter', 'type',
        'select', 'choose', 'pick', 'indicate', 'specify'
    ]
    
    has_question_indicator = any(indicator in label_lower for indicator in question_indicators)
    
    # If it has a question indicator, it's likely valid
    if has_question_indicator:
        return True
    
    # If it's short and looks like a field label, it might be valid
    if len(label_lower) <= 50 and not any(char in label_lower for char in ['/', '\\', '|', '-']):
        return True
    
    return False

async def find_best_label_for_field(field_element, field_type="input"):
    """Find the best label for a form field, avoiding irrelevant text"""
    try:
        # Method 1: Look for associated label by ID
        field_id = await field_element.get_attribute("id")
        if field_id:
            try:
                label_element = field_element.page.locator(f"label[for='{field_id}']")
                if await label_element.count() > 0:
                    label_text = await label_element.first.inner_text()
                    if label_text:
                        label_text = label_text.strip()
                        if is_valid_question_label(label_text):
                            return label_text
            except Exception as e:
                print(f"    ⚠️ Method 1 failed: {e}")
        
        # Method 2: Look for label by proximity (preceding sibling)
        try:
            if field_type == "input":
                label_element = field_element.locator("xpath=preceding-sibling::label[1] | preceding-sibling::span[1] | preceding-sibling::div[1]")
            else:
                label_element = field_element.locator("xpath=preceding-sibling::label[1]")
            
            if await label_element.count() > 0:
                label_text = await label_element.first.inner_text()
                if label_text:
                    label_text = label_text.strip()
                    if is_valid_question_label(label_text):
                        return label_text
        except Exception as e:
            print(f"    ⚠️ Method 2 failed: {e}")
        
        # Method 3: Look for label by proximity (following sibling for radio/checkbox)
        try:
            if field_type in ["radio", "checkbox"]:
                label_element = field_element.locator("xpath=following-sibling::label[1] | following-sibling::span[1] | following-sibling::div[1]")
                if await label_element.count() > 0:
                    label_text = await label_element.first.inner_text()
                    if label_text:
                        label_text = label_text.strip()
                        if is_valid_question_label(label_text):
                            return label_text
        except Exception as e:
            print(f"    ⚠️ Method 3 failed: {e}")
        
        # Method 4: Check aria-label (but validate it's not irrelevant)
        try:
            aria_label = await field_element.get_attribute("aria-label")
            if aria_label and is_valid_question_label(aria_label):
                return aria_label
        except Exception as e:
            print(f"    ⚠️ Method 4 failed: {e}")
        
        # Method 5: Check placeholder (but validate it's not irrelevant)
        try:
            placeholder = await field_element.get_attribute("placeholder")
            if placeholder and is_valid_question_label(placeholder):
                return placeholder
        except Exception as e:
            print(f"    ⚠️ Method 5 failed: {e}")
        
        # Method 6: Look for parent container text that might be the label
        try:
            parent_container = field_element.locator("xpath=ancestor::div[contains(@class, 'form-group') or contains(@class, 'field-group') or contains(@class, 'input-group')][1]")
            if await parent_container.count() > 0:
                container_text = await parent_container.inner_text()
                if container_text:
                    # Extract potential label from container text
                    lines = [line.strip() for line in container_text.split('\n') if line.strip()]
                    for line in lines:
                        if is_valid_question_label(line) and len(line) < 100:
                            return line
        except Exception as e:
            print(f"    ⚠️ Method 6 failed: {e}")
        
        return None
        
    except Exception as e:
        print(f"    ⚠️ Error finding label: {e}")
        return None

def smart_answer_question(question_text, question_type, options=None):
    """Provide intelligent answers to questions based on stored answers"""
    global USER_DATA
    
    if not USER_DATA:
        return None
    
    # Get question mappings (user's previous answers)
    question_mappings = USER_DATA.get("question_mappings", {})
    
    # Check for exact matches first
    if question_text in question_mappings:
        return question_mappings[question_text]
    
    # Check for similar questions (fuzzy matching)
    for stored_question, answer in question_mappings.items():
        # Simple similarity check - if question contains key words
        question_words = question_text.lower().split()
        stored_words = stored_question.lower().split()
        
        # If more than 50% of words match, use this answer
        common_words = set(question_words) & set(stored_words)
        if len(common_words) >= max(1, len(question_words) * 0.5):
            print(f"    🔍 Found similar question: '{stored_question}' -> '{question_text}'")
            return answer
    
    return None

def should_auto_close_popup(unanswered_questions, filled_fields):
    """Determine if we should auto-close the popup due to too many unanswered questions"""
    # If more than 3 questions need answers, it's better to save for later
    if len(unanswered_questions) > 3:
        return True
    
    # If no fields were filled at all, close and save for later
    if filled_fields == 0:
        return True
    
    # If more than 60% of questions are unanswered, close and save for later
    total_questions = len(unanswered_questions) + filled_fields
    if total_questions > 0 and (len(unanswered_questions) / total_questions) > 0.6:
        return True
    
    return False

async def auto_close_and_save_job(page, job_title, company_name, job_url, unanswered_questions):
    """Automatically close the LinkedIn popup and save the job for later"""
    try:
        print(f"    🔄 Auto-closing popup and saving job for later...")
        
        # Look for close/discard button
        close_selectors = [
            "button[aria-label='Dismiss']",
            "button[aria-label='Close']", 
            "button:has-text('Close')",
            "button:has-text('Cancel')",
            "button:has-text('Discard')",
            ".artdeco-modal__dismiss",
            "[data-test-modal-close-btn]"
        ]
        
        close_button = None
        for selector in close_selectors:
            try:
                button = page.locator(selector)
                if await button.count() > 0:
                    close_button = button
                    print(f"    🔍 Found close button with selector: {selector}")
                    break
            except:
                continue
        
        if close_button:
            print(f"    🔍 Clicking close button...")
            await close_button.first.click()
            await asyncio.sleep(2)
            
            # Look for confirmation dialog
            confirm_selectors = [
                "button:has-text('Discard')",
                "button:has-text('Leave')",
                "button:has-text('Yes')",
                "button[data-test-id='discard-dialog-confirm']"
            ]
            
            for selector in confirm_selectors:
                try:
                    confirm_button = page.locator(selector)
                    if await confirm_button.count() > 0:
                        print(f"    🔍 Found confirmation button, clicking...")
                        await confirm_button.first.click()
                        await asyncio.sleep(1)
                        break
                except:
                    continue
            
            # Save the job for later
            save_job_for_later(page, job_title, company_name, job_url, unanswered_questions)
            return True
        else:
            print(f"    ⚠️ No close button found, trying to close with Escape key...")
            await page.keyboard.press("Escape")
            await asyncio.sleep(2)
            
            # Save the job for later anyway
            save_job_for_later(page, job_title, company_name, job_url, unanswered_questions)
            return True
            
    except Exception as e:
        print(f"    ❌ Error auto-closing popup: {e}")
        return False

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
                # Get the first radio button to find its label - use proper radio button detection
                first_radio = radio_elements.first
                
                # Look for the question label (usually above or around the radio group)
                question_text = None
                
                # Method 1: Look for label by name attribute
                try:
                    # Find label that contains the radio group name
                    label_elements = page.locator(f"label[for*='{name}'], div:has(input[name='{name}']), span:has(input[name='{name}'])")
                    if await label_elements.count() > 0:
                        print(f"    🔍 Found {await label_elements.count()} potential label elements for radio group '{name}'")
                        for k in range(await label_elements.count()):
                            label_text = await label_elements.nth(k).inner_text()
                            print(f"    🔍 Label {k+1}: '{label_text}'")
                            if label_text and len(label_text.strip()) > 3:
                                question_text = label_text.strip()
                                print(f"    ✅ Using label {k+1} as question text")
                                break
                except Exception as e:
                    print(f"    ⚠️ Method 1 failed: {e}")
                
                # Method 2: Look for parent container text
                if not question_text:
                    try:
                        parent_container = first_radio.locator("xpath=ancestor::div[contains(@class, 'form-group') or contains(@class, 'field-group') or contains(@class, 'input-group')][1]")
                        if await parent_container.count() > 0:
                            container_text = await parent_container.inner_text()
                            print(f"    🔍 Parent container text: '{container_text[:100]}...'")
                            lines = [line.strip() for line in container_text.split('\n') if line.strip()]
                            for line in lines:
                                if len(line) > 10 and len(line) < 200:  # Reasonable question length
                                    question_text = line
                                    print(f"    ✅ Using parent container line: '{line}'")
                                    break
                    except Exception as e:
                        print(f"    ⚠️ Method 2 failed: {e}")
                
                # Method 3: Look for nearby text that might be the question
                if not question_text:
                    try:
                        nearby_text = first_radio.locator("xpath=preceding-sibling::*[1] | preceding-sibling::*[2] | preceding-sibling::*[3]")
                        if await nearby_text.count() > 0:
                            print(f"    🔍 Found {await nearby_text.count()} nearby text elements")
                            for k in range(await nearby_text.count()):
                                text = await nearby_text.nth(k).inner_text()
                                print(f"    🔍 Nearby text {k+1}: '{text}'")
                                if text and len(text.strip()) > 5 and len(text.strip()) < 150:
                                    question_text = text.strip()
                                    print(f"    ✅ Using nearby text {k+1} as question")
                                    break
                    except Exception as e:
                        print(f"    ⚠️ Method 3 failed: {e}")
                
                if question_text:
                    print(f"    🔍 Radio group: '{question_text}'")
                    
                    # Check if any radio button is already selected
                    already_selected = False
                    selected_option = None
                    for j in range(option_count):
                        option = radio_elements.nth(j)
                        if await option.is_checked():
                            already_selected = True
                            # Find the label for the selected option
                            option_label = option.locator("xpath=following-sibling::label[1] | following-sibling::span[1]")
                            if await option_label.count() > 0:
                                selected_option = await option_label.first.inner_text()
                            break
                    
                    if already_selected:
                        filled_fields += 1
                        print(f"    ✅ Radio group already answered: '{question_text}' -> '{selected_option}'")
                        continue
                    
                    # Get all options with their labels
                    options = []
                    for j in range(option_count):
                        option = radio_elements.nth(j)
                        option_label = option.locator("xpath=following-sibling::label[1] | following-sibling::span[1]")
                        if await option_label.count() > 0:
                            option_text = await option_label.first.inner_text()
                            if option_text:
                                options.append(option_text.strip())
                    
                    if options:
                        print(f"    📋 Available options: {', '.join(options)}")
                        
                        answer = smart_answer_question(question_text, "radio", options)
                        if answer and answer in options:
                            # Find the radio button with matching label
                            for j in range(option_count):
                                option = radio_elements.nth(j)
                                option_label = option.locator("xpath=following-sibling::label[1] | following-sibling::span[1]")
                                if await option_label.count() > 0:
                                    option_text = await option_label.first.inner_text()
                                    if option_text and option_text.strip() == answer:
                                        await option.check()
                                        filled_fields += 1
                                        print(f"    ✅ Radio: '{question_text}' -> '{answer}'")
                                        break
                        else:
                            add_unanswered_question(question_text, "radio", name, options)
                            unanswered_questions.append(question_text)
                    else:
                        print(f"    ⚠️ No option labels found for radio group")
                        add_unanswered_question(question_text, "radio", name, [])
                        unanswered_questions.append(question_text)
                else:
                    print(f"    ⚠️ Could not find question text for radio group '{name}'")
                    add_unanswered_question(f"Radio question {name}", "radio", name, [])
                    unanswered_questions.append(f"Radio question {name}")
        except Exception as e:
            continue

    # Handle text input questions - use multiple selector strategies
    form_inputs = page.locator(".jobs-easy-apply-modal input[type='text'], .jobs-easy-apply-modal input[type='email'], .jobs-easy-apply-modal input[type='tel'], .jobs-easy-apply-modal input[type='number'], .jobs-easy-apply-modal input:not([type='radio']):not([type='checkbox']):not([type='submit']):not([type='button'])")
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
            print(f"    🔍 Field {i+1} value: '{current_value}'")
            if current_value and current_value not in ["", "Enter", "Type here", "Your answer"]:
                # Field is already filled, count it as successfully filled
                filled_fields += 1
                print(f"    ✅ Text field already filled with: '{current_value}'")
                continue
            
            # Find label for this field using improved detection
            label = await find_best_label_for_field(input_field, "input")
            
            if label:
                print(f"    🔍 Found valid label: '{label}'")
                answer = smart_answer_question(label, "text")
                if answer:
                    await input_field.fill(answer)
                    filled_fields += 1
                    print(f"    ✅ Text: '{label}' -> '{answer}'")
                else:
                    add_unanswered_question(label, "text", f"text_input_{i}")
                    unanswered_questions.append(label)
            else:
                print(f"    ⚠️ No valid label found for field {i+1}")
                    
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
            print(f"    🔍 Textarea {i+1} value: '{current_value}'")
            if current_value and current_value not in ["", "Enter", "Type here", "Your answer", "Tell us more"]:
                # Textarea is already filled, count it as successfully filled
                filled_fields += 1
                print(f"    ✅ Textarea already filled with: '{current_value}'")
                continue
            
            # Find label for this textarea using improved detection
            label = await find_best_label_for_field(textarea, "textarea")
            
            if label:
                print(f"    🔍 Found valid label: '{label}'")
                answer = smart_answer_question(label, "textarea")
                if answer:
                    await textarea.fill(answer)
                    filled_fields += 1
                    print(f"    ✅ Textarea: '{label}' -> '{answer}'")
                else:
                    add_unanswered_question(label, "textarea", f"textarea_{i}")
                    unanswered_questions.append(label)
            else:
                print(f"    ⚠️ No valid label found for textarea {i+1}")
                    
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
            print(f"    🔍 Select {i+1} value: '{current_value}'")
            if current_value and current_value not in ["", "Select", "Choose"]:
                # Select is already filled, count it as successfully filled
                filled_fields += 1
                print(f"    ✅ Select already filled with: '{current_value}'")
                continue
            
            # Find label for this select using improved detection
            label = await find_best_label_for_field(select, "select")
            
            if label:
                print(f"    🔍 Found valid label: '{label}'")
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
                    
                    # Press Enter key after selection to confirm
                    await select.press("Enter")
                    await asyncio.sleep(0.5)  # Small delay to ensure selection is processed
                    
                    filled_fields += 1
                    print(f"    ✅ Select: '{label}' -> '{answer}' (with Enter)")
                else:
                    add_unanswered_question(label, "select", f"select_{i}", options)
                    unanswered_questions.append(label)
            else:
                print(f"    ⚠️ No valid label found for select {i+1}")
                    
        except Exception as e:
            continue

    print(f"    ✅ Filled {filled_fields} fields automatically")
    if unanswered_questions:
        print(f"    ❓ {len(unanswered_questions)} questions need manual answers")
    
    # Additional debugging info
    total_fields = filled_fields + len(unanswered_questions)
    if total_fields > 0:
        print(f"    📊 Field completion rate: {filled_fields}/{total_fields} ({filled_fields/total_fields*100:.1f}%)")
    
    return filled_fields, unanswered_questions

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
                ".artdeco-modal",
                ".modal-content",
                ".application-modal",
                "[role='dialog']"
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
        filled_fields, unanswered_questions = await auto_fill_form_fields(page)
        
        # Check if we should auto-close due to too many unanswered questions
        if should_auto_close_popup(unanswered_questions, filled_fields):
            print(f"    ⚠️ Too many unanswered questions, auto-closing and saving job for later...")
            
            # Get job details before closing
            try:
                job_title = await page.locator("h1, .job-details-jobs-unified-top-card__job-title").first.inner_text()
            except:
                job_title = f"Job {job_index + 1}"
            
            try:
                company_name = await page.locator(".job-details-jobs-unified-top-card__company-name, .jobs-unified-top-card__company-name").first.inner_text()
            except:
                company_name = "Unknown Company"
            
            job_url = page.url
            
            # Auto-close and save job
            if await auto_close_and_save_job(page, job_title, company_name, job_url, unanswered_questions):
                print(f"    💾 Job saved for later application")
                return False  # Return False to indicate job was saved, not applied
            else:
                print(f"    ⚠️ Failed to auto-close, continuing with application...")
        
        # Process through application steps - allow more steps and better handling
        current_step = 1
        max_steps = 20  # Increased to handle longer forms
        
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
                new_filled_fields, new_unanswered_questions = await auto_fill_form_fields(page)
                
                # Add new unanswered questions to the list
                unanswered_questions.extend(new_unanswered_questions)
                
                # If no new fields were filled, wait for manual input but don't stop
                if new_filled_fields == 0:
                    print(f"    ⏰ No new fields filled, waiting 10 seconds for manual input...")
                    await asyncio.sleep(10)
                    # Continue processing even if no fields were filled
                
                # Check if we've reached the Review button
                review_button = page.locator("button[aria-label='Review your application'], button[data-live-test-easy-apply-review-button], button:has-text('Review')")
                review_count = await review_button.count()
                if review_count > 0:
                    print(f"    🔍 Found Review button on step {current_step + 1}, proceeding to review...")
                    break
                
                current_step += 1
            else:
                print(f"    ⚠️ No Next button found on step {current_step}, checking for Review or Submit button...")
                # Check for Review or Submit button before giving up
                review_button = page.locator("button[aria-label='Review your application'], button[data-live-test-easy-apply-review-button], button:has-text('Review')")
                submit_button = page.locator("button[aria-label='Submit application'], button[data-live-test-easy-apply-submit-button], button:has-text('Submit')")
                
                if await review_button.count() > 0 or await submit_button.count() > 0:
                    print(f"    ✅ Found Review/Submit button, proceeding...")
                    break
                else:
                    print(f"    ⚠️ No navigation buttons found, continuing to next step...")
                    current_step += 1
                    await asyncio.sleep(2)  # Wait a bit before continuing
        
        # Check if we hit the step limit and need to save the job
        if current_step >= max_steps:
            print(f"    ⚠️ Reached maximum step limit ({max_steps}), saving job for later...")
            
            # Get job details before closing
            try:
                job_title = await page.locator("h1, .job-details-jobs-unified-top-card__job-title").first.inner_text()
            except:
                job_title = f"Job {job_index + 1}"
            
            try:
                company_name = await page.locator(".job-details-jobs-unified-top-card__company-name, .jobs-unified-top-card__company-name").first.inner_text()
            except:
                company_name = "Unknown Company"
            
            job_url = page.url
            
            # Auto-close and save job
            if await auto_close_and_save_job(page, job_title, company_name, job_url, unanswered_questions):
                print(f"    💾 Job saved for later due to step limit")
                return False  # Return False to indicate job was saved, not applied
            else:
                print(f"    ⚠️ Failed to auto-close, continuing with application...")
        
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
            saved_count = 0
            job_count = await job_cards.count()
            
            print(f"    📋 Found {job_count} total jobs, checking for Easy Apply...")
            
            # Process jobs to find Easy Apply ones - be more aggressive in searching
            easy_apply_jobs = []
            jobs_checked = 0
            max_jobs_to_check = max(args.max_jobs * 5, 50)  # Check at least 50 jobs or 5x target
            
            print(f"    🔍 Will check up to {max_jobs_to_check} jobs to find {args.max_jobs} Easy Apply opportunities...")
            
            # First pass: check existing loaded jobs
            for i in range(job_count):
                jobs_checked += 1
                job_card = job_cards.nth(i)
                
                # Check if it's an Easy Apply job
                if await is_easy_apply_job(page, job_card):
                    easy_apply_jobs.append(job_card)
                    print(f"    ✅ Easy Apply Job {len(easy_apply_jobs)} found (job {i + 1})")
                else:
                    print(f"    ⏭️ Skipping job {i + 1} (no Easy Apply)")
                
                if len(easy_apply_jobs) >= args.max_jobs:
                    print(f"    🎯 Found enough Easy Apply jobs, stopping search")
                    break
            
            # If we still need more jobs, continue scrolling and searching
            if len(easy_apply_jobs) < args.max_jobs and jobs_checked < max_jobs_to_check:
                print(f"    🔄 Need more jobs, continuing to scroll and search...")
                print(f"    📊 Current status: {len(easy_apply_jobs)}/{args.max_jobs} Easy Apply jobs found")
                
                # Try different search strategies if we're not finding enough jobs
                search_strategies = [
                    "Scroll and load more jobs",
                    "Try different job filters",
                    "Expand search criteria"
                ]
                
                strategy_index = 0
                
                while len(easy_apply_jobs) < args.max_jobs and jobs_checked < max_jobs_to_check:
                    # Scroll to load more jobs
                    print(f"    📜 Strategy {strategy_index + 1}: {search_strategies[strategy_index]}")
                    print(f"    📜 Scrolling to load more jobs... (checked {jobs_checked}, found {len(easy_apply_jobs)})")
                    await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    await asyncio.sleep(3)
                    
                    # Check for new job cards
                    new_job_cards = await find_job_cards(page)
                    new_job_count = await new_job_cards.count()
                    
                    print(f"    📈 Job count: {job_count} -> {new_job_count} (change: {new_job_count - job_count})")
                    
                    if new_job_count > job_count:
                        print(f"    📈 Found {new_job_count - job_count} new jobs, checking them...")
                        
                        # Check new jobs
                        for i in range(job_count, new_job_count):
                            if jobs_checked >= max_jobs_to_check:
                                print(f"    ⚠️ Reached maximum jobs to check limit ({max_jobs_to_check})")
                                break
                                
                            jobs_checked += 1
                            job_card = new_job_cards.nth(i)
                            
                            # Check if it's an Easy Apply job
                            if await is_easy_apply_job(page, job_card):
                                easy_apply_jobs.append(job_card)
                                print(f"    ✅ Easy Apply Job {len(easy_apply_jobs)} found (job {i + 1})")
                            else:
                                print(f"    ⏭️ Skipping job {i + 1} (no Easy Apply)")
                            
                            if len(easy_apply_jobs) >= args.max_jobs:
                                print(f"    🎯 Found enough Easy Apply jobs, stopping search")
                                break
                        
                        job_count = new_job_count
                    else:
                        print(f"    ⏰ No new jobs loaded, trying next strategy...")
                        strategy_index = (strategy_index + 1) % len(search_strategies)
                        
                        if strategy_index == 0:
                            # We've tried all strategies, try one more aggressive scroll
                            print(f"    🔄 Trying more aggressive scrolling...")
                            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                            await asyncio.sleep(5)  # Wait longer
                            
                            new_job_cards = await find_job_cards(page)
                            new_job_count = await new_job_cards.count()
                            
                            print(f"    📈 After aggressive scroll: {job_count} -> {new_job_count}")
                            
                            if new_job_count <= job_count:
                                print(f"    ⚠️ No more jobs can be loaded, stopping search")
                                break
                        else:
                            await asyncio.sleep(2)
            
            print(f"    🎯 Found {len(easy_apply_jobs)} Easy Apply jobs after checking {jobs_checked} total jobs")
            
            # Additional debugging info
            if len(easy_apply_jobs) < args.max_jobs:
                print(f"    ⚠️ Only found {len(easy_apply_jobs)} Easy Apply jobs out of {args.max_jobs} target")
                print(f"    💡 This might be due to:")
                print(f"       - Limited Easy Apply jobs in the search results")
                print(f"       - Need to adjust search criteria")
                print(f"       - LinkedIn's job loading limitations")
                print(f"    🔍 Will proceed with available jobs...")
            
            # Apply to Easy Apply jobs
            for job_index, job_card in enumerate(easy_apply_jobs):
                print(f"    🚀 Processing Easy Apply job {job_index + 1}/{len(easy_apply_jobs)}...")
                
                result = await apply_to_job(page, job_card, job_index)
                if result is True:
                    applied_count += 1
                    print(f"    ✅ Job {job_index + 1} applied successfully")
                elif result is False:
                    saved_count += 1
                    print(f"    💾 Job {job_index + 1} saved for later")
                else:
                    print(f"    ⚠️ Job {job_index + 1} failed to process")
                
                # Continue processing until we've handled enough jobs
                if (applied_count + saved_count) >= args.max_jobs:
                    print(f"    🎯 Reached target of {args.max_jobs} jobs (applied: {applied_count}, saved: {saved_count})")
                    break
                
                # Small delay between applications
                await asyncio.sleep(2)
            
            print(f"\n🎉 Auto-apply session completed!")
            print(f"📊 Jobs applied to: {applied_count}")
            print(f"💾 Jobs saved for later: {saved_count}")
            print(f"📈 Total jobs processed: {applied_count + saved_count}")
            
            # Job search summary
            print(f"\n🔍 Job Search Summary:")
            print(f"   📋 Total jobs found on page: {job_count}")
            print(f"   🔍 Jobs checked for Easy Apply: {jobs_checked}")
            print(f"   ✅ Easy Apply jobs found: {len(easy_apply_jobs)}")
            print(f"   🎯 Target was: {args.max_jobs}")
            
            if len(easy_apply_jobs) < args.max_jobs:
                print(f"\n💡 Why fewer jobs were found:")
                print(f"   - LinkedIn may have limited Easy Apply jobs for this search")
                print(f"   - Search criteria may be too specific")
                print(f"   - Location or job type may have limited opportunities")
                print(f"   - Try adjusting search terms or location")
            
            if applied_count > 0:
                print(f"\n💡 Check your unanswered questions with: python3 tools/answer_questions.py")
            if saved_count > 0:
                print(f"\n💡 Check your saved jobs with: python3 tools/manage_saved_jobs.py")
            
        except Exception as e:
            print(f"❌ Error during execution: {e}")
        
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
