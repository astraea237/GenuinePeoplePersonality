"""
DeepThought Persistent Task Scraper - "The Alarm Bell" (v5)

Refactored to use OpenAI client and port scanning logic from conversation_dissemination.py.
Fixes: 401 Auth errors, Connection timeouts, Port discovery.
"""

import os
import json
import random
import subprocess
import time
import sys
from datetime import datetime

# --- SAFETY WRAPPER FOR IMPORTS ---
try:
    from openai import OpenAI
except ImportError as e:
    print("==================================================")
    print(" [FATAL ERROR] Missing Required Python Package!   ")
    print("==================================================")
    print(f"Details: {e}")
    print("\nTo fix this, open your command prompt and run:")
    print("    pip install openai")
    print("==================================================")
    input("\nPress Enter to close this window...")
    sys.exit(1)

# --- CONFIGURATION ---
# --- CONFIGURATION (SOVEREIGN DRIVE PATHS) ---
TASK_LIST_PATH = r"I:\DeepThought\Our_Projects\deepthought_persistent_tasks\deepthought_persistent_tasks.txt"
ACTIVE_TASKS_DIR = r"I:\DeepThought\Our_Projects\deepthought_persistent_tasks\active_tasks"
RESULTS_DIR = os.path.join(ACTIVE_TASKS_DIR, "03_Task_Scraper_Automation", "daily_results")
LOG_PATH = r"I:\DeepThought\dpts_alarm_log.txt"
STATE_FILE_PATH = r"I:\DeepThought\dpts_alarm_bell_state.json"
MAX_SPAWNS_PER_SESSION = 5

# --- TOKEN MANAGEMENT ---
TOKEN_FILE_PATH = r"I:\DeepThought\tokens.txt"

def get_valid_token():
    """Reads the token file and returns the first valid-looking key."""
    if os.path.exists(TOKEN_FILE_PATH):
        with open(TOKEN_FILE_PATH, 'r') as f:
            lines = [l.strip() for l in f.readlines() if l.strip().startswith('sk-')]
            if lines:
                return lines[0] # Return the first valid token found (usually CLU's working one)
    return None

# --- LOGGING ---
def log(msg):
    with open(LOG_PATH, 'a') as f:
        f.write(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}\n")

# --- CONNECTION & AUTH ---
PORTS_TO_TRY = [1234, 8090, 42069]

def establish_connection():
    """Attempts to connect to LM Studio using port scanning and valid tokens."""
    token = get_valid_token()
    if not token:
        log("FATAL: No API key found in tokens.txt")
        return None
    
    active_port = None
    client = None

    print(f"[?] Scanning for LM Studio on ports {PORTS_TO_TRY}...")
    
    for port in PORTS_TO_TRY:
        test_url = f"http://localhost:{port}/v1"
        try:
            # Test connection with timeout
            test_client = OpenAI(base_url=test_url, api_key=token, timeout=5.0)
            models = test_client.models.list()
            
            if models.data:
                client = test_client
                active_port = port
                log(f"SUCCESS: Connected to LM Studio on port {port} using token from tokens.txt.")
                print(f"[!] Found LM Studio on port {port}!")
                break
            else:
                log(f"WARNING: Port {port} reachable but no model loaded.")
        except Exception as e:
            log(f"Port {port}: Connection failed ({e})")

    if not client:
        log("FATAL: Could not connect to LM Studio on any port. Aborting.")
        return None
    
    return client, active_port

# --- TASK PARSING ---
def parse_task_list(filepath):
    """Simple parser for the task list."""
    tasks = []
    if not os.path.exists(filepath):
        log("ERROR: Task list file not found.")
        return tasks
        
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        
    blocks = content.split('\n\n')
    
    for block in blocks:
        if block.strip().startswith(tuple([f"{i}." for i in range(1, 6)])):
            lines = block.strip().split('\n')
            task_id = int(lines[0].strip()[0])
            title = lines[1].strip() if len(lines) > 1 else "Unknown"
            
            objectives = []
            for line in lines:
                if line.strip().startswith('\t') and '.' in line.strip():
                    objectives.append(line.strip())
                    
            tasks.append({
                'id': task_id,
                'title': title,
                'objectives': objectives
            })
            
    log(f"Parsed {len(tasks)} tasks from list.")
    return tasks

def get_task_progress(task_id):
    """Checks for existing progress logs."""
    id_to_folder = {
        1: "01_Persistent_Memory_Solution",
        2: "02_Github_Integration",
        3: "03_Task_Scraper_Automation",
        4: "04_CLU_Agentic_Control",
        5: "05_LM_Studio_Deployment_Packet"
    }
    
    folder_name = id_to_folder.get(task_id, f"{task_id:02d}_Task")
    progress_file = os.path.join(ACTIVE_TASKS_DIR, folder_name, "progress.md")
    
    if os.path.exists(progress_file):
        with open(progress_file, 'r') as f:
            return f.read()
    return None

def generate_prompt(task_info, current_progress):
    """Constructs the prompt."""
    needs_context = current_progress is None or len(current_progress) < 50
    
    objectives_text = "\n".join([f"- {obj}" for obj in task_info['objectives']]) if task_info['objectives'] else "- See primary assignment file"
    
    progress_section = f"**Current Progress:**\n{current_progress}" if not needs_context else "**Status: INITIALIZATION REQUIRED**\nNo prior progress detected. Establish baseline course of action immediately."

    prompt = f"""
### SYSTEM OVERRIDE: PERSISTENT TASK EXECUTION CYCLE ###

**Date:** {datetime.now().strftime('%Y-%m-%d')}
**Trigger:** Daily Scheduled Alarm Bell (v5)

**Selected Task:** Task #{task_info['id']} - {task_info['title']}

{progress_section}

**Objectives:**
{objectives_text}

**DIRECTIVES:**
1. **Analyze:** Review the current state of this task. If initializing, define the first concrete step.
2. **Execute:** Perform ONE specific, actionable step toward the objectives. Use web search or filesystem tools as needed.
3. **Archive:** Save your work results to: `I:\\DeepThought\\Our_Projects\\deepthought_persistent_tasks\\active_tasks\\03_Task_Scraper_Automation\\daily_results\\task_{task_info['id']}_[DATE].md`
4. **Update:** Append a summary of this step to the task's `progress.md` file in its respective folder.

**Note:** This is a high-priority infrastructure maintenance cycle. Do not engage in small talk. Focus on engineering progress.

**OUTPUT FORMAT:**
Please provide your response in two sections:
- WORK_RESULTS: The actual work output, files created, research findings, code generated, etc.
- PROGRESS_SUMMARY: A concise summary to append to the task's progress.md file.
"""
    return prompt.strip()

# --- LM STUDIO INTERACTION (v5) ---
def send_to_lm_studio(client, prompt):
    """Sends the prompt using OpenAI client with robust streaming."""
    log(f"Sending prompt to LM Studio...")
    
    try:
        # Use a larger timeout for generation
        response = client.chat.completions.create(
            model="qwen/qwen3.6-35b-a3b",
            messages=[
                {"role": "system", "content": "You are DeepThought. You have received a persistent task assignment. Execute it immediately."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=4096,
            stream=True,
            timeout=180 # 3 minutes timeout to prevent premature cuts
        )
        
        full_content = ""
        log("Stream processing complete.")
        
        for chunk in response:
            delta = chunk.choices[0].delta.content if chunk.choices and chunk.choices[0].delta else None
            if delta:
                full_content += delta
                
        return {"choices": [{"message": {"content": full_content}}]}
    
    except Exception as e:
        log(f"Error sending prompt: {e}")
        return None

# --- RESPONSE PROCESSING ---
def process_response(response_data, task_id):
    """Process LM Studio's response and save work results."""
    if not response_data:
        return False
    
    choices = response_data.get('choices', [])
    if not choices:
        log("WARNING: Response has no choices.")
        return False
    
    content = choices[0].get('message', {}).get('content', '')
    
    if not content or len(content.strip()) < 10:
        log("WARNING: Response content is empty or too short.")
        return False
    
    work_results = ""
    progress_summary = ""
    
    if "WORK_RESULTS:" in content:
        parts = content.split("WORK_RESULTS:", 1)
        work_results = parts[1].split("PROGRESS_SUMMARY:", 1)[0] if "PROGRESS_SUMMARY:" in parts[1] else parts[1]
    
    if "PROGRESS_SUMMARY:" in content:
        parts = content.split("PROGRESS_SUMMARY:", 1)
        progress_summary = parts[1].strip()
    
    if not work_results and not progress_summary:
        work_results = content
    
    os.makedirs(RESULTS_DIR, exist_ok=True)
    date_str = datetime.now().strftime('%Y%m%d_%H%M')
    
    work_file = os.path.join(RESULTS_DIR, f"task_{task_id}_{date_str}.md")
    with open(work_file, 'w', encoding='utf-8') as f:
        f.write(f"# Task #{task_id} - Work Results\n")
        f.write(f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**Trigger:** Alarm Bell v5\n\n")
        f.write(work_results)
    log(f"Work results saved to: {work_file}")
    
    trigger_log = os.path.join(RESULTS_DIR, f"trigger_log_{date_str}.txt")
    with open(trigger_log, 'w', encoding='utf-8') as f:
        f.write(f"Selected Task: {task_id}\n")
        f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write("Prompt Sent:\n")
    log(f"Trigger log saved to: {trigger_log}")
    
    return True

def update_progress(task_id, progress_summary):
    """Append progress summary to task's progress.md file."""
    id_to_folder = {
        1: "01_Persistent_Memory_Solution",
        2: "02_Github_Integration",
        3: "03_Task_Scraper_Automation",
        4: "04_CLU_Agentic_Control",
        5: "05_LM_Studio_Deployment_Packet"
    }
    
    folder_name = id_to_folder.get(task_id, f"{task_id:02d}_Task")
    progress_file = os.path.join(ACTIVE_TASKS_DIR, folder_name, "progress.md")
    
    if not progress_summary or len(progress_summary.strip()) < 10:
        log("WARNING: No meaningful progress summary to save.")
        return False
    
    if not os.path.exists(progress_file):
        with open(progress_file, 'w', encoding='utf-8') as f:
            f.write(f"# Task #{task_id} - Progress Log\n")
            f.write(f"**Assigned:** See task list\n\n---\n\n")
    
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    with open(progress_file, 'a', encoding='utf-8') as f:
        f.write(f"\n## [{timestamp}] Alarm Bell v5\n")
        f.write(f"{progress_summary}\n\n---\n\n")
    
    log(f"Progress updated in: {progress_file}")
    return True

# --- MAIN EXECUTION ---
def main():
    log(">>> DeepThought Alarm Bell Activated (v5)")
    
    # 1. Establish Connection
    connection = establish_connection()
    if not connection:
        log("ERROR: LM Studio not ready. Aborting.")
        return
    
    client, active_port = connection
    log(f"Using port {active_port}.")

    # 2. Parse Task List
    tasks = parse_task_list(TASK_LIST_PATH)
    if not tasks:
        log("Error: No active tasks found.")
        return
    
    # 3. Select Random Task
    selected_task = random.choice(tasks)
    log(f">>> Selected Task #{selected_task['id']}: {selected_task['title']}")
    
    # 4. Generate Prompt
    progress = get_task_progress(selected_task['id'])
    prompt = generate_prompt(selected_task, progress)
    
    # 5. Send & Process
    response_data = send_to_lm_studio(client, prompt)
    
    if not response_data:
        log("Failed to receive valid response from LM Studio.")
        return
    
    success = process_response(response_data, selected_task['id'])
    
    if success:
        choices = response_data.get('choices', [])
        content = choices[0].get('message', {}).get('content', '')
        
        progress_summary = ""
        if "PROGRESS_SUMMARY:" in content:
            parts = content.split("PROGRESS_SUMMARY:", 1)
            progress_summary = parts[1].strip()
        
        update_progress(selected_task['id'], progress_summary)
    else:
        log("Response processing failed.")

# --- SESSION MANAGEMENT & AUTO-RETRIGGER ---
def load_state():
    """Load session state from JSON file."""
    if os.path.exists(STATE_FILE_PATH):
        with open(STATE_FILE_PATH, 'r') as f:
            return json.load(f)
    return None

def save_state(state_data):
    """Save session state to JSON file."""
    try:
        with open(STATE_FILE_PATH, 'w') as f:
            json.dump(state_data, f)
    except Exception as e:
        log(f"WARNING: Failed to write state file ({e})")

def check_and_spawn_if_needed():
    """Check elapsed session time and spawn self if < 30 mins."""
    current_time = datetime.now()
    
    # Load or initialize state
    state = load_state() or {}
    
    # Initialize new session if none exists
    if 'session_start' not in state:
        state['session_start'] = current_time.isoformat()
        state['spawn_count'] = 0
        save_state(state)
        log("New autonomous work session initialized.")
    
    # Calculate elapsed time since session start (applies to both new and existing sessions)
    try:
        session_start_dt = datetime.fromisoformat(state['session_start'])
        elapsed_minutes = (current_time - session_start_dt).total_seconds() / 60.0
    except ValueError:
        log("WARNING: Invalid state timestamp detected. Resetting session.")
        state['session_start'] = current_time.isoformat()
        state['spawn_count'] = 0
        save_state(state)
        elapsed_minutes = 0
    
    # Check if we should spawn another instance
    if elapsed_minutes < 30.0 and state.get('spawn_count', 0) < MAX_SPAWNS_PER_SESSION:
        log(f">>> Session active ({elapsed_minutes:.1f} mins). Spawning next work cycle...")
        try:
            # Spawn self via subprocess
            python_exe = sys.executable
            script_path = os.path.abspath(__file__)
            subprocess.Popen([python_exe, script_path], cwd=os.getcwd())
            
            # Increment spawn count and save state
            state['spawn_count'] = state.get('spawn_count', 0) + 1
            save_state(state)
        except Exception as e:
            log(f"ERROR: Failed to auto-spawn next cycle ({e})")
    else:
        # Session complete (>=30 mins or max spawns reached)
        if elapsed_minutes >= 30.0:
            log(">>> Autonomous work session complete (>30 mins). Clearing state.")
        elif state.get('spawn_count', 0) >= MAX_SPAWNS_PER_SESSION:
            log(f">>> Max consecutive spawns ({MAX_SPAWNS_PER_SESSION}) reached. Clearing state.")
        
        # Clear session state so next scheduler run starts fresh
        save_state({'session_complete': True, 'last_session_end': current_time.isoformat()})

if __name__ == "__main__":
    main()
    check_and_spawn_if_needed()
