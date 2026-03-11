"""Completion provider for Android.bp files."""

from __future__ import annotations

from lsprotocol import types as lsp

from .ast_types import BpFile, Module, MapValue
from .schema import MODULE_TYPES, get_properties_for


def get_completions(
    bp_file: BpFile, line: int, col: int
) -> list[lsp.CompletionItem]:
    """Get completion items at the given position."""
    context = _find_context(bp_file, line, col)

    if context is None:
        # Top-level — suggest module types
        return _module_type_completions()

    if isinstance(context, Module):
        # Inside a module — suggest properties
        return _property_completions(context)

    if isinstance(context, tuple) and len(context) == 2:
        module, prop_name = context
        # Inside a nested map property — suggest sub-properties
        return _nested_property_completions(module, prop_name)

    return []


def _module_type_completions() -> list[lsp.CompletionItem]:
    items = []
    for name, mod_def in sorted(MODULE_TYPES.items()):
        # Build snippet: module_type {\n    name: "$1",\n}
        snippet = f'{name} {{\n    name: "${{1:name}}",\n    $0\n}}'
        items.append(lsp.CompletionItem(
            label=name,
            kind=lsp.CompletionItemKind.Class,
            detail=mod_def.doc,
            insert_text=snippet,
            insert_text_format=lsp.InsertTextFormat.Snippet,
            sort_text=f"0_{name}",
        ))
    return items


def _property_completions(module: Module) -> list[lsp.CompletionItem]:
    existing = {p.name for p in module.properties}
    props = get_properties_for(module.type)
    items = []

    for prop in props:
        if prop.name in existing:
            continue

        snippet = _prop_snippet(prop.name, prop.type)
        items.append(lsp.CompletionItem(
            label=prop.name,
            kind=lsp.CompletionItemKind.Property,
            detail=f"{prop.type} — {prop.doc}" if prop.doc else prop.type,
            insert_text=snippet,
            insert_text_format=lsp.InsertTextFormat.Snippet,
            sort_text=f"0_{prop.name}" if prop.required else f"1_{prop.name}",
        ))
    return items


def _nested_property_completions(module: Module, prop_name: str) -> list[lsp.CompletionItem]:
    """Provide completions inside nested map properties like target, arch, sanitize."""
    known_subprops: dict[str, list[str]] = {
        "target": ["android", "host", "linux_glibc", "darwin", "windows", "not_windows"],
        "arch": ["arm", "arm64", "x86", "x86_64"],
        "sanitize": ["address", "cfi", "integer_overflow", "never", "hwaddress", "fuzzer", "scs"],
        "vndk": ["enabled", "support_system_process", "private"],
        "optimize": ["enabled", "shrink", "obfuscate", "proguard_flags_files"],
        "dex_preopt": ["enabled", "app_image", "profile_guided", "profile"],
        "strip": ["none", "keep_symbols", "keep_symbols_and_debug_frame"],
    }

    subs = known_subprops.get(prop_name, [])
    items = []
    for sub in subs:
        items.append(lsp.CompletionItem(
            label=sub,
            kind=lsp.CompletionItemKind.Field,
            insert_text=f"{sub}: $0,",
            insert_text_format=lsp.InsertTextFormat.Snippet,
        ))
    return items


def _prop_snippet(name: str, type_str: str) -> str:
    if type_str == "string":
        return f'{name}: "$1",'
    elif type_str == "bool":
        return f'{name}: ${{1|true,false|}},'
    elif type_str.startswith("list"):
        return f'{name}: [\n        "$1",\n    ],'
    elif type_str == "map":
        return f'{name}: {{\n        $1\n    }},'
    elif type_str == "int":
        return f'{name}: ${{1:0}},'
    return f'{name}: $1,'


def _find_context(bp_file: BpFile, line: int, col: int):
    """Determine what context the cursor is in.

    Returns:
        None — top-level (suggest module types)
        Module — inside a module (suggest properties)
        (Module, str) — inside a nested map property
    """
    for module in bp_file.modules:
        r = module.range
        if not r:
            continue
        if r.start.line <= line <= r.end.line:
            # Inside this module — check if we're in a nested map
            for prop in module.properties:
                if isinstance(prop.value, MapValue) and prop.value.range:
                    vr = prop.value.range
                    if vr.start.line <= line <= vr.end.line:
                        return (module, prop.name)
            return module
    return None
