"""Hover provider — documentation on module types and properties."""

from __future__ import annotations

from lsprotocol import types as lsp

from .ast_types import BpFile, Module, StringValue
from .schema import MODULE_TYPES, get_properties_for


def get_hover(bp_file: BpFile, line: int, col: int) -> lsp.Hover | None:
    """Get hover information at the given position."""

    # Check module type hover
    for module in bp_file.modules:
        r = module.type_range
        if r and r.start.line == line and r.start.col <= col <= r.end.col:
            return _hover_module_type(module.type)

        # Check property hover
        if module.range and module.range.start.line <= line <= module.range.end.line:
            for prop in module.properties:
                r = prop.name_range
                if r and r.start.line == line and r.start.col <= col <= r.end.col:
                    return _hover_property(module.type, prop.name)

                # Hover on string values (module references in deps)
                if (
                    isinstance(prop.value, StringValue)
                    and prop.value.range
                    and prop.value.range.start.line == line
                    and prop.value.range.start.col <= col <= prop.value.range.end.col
                    and prop.name in _MODULE_REF_PROPS
                ):
                    return _hover_module_ref(prop.value.value, bp_file)

    return None


def _hover_module_type(type_name: str) -> lsp.Hover | None:
    mod_def = MODULE_TYPES.get(type_name)
    if not mod_def:
        return lsp.Hover(contents=lsp.MarkupContent(
            kind=lsp.MarkupKind.Markdown,
            value=f"**{type_name}** — Unknown module type",
        ))

    props_text = "\n".join(
        f"- `{p.name}`: {p.type} — {p.doc}" for p in mod_def.properties[:15]
    )
    if len(mod_def.properties) > 15:
        props_text += f"\n- ... and {len(mod_def.properties) - 15} more"

    return lsp.Hover(contents=lsp.MarkupContent(
        kind=lsp.MarkupKind.Markdown,
        value=f"## {type_name}\n\n{mod_def.doc}\n\n**Properties:**\n{props_text}",
    ))


def _hover_property(module_type: str, prop_name: str) -> lsp.Hover | None:
    props = get_properties_for(module_type)
    for p in props:
        if p.name == prop_name:
            required = " *(required)*" if p.required else ""
            return lsp.Hover(contents=lsp.MarkupContent(
                kind=lsp.MarkupKind.Markdown,
                value=f"**{prop_name}**: `{p.type}`{required}\n\n{p.doc}",
            ))

    return lsp.Hover(contents=lsp.MarkupContent(
        kind=lsp.MarkupKind.Markdown,
        value=f"**{prop_name}** — Unknown property for {module_type}",
    ))


def _hover_module_ref(module_name: str, bp_file: BpFile) -> lsp.Hover | None:
    """Hover on a module reference in deps shows the referenced module info."""
    for module in bp_file.modules:
        if module.name == module_name:
            return lsp.Hover(contents=lsp.MarkupContent(
                kind=lsp.MarkupKind.Markdown,
                value=f"**{module_name}** — `{module.type}` (defined in this file)",
            ))

    return lsp.Hover(contents=lsp.MarkupContent(
        kind=lsp.MarkupKind.Markdown,
        value=f"**{module_name}** — module reference",
    ))


# Properties that contain module name references
_MODULE_REF_PROPS = frozenset({
    "shared_libs", "static_libs", "header_libs", "whole_static_libs",
    "export_shared_lib_headers", "export_static_lib_headers", "export_header_lib_headers",
    "libs", "static_libs", "defaults", "required",
    "jni_libs", "java_libs", "native_shared_libs", "binaries",
    "tools", "rustlibs", "rlibs", "dylibs", "proc_macros",
    "plugins", "interfaces", "imports", "overrides",
})
