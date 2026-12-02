# -*- coding: utf-8 -*-
import io
import json
import re
import zipfile
from pathlib import Path
from typing import Any, Dict, List
from fastapi import Body, FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

app = FastAPI(title="AI Factory Wizard")
BASE_DIR = Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


def load_registry(filename: str) -> dict:
    with open(BASE_DIR / "registry" / filename, "r", encoding="utf-8") as f:
        return json.load(f)


def save_registry(filename: str, data: dict) -> None:
    with open(BASE_DIR / "registry" / filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def validate_registry(reg_name: str, payload: Dict[str, Any]) -> None:
    if reg_name == "models":
        stations = payload.get("stations")
        if not isinstance(stations, list):
            raise HTTPException(status_code=400, detail="models.json must contain a stations array")
        for station in stations:
            if not isinstance(station, dict) or not isinstance(station.get("id"), str):
                raise HTTPException(status_code=400, detail="Each station must contain a string id")
            for profile in ("option_a", "option_b"):
                if not isinstance(station.get(profile), dict):
                    raise HTTPException(status_code=400, detail=f"Station {station.get('id')} must contain {profile}")
                if not isinstance(station[profile].get("model"), str):
                    raise HTTPException(status_code=400, detail=f"Station {station.get('id')} has an invalid model")
    else:
        targets = payload.get("targets")
        if not isinstance(targets, list):
            raise HTTPException(status_code=400, detail="targets.json must contain a targets array")
        for target in targets:
            if not isinstance(target, dict) or not isinstance(target.get("id"), str):
                raise HTTPException(status_code=400, detail="Each target must contain a string id")
            if not isinstance(target.get("output_path"), str):
                raise HTTPException(status_code=400, detail=f"Target {target.get('id')} has an invalid output_path")
            for path_key in ("output_path", "custom_modes_path"):
                path_value = target.get(path_key)
                if path_value is not None and (
                    not isinstance(path_value, str)
                    or path_value.startswith("/")
                    or path_value.startswith("\\")
                    or ".." in Path(path_value.replace("\\", "/")).parts
                ):
                    raise HTTPException(status_code=400, detail=f"Target {target.get('id')} has an unsafe {path_key}")


class FactoryConfig(BaseModel):
    project_name: str = Field(min_length=1)
    stack: str = ""
    architecture_rules: str = ""
    critical_paths: List[str] = Field(default_factory=list)
    budget_profile: str = ""
    selected_targets: List[str] = Field(default_factory=list)
    station_models: Dict[str, str] = Field(default_factory=dict)
    include_git_hook: bool = True


def build_brain_md(cfg: FactoryConfig) -> str:
    return f"""# PROJECT BRAIN: {cfg.project_name}
> Memoria persistente de la AI Factory / Persistent AI Factory Memory.

## 1. Stack Tecnologico / Tech Stack
{cfg.stack}

## 2. Reglas de Arquitectura / Architecture Rules
{cfg.architecture_rules}

## 3. Rutas Criticas / Critical Paths (Human Approval Required)
{chr(10).join(f"- `{p}`" for p in cfg.critical_paths)}

## 4. Registro de Lecciones / Lessons Log
- Initialized with AI Factory Wizard. TDD required before closing tasks.
"""


def build_master_instructions(cfg: FactoryConfig) -> str:
    return f"""# AI FACTORY INSTRUCTIONS - {cfg.project_name.upper()}

You are part of an audited software assembly line. Follow every station strictly.

## Mandatory Station Workflow
1. **Context**: Read `.ai/brain/architecture.md` before planning or coding.
2. **Station 1 - Spec Writer ({cfg.station_models.get('spec_writer')})**: Write a technical spec in `.ai/specs/current-spec.md`. Do NOT modify source code yet.
3. **Station 2 - Builder ({cfg.station_models.get('builder')})**: Implement using TDD (write failing test -> write code -> pass test).
4. **Station 3 - Parallel Reviewers**:
   - Security & Architecture: `{cfg.station_models.get('reviewer_sec')}`
   - UI/UX & Code Quality: `{cfg.station_models.get('reviewer_ux')}`
5. **Station 4 - Deterministic Gatekeeper**: Run `python .ai/scripts/gatekeeper.py` before committing.

## Inbreakable Rules
{cfg.architecture_rules}
"""


def build_custom_modes_json(cfg: FactoryConfig) -> str:
    modes = {
        "customModes": [
            {
                "slug": "factory-spec",
                "name": "1. Spec Writer (Architect)",
                "roleDefinition": f"You are the Spec Writer using {cfg.station_models.get('spec_writer')}. Read .ai/brain/architecture.md and create specs in .ai/specs/ without editing source code.",
                "groups": ["read", "edit"]
            },
            {
                "slug": "factory-builder",
                "name": "2. Builder (TDD Coder)",
                "roleDefinition": f"You are the Builder using {cfg.station_models.get('builder')}. Implement the spec strictly following TDD and .ai/brain/architecture.md.",
                "groups": ["read", "edit", "command"]
            },
            {
                "slug": "factory-reviewer",
                "name": "3. Auditor Reviewer",
                "roleDefinition": f"You are the Auditor using {cfg.station_models.get('reviewer_sec')}. Audit security, tech debt, and architecture compliance.",
                "groups": ["read", "command"]
            }
        ]
    }
    return json.dumps(modes, indent=2, ensure_ascii=False)


def build_gatekeeper_py(cfg: FactoryConfig) -> str:
    paths_repr = json.dumps(cfg.critical_paths)
    safe_project_name = cfg.project_name.replace("\r", " ").replace("\n", " ").replace('"""', "''")
    return f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deterministic Gatekeeper - AI Factory ({safe_project_name})
"""
import subprocess
import sys
import posixpath

CRITICAL_PATHS = {paths_repr}


def get_changed_files():
    res = subprocess.run(["git", "diff", "--cached", "--name-only"], capture_output=True, text=True, check=False)
    files = [line.strip() for line in res.stdout.splitlines() if line.strip()]
    if not files:
        res = subprocess.run(["git", "diff", "--name-only", "HEAD"], capture_output=True, text=True, check=False)
        files = [line.strip() for line in res.stdout.splitlines() if line.strip()]
    if res.stderr.strip():
        print(f"[ERROR] Git audit failed: {{res.stderr.strip()}}", file=sys.stderr)
        sys.exit(2)
    return files


def is_critical_path(file_path, critical_path):
    normalized_file = posixpath.normpath(file_path.replace("\\\\", "/")).strip("/")
    normalized_critical = posixpath.normpath(critical_path.replace("\\\\", "/")).strip("/")
    if not normalized_file or not normalized_critical:
        return False

    if "/" not in normalized_critical:
        return normalized_critical in normalized_file.split("/")

    return normalized_file == normalized_critical or normalized_file.startswith(normalized_critical + "/")


def main():
    files = get_changed_files()
    if not files:
        print("[OK] No pending changes to audit.")
        sys.exit(0)

    requires_human = False
    reasons = []

    for f in files:
        for crit in CRITICAL_PATHS:
            if is_critical_path(f, crit):
                requires_human = True
                reasons.append(f"Touches critical path: {{f}}")

    print("=== AI FACTORY GATEKEEPER REPORT ===")
    print(f"Modified files ({{len(files)}}): {{', '.join(files)}}")

    if requires_human:
        print("\\n[ALERT] HUMAN APPROVAL REQUIRED (PR GATE):")
        for r in reasons:
            print(f"   - {{r}}")
        print("Review manually or bypass with: git commit --no-verify")
        sys.exit(1)
    else:
        print("\\n[SAFE] Change passes automated risk thresholds.")
        sys.exit(0)


if __name__ == "__main__":
    main()
'''


def build_git_hook_installer() -> str:
    return '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import shutil
import stat
from pathlib import Path

hook_dir = Path(".git/hooks")
if not hook_dir.exists():
    print("[ERROR] Run this script from the root of a valid git repository.")
    exit(1)

target_hook = hook_dir / "pre-commit"
hook_content = """#!/bin/sh
python .ai/scripts/gatekeeper.py
"""
target_hook.write_text(hook_content, encoding="utf-8")
st = os.stat(target_hook)
os.chmod(target_hook, st.st_mode | stat.S_IEXEC)
print("[OK] Git pre-commit hook installed! Gatekeeper will run automatically on every commit.")
'''

def build_skills_files() -> Dict[str, str]:
    return {
        ".ai/skills/tdd-feature.md": """# SKILL: Desarrollo de Funcionalidad (TDD)
1. Lee `.ai/brain/architecture.md` y `.ai/specs/current-spec.md`.
2. Escribe primero los tests unitarios/integración cubriendo casos de éxito y error.
3. Ejecuta la suite de pruebas y verifica que fallen (Red).
4. Escribe el código mínimo necesario para que pasen (Green).
5. Refactoriza manteniendo los tests en verde y registra aprendizajes en `.ai/brain/lessons.md`.
""",
        ".ai/skills/bug-fix.md": """# SKILL: Resolución de Bugs en Producción
1. Analiza el traceback o reporte del error sin adivinar la causa.
2. Crea un test automatizado que reproduzca exactamente el fallo.
3. Corrige el código fuente hasta que el test de reproducción pase.
4. Ejecuta toda la suite de tests para descartar regresiones.
""",
        ".ai/skills/security-audit.md": """# SKILL: Auditoría Rápida de Seguridad
1. Verifica que no existan credenciales, tokens o claves API hardcodeadas.
2. Valida que todos los endpoints y formularios saniticen las entradas del usuario.
3. Confirma que no se hayan alterado archivos críticos (`/auth`, `/migrations`, `.env`, `composer.json`, `package.json`) sin aprobación humana.
"""
    }

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    models_data = load_registry("models.json")
    targets_data = load_registry("targets.json")
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "models_json": models_data,
            "targets_json": targets_data
        }
    )


@app.post("/api/registry/{reg_name}")
async def update_registry(reg_name: str, payload: Dict[str, Any] = Body(...)):
    if reg_name not in ("models", "targets"):
        raise HTTPException(status_code=400, detail="Invalid registry name")
    validate_registry(reg_name, payload)
    save_registry(f"{reg_name}.json", payload)
    return {"status": "ok"}


@app.post("/api/generate")
async def generate_zip(cfg: FactoryConfig):
    project_name = cfg.project_name.strip()
    if not project_name:
        raise HTTPException(status_code=400, detail="Project name must not be empty")
    slug = re.sub(r"[^a-z0-9]+", "-", project_name.lower()).strip("-") or "project"
    cfg.project_name = project_name
    targets_registry = {t["id"]: t for t in load_registry("targets.json")["targets"]}
    zip_buffer = io.BytesIO()

    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(".ai/brain/architecture.md", build_brain_md(cfg))
        zf.writestr(".ai/brain/lessons.md", "# Lessons Log\n\n- Document resolved bugs here to prevent regressions.\n")
        zf.writestr(".ai/specs/.gitkeep", "")
        zf.writestr(".ai/scripts/gatekeeper.py", build_gatekeeper_py(cfg))

        if cfg.include_git_hook:
            zf.writestr(".ai/scripts/install_git_hook.py", build_git_hook_installer())

        master_md = build_master_instructions(cfg)
        modes_json = build_custom_modes_json(cfg)

        for target_id in cfg.selected_targets:
            target = targets_registry.get(target_id)
            if not target:
                continue
            output_path = target.get("output_path")
            custom_modes_path = target.get("custom_modes_path")
            if not isinstance(output_path, str):
                raise HTTPException(status_code=400, detail=f"Target {target_id} has an invalid output_path")
            unsafe_paths = [output_path, custom_modes_path]
            if any(
                not isinstance(path, str)
                or path.startswith("/")
                or path.startswith("\\")
                or ".." in Path(path.replace("\\", "/")).parts
                for path in unsafe_paths
                if path is not None
            ):
                raise HTTPException(status_code=400, detail=f"Target {target_id} contains unsafe output paths")
            zf.writestr(target["output_path"], master_md)
            if target.get("custom_modes_path"):
                content = modes_json if target["custom_modes_path"].endswith("modes") else master_md
                zf.writestr(target["custom_modes_path"], content)

        # 1B. Skills reutilizables (Estándar .ai/skills y .agent/skills)
        for skill_path, skill_content in build_skills_files().items():
            zf.writestr(skill_path, skill_content)
            if "antigravity" in cfg.selected_targets:
                zf.writestr(skill_path.replace(".ai/skills/", ".agent/skills/"), skill_content)


    zip_buffer.seek(0)
    filename = f"ai-factory-{slug}.zip"
    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
