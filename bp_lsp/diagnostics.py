"""Diagnostics provider — syntax error detection for Android.bp files."""

from __future__ import annotations

from lsprotocol import types as lsp

from .ast_types import BpFile
from .schema import MODULE_TYPES


def get_diagnostics(bp_file: BpFile) -> list[lsp.Diagnostic]:
    diags: list[lsp.Diagnostic] = []

    # Parse errors from parser
    for error in bp_file.errors:
        r = error.range
        if r:
            diags.append(lsp.Diagnostic(
                range=lsp.Range(
                    start=lsp.Position(line=r.start.line, character=r.start.col),
                    end=lsp.Position(line=r.end.line, character=r.end.col),
                ),
                message=error.message,
                severity=lsp.DiagnosticSeverity.Error,
                source="bp-lsp",
            ))

    # Semantic checks
    for module in bp_file.modules:
        # Unknown module type
        if module.type not in MODULE_TYPES:
            r = module.type_range
            if r:
                diags.append(lsp.Diagnostic(
                    range=lsp.Range(
                        start=lsp.Position(line=r.start.line, character=r.start.col),
                        end=lsp.Position(line=r.end.line, character=r.end.col),
                    ),
                    message=f"Unknown module type: {module.type}",
                    severity=lsp.DiagnosticSeverity.Warning,
                    source="bp-lsp",
                ))

        # Missing required 'name' property (except for package/license_kind)
        mod_def = MODULE_TYPES.get(module.type)
        if mod_def and module.type not in ("package",):
            has_name = any(p.name == "name" for p in module.properties)
            if not has_name and any(p.required for p in mod_def.properties if p.name == "name"):
                r = module.type_range
                if r:
                    diags.append(lsp.Diagnostic(
                        range=lsp.Range(
                            start=lsp.Position(line=r.start.line, character=r.start.col),
                            end=lsp.Position(line=r.end.line, character=r.end.col),
                        ),
                        message=f"Module '{module.type}' is missing required 'name' property",
                        severity=lsp.DiagnosticSeverity.Warning,
                        source="bp-lsp",
                    ))

        # Duplicate properties
        seen_props: dict[str, int] = {}
        for prop in module.properties:
            if prop.name in seen_props:
                r = prop.name_range
                if r:
                    diags.append(lsp.Diagnostic(
                        range=lsp.Range(
                            start=lsp.Position(line=r.start.line, character=r.start.col),
                            end=lsp.Position(line=r.end.line, character=r.end.col),
                        ),
                        message=f"Duplicate property: {prop.name}",
                        severity=lsp.DiagnosticSeverity.Warning,
                        source="bp-lsp",
                    ))
            seen_props[prop.name] = seen_props.get(prop.name, 0) + 1

    return diags
