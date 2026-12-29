"""Tạo dự án mới từ templates/: copy file, điền tên, tạo .env, git init, cài thư viện và chạy test.

Dùng:
    uv run --no-project create_project.py <tên> --description "<mô tả>" [--dir <thư mục>] [--skip-install]

Không bao giờ ghi đè file đã có. Mã thoát khác 0 nghĩa là có bước thất bại.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
NAME_PATTERN = re.compile(r"[a-z][a-z0-9]*(-[a-z0-9]+)*")
PLACEHOLDER_PATTERN = re.compile(r"\{\{[A-Z_]+\}\}")
IGNORED_DIRS = {"__pycache__", ".pytest_cache", ".ruff_cache"}

# Lưu bằng tên khác để file ẩn không tác động lên chính repo plugin.
RENAMED_FILES = {
    "CLAUDE.template.md": "CLAUDE.md",
    "README.template.md": "README.md",
    "gitignore.template": ".gitignore",
    "dockerignore.template": ".dockerignore",
    "python-version.template": ".python-version",
    "env.example.template": ".env.example",
}
EMPTY_DIRS = [
    "app/services",
    "app/modules",
    "app/prompts",
    "app/tools",
    "app/utils",
    "app/demo",
    "docs",
    "storage/assets/weights",
    "storage/assets/knowledge",
    "storage/runtime/logs",
    "storage/runtime/uploads",
    "storage/runtime/outputs",
    "storage/runtime/tmp",
    "trash",
]


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    args = parse_args()
    # NOTE: `uv run` đặt sẵn biến UV là đường dẫn của chính nó.
    uv = os.environ.get("UV") or shutil.which("uv")
    if uv is None:
        print("LỖI: chưa có uv, cài theo https://docs.astral.sh/uv/ rồi chạy lại. Chưa tạo file nào.")
        return 1
    project_dir = Path(args.dir or args.name).resolve()

    created, kept = copy_templates(project_dir, args.name, args.description)
    print(f"Dự án: {project_dir}")
    print(f"Đã tạo {len(created)} file.")
    if kept:
        print("Giữ nguyên file đã có: " + ", ".join(kept))

    unfilled = find_unfilled_files(project_dir, created)
    if unfilled:
        print("LỖI: còn chỗ chưa điền {{...}} trong: " + ", ".join(unfilled))
        return 1

    init_git(project_dir)
    if args.skip_install:
        print("Bỏ qua cài thư viện và test.")
        return 0
    return install_and_test(project_dir, uv)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Tạo dự án mới từ base code.")
    parser.add_argument("name", help="tên dự án, ví dụ invoice-agent")
    parser.add_argument("--description", required=True, help="mô tả một câu")
    parser.add_argument("--dir", help="thư mục dự án, mặc định là ./<tên>")
    parser.add_argument("--skip-install", action="store_true", help="không cài thư viện, không chạy test")
    args = parser.parse_args()

    if not NAME_PATTERN.fullmatch(args.name):
        parser.error("tên chỉ gồm chữ thường không dấu, số và dấu gạch nối, ví dụ invoice-agent")
    # Template đã có sẵn dấu chấm sau mô tả.
    args.description = " ".join(args.description.split()).rstrip(".")
    if not args.description:
        parser.error("mô tả không được để trống")
    return args


def copy_templates(project_dir: Path, name: str, description: str) -> tuple[list[str], list[str]]:
    """Copy template vào dự án. Trả về danh sách file đã tạo và file có sẵn được giữ nguyên."""
    created = []
    kept = []

    def write_new_file(relative_path: str, content: str) -> None:
        target = project_dir / relative_path
        if target.exists():
            kept.append(relative_path)
            return
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")
        created.append(relative_path)

    for source in sorted(TEMPLATES_DIR.rglob("*")):
        if source.is_dir() or IGNORED_DIRS.intersection(source.parts):
            continue
        template_path = source.relative_to(TEMPLATES_DIR).as_posix()
        content = source.read_text(encoding="utf-8")
        content = content.replace("{{PROJECT_NAME}}", name)
        content = content.replace("{{PROJECT_DESCRIPTION}}", description)
        write_new_file(RENAMED_FILES.get(template_path, template_path), content)

    for directory in EMPTY_DIRS:
        write_new_file(f"{directory}/.gitkeep", "")

    env_example = (project_dir / ".env.example").read_text(encoding="utf-8")
    write_new_file(".env", env_example)
    return created, kept


def find_unfilled_files(project_dir: Path, created: list[str]) -> list[str]:
    """Tìm file vừa tạo còn sót chỗ trống {{...}}."""
    unfilled = []
    for relative_path in created:
        content = (project_dir / relative_path).read_text(encoding="utf-8")
        if PLACEHOLDER_PATTERN.search(content):
            unfilled.append(relative_path)
    return unfilled


def init_git(project_dir: Path) -> None:
    """Tạo git repo, trừ khi dự án đã nằm trong một repo."""
    try:
        check = subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"], cwd=project_dir, capture_output=True, check=False
        )
        if check.returncode == 0:
            print("Git: đã nằm trong một repo, không tạo mới.")
            return
        subprocess.run(["git", "init", "--quiet"], cwd=project_dir, check=True)
        print("Git: đã tạo repo, chưa commit.")
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"CẢNH BÁO: không tạo được git repo: {error}")


def install_and_test(project_dir: Path, uv: str) -> int:
    """Khóa phiên bản, cài thư viện vào .venv rồi chạy test mẫu."""
    # NOTE: bỏ biến của môi trường đang bật (venv khác) để uv chỉ dùng .venv của dự án.
    env = dict(os.environ)
    env.pop("VIRTUAL_ENV", None)
    steps = [
        ("cài thư viện", [uv, "sync", "--quiet"]),
        # NOTE: gọi qua `python -m` vì Windows có thể chặn file pytest.exe do uv sinh ra.
        ("chạy test", [uv, "run", "python", "-m", "pytest", "-q"]),
    ]
    for step_name, command in steps:
        print(f"Đang {step_name}...", flush=True)
        result = subprocess.run(command, cwd=project_dir, env=env, check=False)
        if result.returncode != 0:
            print(f"LỖI ở bước {step_name}. File đã tạo vẫn còn nguyên, sửa xong có thể chạy lại.")
            return 1
    print("Xong: dự án chạy được.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
