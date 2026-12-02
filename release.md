## 🏭 Welcome to AI Factory Wizard v1.0.0!

Stop being the bottleneck by chatting line-by-line with AI coding assistants. **AI Factory Wizard** is a visual, FastAPI-powered Step Wizard that generates repeatable, auditable, and TDD-driven **AI Software Factories** ready to extract into any repository.

Whether you use **VS Code** (Cline, Kilo Code, Roo Code, GitHub Copilot, CodeGPT) or **Google Antigravity**, this tool builds the persistent memory, custom agent stations, reusable skills, and deterministic Git guardrails your project needs in seconds.

---

### ✨ Key Highlights in v1.0.0

* **⚡ 1-Click Budget & Model Profiles:**
  * **Option A (Max Power - Paid APIs):** Pre-configured for high-reasoning commercial models (Claude Opus/Sonnet, GPT-4.1, Gemini Pro).
  * **Option B (Zero Cost - Free + Local):** Combines **Google AI Studio (Gemini Free Tier)** for planning with local **Ollama** models (`Qwen 2.5 Coder`, `DeepSeek R1`) for TDD coding and unbiased security audits.
* **🧠 Persistent Project Brain (`.ai/brain/`):** Generates `architecture.md` and `lessons.md` so agents never forget your tech stack, conventions, or resolved bugs.
* **🛠️ Reusable Agent Skills (`.ai/skills/` & `.agent/skills/`):** Includes standardized playbooks for **TDD Feature Development**, **Production Bug Fixing**, and **Security Auditing**.
* **🛡️ Deterministic Git Gatekeeper (`.ai/scripts/gatekeeper.py`):** Includes a one-click `pre-commit` Git Hook installer that inspects `git diff` and blocks automatic commits whenever critical paths (`/auth`, `/migrations`, `.env`, `composer.json`, `package.json`, `requirements.txt`) are modified without human review.
* **🎓 Interactive Guided Tour:** Built-in walkthrough using a real-world e-commerce example so non-programmers and newcomers can understand agentic workflows immediately.
* **🌐 Bilingual UI & Live Registry Editor:** Full **English / Spanish (`i18n.js`)** support, **Dark / Light Mode**, and an in-browser JSON editor to customize `models.json` and `targets.json` without touching Python code.

---

### 🚀 Quick Start

```bash
git clone https://github.com
cd ai-factory-wizard
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```
Open `http://127.0.0.1:8000`, configure your assembly line, download the `.zip`, and extract it into your target project's root folder.

---

### 🤝 How to Contribute
This project is built to be easily extended by the community without modifying backend logic:
* **Add a Language:** Submit a PR adding your locale key to `static/i18n.js`.
* **Add New Models or Editors:** Update `registry/models.json` or `registry/targets.json`.

If you find this useful, please ⭐ star the repository and share your feedback in the Issues!
