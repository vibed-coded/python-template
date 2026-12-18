"""Enforce the layout and dependency rules in AGENTS.md."""

import ast
from collections.abc import Iterator
from importlib import import_module
from importlib.util import resolve_name
from pathlib import Path
from unittest.mock import patch

from fastapi import APIRouter, FastAPI

from app.main import create_app
from app.router import router

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "src" / "app"
DOMAINS = APP / "domains"
FEATURE_DOMAINS = sorted(
    path
    for path in DOMAINS.iterdir()
    if path.is_dir() and path.name != "core" and not path.name.startswith((".", "_"))
)


def imports(source: Path, app: Path = APP) -> Iterator[tuple[int, str]]:
    """Yield fully qualified import targets, including relative and aliased imports."""
    package = ".".join(("app", *source.relative_to(app).parent.parts))
    for node in ast.walk(ast.parse(source.read_text(encoding="utf-8"), filename=str(source))):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield node.lineno, alias.name
        elif isinstance(node, ast.ImportFrom):
            module = resolve_name("." * node.level + (node.module or ""), package)
            for alias in node.names:
                yield node.lineno, f"{module}.{alias.name}"


def under(target: str, *namespaces: str) -> bool:
    return any(target == name or target.startswith(f"{name}.") for name in namespaces)


def test_import_scanner_resolves_relative_and_aliased_imports(tmp_path: Path) -> None:
    domain = tmp_path / "domains" / "example"
    domain.mkdir(parents=True)
    source = domain / "service.py"
    source.write_text(
        "import fastapi as web\nfrom . import controller\nfrom ..other import service as svc\n",
        encoding="utf-8",
    )
    assert list(imports(source, tmp_path)) == [
        (1, "fastapi"),
        (2, "app.domains.example.controller"),
        (3, "app.domains.other.service"),
    ]
    assert under("app.domains.example.service", "app.domains.example")
    assert not under("app.domains.examples.service", "app.domains.example")


def test_repository_and_domains_have_guides_and_feature_layers() -> None:
    required = [ROOT / "AGENTS.md", DOMAINS / "core" / "AGENTS.md"]
    required.extend(
        domain / name
        for domain in FEATURE_DOMAINS
        for name in ("AGENTS.md", "controller.py", "service.py")
    )
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    assert not missing, "Missing architecture files:\n" + "\n".join(missing)


def test_domain_import_boundaries() -> None:
    violations = []
    app_http = ("app.main", "app.router", "app.middleware")
    for domain in [DOMAINS / "core", *FEATURE_DOMAINS]:
        domain_module = f"app.domains.{domain.name}"
        service_http = ("fastapi", "starlette", f"{domain_module}.controller")
        for source in sorted(domain.rglob("*.py")):
            non_http = domain.name == "core" or source == domain / "service.py"
            blocked = (*app_http, *service_http) if non_http else app_http
            for line, target in imports(source):
                cross_domain = target.startswith("app.domains.") and not under(
                    target, domain_module, "app.domains.core"
                )
                if cross_domain or under(target, *blocked):
                    violations.append(f"{source.relative_to(ROOT)}:{line}: {target}")
    assert not violations, "Forbidden domain imports:\n" + "\n".join(violations)


def test_app_and_router_import_boundaries() -> None:
    violations = []
    for name in ("main.py", "router.py"):
        source = APP / name
        for line, target in imports(source):
            parts = target.split(".")
            if parts[:2] != ["app", "domains"] or len(parts) < 3 or parts[2] == "core":
                continue
            if name == "router.py" and parts[3:4] == ["controller"]:
                continue
            violations.append(f"{source.relative_to(ROOT)}:{line}: {target}")
    assert not violations, "Import feature controllers only from app.router:\n" + "\n".join(
        violations
    )


def test_app_mounts_only_the_top_level_router() -> None:
    with patch.object(FastAPI, "include_router", autospec=True) as include_router:
        app = create_app()
    include_router.assert_called_once_with(app, router)


def operations(api_router: APIRouter) -> set[tuple[str, str]]:
    app = FastAPI()
    app.include_router(api_router)
    methods = {"get", "put", "post", "delete", "options", "head", "patch", "trace", "query"}
    return {
        (method, path)
        for path, item in app.openapi()["paths"].items()
        for method in item.keys() & methods
    }


def test_top_level_router_exposes_domain_controllers() -> None:
    exposed = operations(router)
    for domain in FEATURE_DOMAINS:
        controller = import_module(f"app.domains.{domain.name}.controller")
        expected = operations(controller.router)
        assert expected, f"{domain.name} controller has no documented HTTP operations"
        missing = sorted(expected - exposed)
        assert not missing, f"Missing {domain.name} operations: {missing}"
