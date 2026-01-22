# 🚀 Auto Claude Enhanced - Installation Guide

Simple step-by-step guide to install and use the enhanced version with parallel multi-agent execution.

---

## Choose Your Path

**Option A: GUI (Recommended)** - Download and run the desktop app
**Option B: CLI** - Run from command line for advanced users

---

## Option A: GUI Installation (Easy!) 🖱️

### Step 1: Download

Download the latest release for your operating system:

**Windows:**
```
Auto-Claude-Enhanced-win32-x64.exe
```

**macOS (Apple Silicon):**
```
Auto-Claude-Enhanced-darwin-arm64.dmg
```

**macOS (Intel):**
```
Auto-Claude-Enhanced-darwin-x64.dmg
```

**Linux:**
```
Auto-Claude-Enhanced-linux-x86_64.AppImage
```

### Step 2: Install

**Windows:** Double-click the `.exe` file and follow the installer

**macOS:** Open the `.dmg` file and drag to Applications

**Linux:** Make it executable and run:
```bash
chmod +x Auto-Claude-Enhanced-linux-x86_64.AppImage
./Auto-Claude-Enhanced-linux-x86_64.AppImage
```

### Step 3: First Launch

1. **Open the app**
2. **Connect Claude:**
   - Click "Connect Claude"
   - Follow the OAuth setup
   - Sign in with your Claude Pro/Max account

3. **Open Your Project:**
   - Click "Open Project"
   - Select your git repository folder
   - ✅ Done!

### Step 4: Create a Task with Subtasks

1. Click **"New Task"** button
2. Enter task details:
   - **Title:** "Build user authentication"
   - **Description:** What you want to build
3. Click **"Create"**

The app will:
- Generate an implementation plan with subtasks
- Show dependencies between subtasks
- Run multiple agents in parallel when possible!

### Step 5: Watch It Work! 👀

- **Kanban Board:** See all your tasks
- **Click any task** to expand and see subtasks
- **Progress bars** show completion
- **Dependencies** shown with chain icons
- **Multiple agents** work simultaneously on independent subtasks

**That's it! You're done!** 🎉

---

## Option B: CLI Installation (Advanced) 💻

### Prerequisites

- Python 3.10 or higher
- Node.js 18 or higher
- Git
- Claude Pro/Max subscription

### Step 1: Clone the Repository

```bash
git clone https://github.com/Turtles-AI-Lab/auto-claude-enhanced.git
cd auto-claude-enhanced
```

### Step 2: Install Dependencies

```bash
# Install all dependencies (frontend + backend)
npm run install:all
```

Or install separately:

```bash
# Backend (Python)
cd apps/backend
pip install -r requirements.txt

# Frontend (Node.js)
cd ../frontend
npm install
```

### Step 3: Set Up Claude CLI

```bash
# Install Claude Code CLI globally
npm install -g @anthropic-ai/claude-code

# Authenticate
claude setup-token
```

### Step 4: Run Auto Claude Enhanced

**Option 1: Desktop App (Development Mode)**
```bash
npm run dev
```

**Option 2: Command Line Only**
```bash
cd apps/backend

# Create a spec interactively
python spec_runner.py --interactive

# Run the build
python run.py --spec 001

# With parallel execution (uses new parallel executor)
python run.py --spec 001 --parallel --workers 3
```

---

## 📝 Using Parallel Multi-Agent Execution

### Quick Start Example

**1. Create a project with multiple subtasks:**

```bash
cd your-project
mkdir -p auto-claude/specs/001-user-auth
```

**2. Create `implementation_plan.json`:**

```json
{
  "title": "User Authentication System",
  "workflow_type": "feature",
  "phases": [
    {
      "phase": 1,
      "name": "Database Setup",
      "subtasks": [
        {
          "id": "1",
          "title": "Create user table",
          "description": "Set up users table with email, password hash",
          "status": "pending"
        },
        {
          "id": "2",
          "title": "Add database indexes",
          "description": "Add indexes for performance",
          "status": "pending",
          "depends_on": ["1"]
        }
      ]
    },
    {
      "phase": 2,
      "name": "API Development",
      "depends_on": [1],
      "subtasks": [
        {
          "id": "3",
          "title": "Create login endpoint",
          "description": "POST /api/auth/login",
          "status": "pending"
        },
        {
          "id": "4",
          "title": "Create register endpoint",
          "description": "POST /api/auth/register",
          "status": "pending"
        }
      ]
    }
  ]
}
```

**3. Run with parallel execution:**

**GUI:**
- Just click "Start" - parallel execution is automatic!
- Watch multiple subtasks run at once

**CLI:**
```bash
python run.py --spec 001 --parallel --workers 3
```

**What happens:**
1. Subtask #1 runs first
2. Once #1 completes, #2 starts (has dependency)
3. After phase 1 completes, #3 and #4 run **IN PARALLEL** ⚡

---

## 🎯 Key Features You Get

### 1. Visual Subtask Progress
- Expandable subtask lists in every task card
- Progress bars showing completion
- Status badges (pending/in-progress/completed/failed)

### 2. Dependency Management
- Define which subtasks depend on others
- System automatically waits for dependencies
- Visual indicators show dependencies

### 3. Parallel Execution
- Up to 3 agents work simultaneously (configurable)
- Respects dependencies automatically
- 2-3x faster for independent subtasks

---

## 🔧 Configuration

### Adjust Parallel Workers (CLI)

Edit `apps/backend/core/parallel_executor.py`:

```python
# Change max_parallel default (line ~12)
def get_available_subtasks(spec_dir: Path, max_parallel: int = 5):  # ← Change from 3 to 5
```

Or pass via command line:
```bash
python run.py --spec 001 --workers 5
```

### Adjust in GUI

Settings → Agent Configuration → Max Parallel Agents: `3` (default)

---

## 🐛 Troubleshooting

### "No subtasks found"
- Check `implementation_plan.json` exists in your spec directory
- Verify JSON is valid

### "Dependencies not resolving"
- Ensure `depends_on` uses correct subtask IDs (must match exactly)
- Check that dependent subtasks are in the same or later phases

### "Agents not running in parallel"
- Verify subtasks don't have circular dependencies
- Check that you're using `--parallel` flag (CLI)
- GUI automatically uses parallel execution

### "Build fails immediately"
- Run `claude setup-token` to authenticate
- Verify you have Claude Pro/Max subscription
- Check project is a git repository

---

## 📚 Examples

### Example 1: Simple Feature (No Dependencies)

All subtasks run in parallel!

```json
{
  "phases": [{
    "phase": 1,
    "name": "UI Components",
    "subtasks": [
      {"id": "1", "title": "Create button component", "status": "pending"},
      {"id": "2", "title": "Create input component", "status": "pending"},
      {"id": "3", "title": "Create card component", "status": "pending"}
    ]
  }]
}
```

**Result:** All 3 run at once! ⚡⚡⚡

### Example 2: Sequential with Dependencies

```json
{
  "phases": [{
    "phase": 1,
    "name": "Backend API",
    "subtasks": [
      {"id": "1", "title": "Setup Express server", "status": "pending"},
      {"id": "2", "title": "Add middleware", "status": "pending", "depends_on": ["1"]},
      {"id": "3", "title": "Create routes", "status": "pending", "depends_on": ["1", "2"]}
    ]
  }]
}
```

**Result:** 1 → 2 → 3 (sequential)

### Example 3: Mixed (Optimal Performance!)

```json
{
  "phases": [{
    "phase": 1,
    "name": "Full Stack Feature",
    "subtasks": [
      {"id": "1", "title": "Database schema", "status": "pending"},
      {"id": "2", "title": "API endpoints", "status": "pending", "depends_on": ["1"]},
      {"id": "3", "title": "Frontend UI", "status": "pending"},
      {"id": "4", "title": "Tests", "status": "pending", "depends_on": ["2", "3"]}
    ]
  }]
}
```

**Result:**
1. Task 1 runs alone
2. Tasks 2 and 3 run **IN PARALLEL** ⚡⚡
3. Task 4 runs last (waits for 2 and 3)

---

## ✅ Verification

Test your installation:

**GUI:**
1. Open the app
2. Create a test task
3. Check that subtasks appear when you click the task
4. Verify progress bar shows

**CLI:**
```bash
cd apps/backend
python -c "from core.parallel_executor import get_available_subtasks; print('✅ Parallel executor installed!')"
```

Should print: `✅ Parallel executor installed!`

---

## 🎉 You're All Set!

Now you can:
- ✅ Run Auto Claude Enhanced
- ✅ Create tasks with subtask dependencies
- ✅ Execute multiple agents in parallel
- ✅ Track progress with beautiful UI

**Need help?** Open an issue at: https://github.com/Turtles-AI-Lab/auto-claude-enhanced/issues

---

**Happy coding! 🚀**
