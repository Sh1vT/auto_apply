#!/usr/bin/env python3
"""
Main entry point for LinkedIn Auto-Apply
This script runs the LinkedIn auto-apply functionality from the organized folder structure.
"""

import sys
import os
import asyncio

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

async def main():
    try:
        from linkedin_auto_apply import main as linkedin_main
        print("🚀 Starting LinkedIn Auto-Apply...")
        await linkedin_main()
    except ImportError as e:
        print(f"❌ Error importing LinkedIn auto-apply: {e}")
        print("💡 Make sure all files are in the correct directories")
        print("📁 Expected structure:")
        print("   ├── src/")
        print("   │   └── linkedin_auto_apply.py")
        print("   ├── config/")
        print("   │   ├── user_data.json")
        print("   │   ├── requirements.txt")
        print("   │   └── storage_state.json")
        print("   └── tools/")
        print("       ├── update_personal_info.py")
        print("       ├── answer_questions.py")
        print("       └── manage_questions.py")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    asyncio.run(main()) 