# 🏭 AI Factory Wizard

<p align="center">
  <img src="banner.svg" alt="AI Factory Wizard Banner" width="100%" />
</p>

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://github.com/satrianivzla/ai-factory-wizard/blob/master/README.md)
[![es](https://img.shields.io/badge/lang-es-yellow.svg)](https://github.com/satrianivzla/ai-factory-wizard/blob/master/readme.es.md)

A **Step Wizard**-style web generator built with **FastAPI** that creates repeatable, auditable, editor-agnostic AI-assisted development pipelines (*Software Factories*).

It standardizes agent workflows (**Brain + Spec Writer + TDD Builder + Parallel Reviewers + Deterministic Gatekeeper**) and exports the entire configuration as a `.zip` file ready to extract into any project, whether you use **VS Code** (Cline, Kilo Code, Roo Code, GitHub Copilot, CodeGPT) or standalone editors such as **Google Antigravity**.

---

## ✨ Key Features

* **One-Click Preset Cost Profiles:**
  * **Option A (Maximum Power - Paid):** Configures high-reasoning commercial models (Claude Opus/Sonnet, GPT-4.1, Gemini Pro).
  * **Option B (Zero Cost - Free + Local):** Combines the free **Google AI Studio (Gemini)** tier for planning with local **Ollama** models (`Qwen 2.5 Coder`, `DeepSeek R1`) for unbiased coding and auditing.
* **Interactive Guided Tour:** Includes a hands-on walkthrough using a real-world example (an online store), designed for users with no prior programming experience.
* **Visual Catalog and Multilingual Editor (`i18n`):** A bilingual (**Spanish / English**) interface with **Dark / Light** mode and a built-in web editor for updating `models.json` and `targets.json` without touching code.
* **Deterministic Controls + Git Hooks (`Gatekeeper`):** Includes `gatekeeper.py` and an automatic *Git hook* (`pre-commit`) installer that blocks commits if agents modify critical paths (such as `/migrations`, `/auth`, or `.env`), requiring human approval.

---

## 📂 Project Structure

```text
ai-factory-wizard/
├── main.py                  # FastAPI backend, registry API, and ZIP generator
├── requirements.txt         # Python dependencies
├── diagram.svg              # Vector architecture diagram
├── README.md                # Project documentation
├── registry/                # Catalogs editable in the web interface or manually
│   ├── models.json          # Stations and profiles (Option A vs. Option B)
│   └── targets.json         # Path mappings by editor and extension
├── static/
│   ├── style.css            # Dark / Light mode styles with no external dependencies
│   ├── i18n.js              # Language dictionary (ES / EN) and tour text
│   └── wizard.js            # Reactive Step Wizard logic
└── templates/
    └── index.html           # Web UX/UI
```

---

## 🚀 Installing and Using the Generator

### 1. Clone the repository and install dependencies
```bash
git clone https://github.com
cd ai-factory-wizard

python -m venv .venv
# On Windows (PowerShell):
.venv\Scripts\Activate.ps1
# On Linux / macOS:
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Start the web server
```bash
uvicorn main:app --reload
```
Open `http://127.0.0.1:8000` in your browser, configure your project (or click **🎓 Guided Tour** to see an example), and download the `.zip` file.

---

## 🛠️ Step-by-Step: Using the Factory in VS Code / Antigravity

After downloading `ai-factory-your-project.zip`, follow these steps in your repository:

### Step 1: Extract the files and install the Gatekeeper
1. Extract the contents of the `.zip` directly into your project's **root directory**.
2. *(Recommended, but optional)* Open a terminal in your project root and enable automatic checks before each *commit*:
   ```bash
   python .ai/scripts/install_git_hook.py
   ```

### Step 2: Run the stations in VS Code (Kilo Code / Cline / Roo Code)
The extensions automatically read `.kilocodemodes` / `.roomodes` and show your stations in the mode selector:
1. **`1. Spec Writer (Architect)` mode:** Enter your request (e.g., *"Create the user registration module."*). The agent reads `.ai/brain/architecture.md` and creates a technical plan in `.ai/specs/current-spec.md` without modifying code.
2. **Quick Review:** Read `.ai/specs/current-spec.md` to confirm the plan matches what you want.
3. **`2. Builder (TDD Programmer)` mode:** Tell it, *"Implement the current spec."* The agent writes unit tests first, then writes code until they pass and verifies the *Brain* rules.
4. **`3. Auditor Reviewer` mode:** Ask it to *"Audit the current changes"* to identify vulnerabilities or technical debt before wrapping up.

### Step 3: Run it in Google Antigravity
Antigravity automatically detects `.agent/rules/factory-rules.md` and `GEMINI.md` as workspace-wide context:
1. Open the agent panel in **Planning** mode and ask: *"Read `.ai/brain/architecture.md` and generate a spec in `.ai/specs/` for [your task]."*
2. After approving the plan in the artifact, switch to execution so it can implement the plan using the TDD workflow defined in the rules.

### Step 4: Deterministic auditing (`Gatekeeper`)
When you run `git commit` (or execute `python .ai/scripts/gatekeeper.py`), the script inspects the modified files:
* If no critical paths are affected, it approves the change (`[SAFE]`).
* If sensitive files are affected (`/auth`, `/migrations`, `.env`), it blocks the *commit* (`[ALERT] HUMAN APPROVAL REQUIRED`) so you can review the `git diff` manually.

---

## 🤝 Contributions (Adding Languages or Models)

This project is designed to accept contributions without changes to the backend:
* **New Languages:** Add a language key (e.g., `pt`, `fr`, `de`) to `static/i18n.js`.
* **New Models or Editors:** Edit `registry/models.json` or `registry/targets.json` (or use the **⚙️ Edit Models / Editors** button in the web interface) and submit a *Pull Request*.

---

## License

See Creative Commons Zero v1.0 Universal
