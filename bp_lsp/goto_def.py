"""Go-to-definition provider — navigate to module definitions."""

from __future__ import annotations

import os
import logging
from pathlib import Path

from lsprotocol import types as lsp

from .ast_types import BpFile, Module, StringValue, ListValue

logger = logging.getLogger(__name__)

# Properties that reference other modules by name
_MODULE_REF_PROPS = frozenset({
    "shared_libs", "static_libs", "header_libs", "whole_static_libs",
    "export_shared_lib_headers", "export_static_lib_headers", "export_header_lib_headers",
    "libs", "defaults", "required",
    "jni_libs", "java_libs", "native_shared_libs", "binaries",
    "tools", "rustlibs", "rlibs", "dylibs", "proc_macros",
    "plugins", "interfaces", "imports", "overrides",
    "default_applicable_licenses",
})


class ModuleIndex:
    """Index of module name → (file_path, line, col) across workspace."""

    def __init__(self):
        self.modules: dict[str, list[tuple[str, int, int]]] = {}

    def index_file(self, uri: str, bp_file: BpFile):
        """Index all modules in a parsed file."""
        # Remove old entries for this file
        path = _uri_to_path(uri)
        for name in list(self.modules):
            self.modules[name] = [
                loc for loc in self.modules[name] if loc[0] != path
            ]
            if not self.modules[name]:
                del self.modules[name]

        # Add new entries
        for module in bp_file.modules:
            mod_name = module.name
            if mod_name and module.type_range:
                if mod_name not in self.modules:
                    self.modules[mod_name] = []
                self.modules[mod_name].append(
                    (path, module.type_range.start.line, module.type_range.start.col)
                )

    def scan_workspace(self, root_path: str):
        """Scan workspace for Android.bp files and index them."""
        from .parser import parse_bp

        count = 0
        for dirpath, dirnames, filenames in os.walk(root_path):
            # Skip hidden dirs and out/
            dirnames[:] = [
                d for d in dirnames
                if not d.startswith(".") and d not in ("out", ".repo", "prebuilt", "prebuilts")
            ]
            for fname in filenames:
                if fname == "Android.bp":
                    fpath = os.path.join(dirpath, fname)
                    try:
                        with open(fpath, "r", errors="replace") as f:
                            source = f.read()
                        bp = parse_bp(source, fpath)
                        self.index_file(_path_to_uri(fpath), bp)
                        count += 1
                    except Exception as e:
                        logger.debug(f"Failed to index {fpath}: {e}")
        logger.info(f"Indexed {count} Android.bp files, {len(self.modules)} modules")

    def find_module(self, name: str) -> list[lsp.Location]:
        locs = self.modules.get(name, [])
        return [
            lsp.Location(
                uri=_path_to_uri(path),
                range=lsp.Range(
                    start=lsp.Position(line=line, character=col),
                    end=lsp.Position(line=line, character=col + len(name)),
                ),
            )
            for path, line, col in locs
        ]


def get_definition(
    bp_file: BpFile, line: int, col: int, index: ModuleIndex
) -> list[lsp.Location]:
    """Find definition for symbol at position."""
    # Find if cursor is on a string value in a module-ref property
    for module in bp_file.modules:
        if not module.range or not (module.range.start.line <= line <= module.range.end.line):
            continue

        for prop in module.properties:
            if prop.name not in _MODULE_REF_PROPS:
                continue

            target = _find_string_at(prop, line, col)
            if target:
                return index.find_module(target)

    return []


def _find_string_at(prop, line: int, col: int) -> str | None:
    """Find string value at cursor position within a property."""
    if isinstance(prop.value, StringValue):
        r = prop.value.range
        if r and r.start.line == line and r.start.col <= col <= r.end.col:
            return prop.value.value

    elif isinstance(prop.value, ListValue):
        for item in prop.value.items:
            if isinstance(item, StringValue) and item.range:
                r = item.range
                if r.start.line == line and r.start.col <= col <= r.end.col:
                    return item.value

    return None


def _uri_to_path(uri: str) -> str:
    if uri.startswith("file://"):
        return uri[7:]
    return uri


def _path_to_uri(path: str) -> str:
    if not path.startswith("file://"):
        return f"file://{path}"
    return path
