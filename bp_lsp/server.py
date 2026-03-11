"""Android.bp Language Server — main LSP server using pygls."""

from __future__ import annotations

import logging
import threading

from pygls.lsp.server import LanguageServer
from lsprotocol import types as lsp

from .parser import parse_bp
from .ast_types import BpFile
from .diagnostics import get_diagnostics
from .completions import get_completions
from .hover import get_hover
from .goto_def import get_definition, ModuleIndex

logger = logging.getLogger(__name__)

server = LanguageServer("bp-lsp", "v0.1.0")

# Parsed file cache: uri → BpFile
_file_cache: dict[str, BpFile] = {}

# Module index for go-to-definition across workspace
_module_index = ModuleIndex()


def _parse_and_cache(uri: str, source: str) -> BpFile:
    bp = parse_bp(source, uri)
    _file_cache[uri] = bp
    _module_index.index_file(uri, bp)
    return bp


def _publish_diagnostics(uri: str, bp: BpFile):
    diags = get_diagnostics(bp)
    server.text_document_publish_diagnostics(lsp.PublishDiagnosticsParams(
        uri=uri, diagnostics=diags,
    ))


# --- Lifecycle ---

@server.feature(lsp.INITIALIZE)
def on_initialize(params: lsp.InitializeParams) -> lsp.InitializeResult:
    # Start workspace indexing in background
    if params.root_uri:
        root = params.root_uri
        if root.startswith("file://"):
            root = root[7:]
        threading.Thread(
            target=_module_index.scan_workspace,
            args=(root,),
            daemon=True,
        ).start()
    elif params.root_path:
        threading.Thread(
            target=_module_index.scan_workspace,
            args=(params.root_path,),
            daemon=True,
        ).start()

    return lsp.InitializeResult(
        capabilities=lsp.ServerCapabilities(
            text_document_sync=lsp.TextDocumentSyncOptions(
                open_close=True,
                change=lsp.TextDocumentSyncKind.Full,
                save=lsp.SaveOptions(include_text=True),
            ),
            completion_provider=lsp.CompletionOptions(
                trigger_characters=["{", ":", " ", "\n", '"'],
                resolve_provider=False,
            ),
            hover_provider=True,
            definition_provider=True,
        ),
        server_info=lsp.ServerInfo(name="bp-lsp", version="0.1.0"),
    )


# --- Document sync ---

@server.feature(lsp.TEXT_DOCUMENT_DID_OPEN)
def on_open(params: lsp.DidOpenTextDocumentParams):
    uri = params.text_document.uri
    bp = _parse_and_cache(uri, params.text_document.text)
    _publish_diagnostics(uri, bp)


@server.feature(lsp.TEXT_DOCUMENT_DID_CHANGE)
def on_change(params: lsp.DidChangeTextDocumentParams):
    uri = params.text_document.uri
    if params.content_changes:
        source = params.content_changes[-1].text
        bp = _parse_and_cache(uri, source)
        _publish_diagnostics(uri, bp)


@server.feature(lsp.TEXT_DOCUMENT_DID_SAVE)
def on_save(params: lsp.DidSaveTextDocumentParams):
    uri = params.text_document.uri
    if params.text:
        bp = _parse_and_cache(uri, params.text)
        _publish_diagnostics(uri, bp)


@server.feature(lsp.TEXT_DOCUMENT_DID_CLOSE)
def on_close(params: lsp.DidCloseTextDocumentParams):
    uri = params.text_document.uri
    _file_cache.pop(uri, None)


# --- Completion ---

@server.feature(lsp.TEXT_DOCUMENT_COMPLETION)
def on_completion(params: lsp.CompletionParams) -> lsp.CompletionList:
    uri = params.text_document.uri
    bp = _file_cache.get(uri)
    if not bp:
        return lsp.CompletionList(is_incomplete=False, items=[])

    items = get_completions(bp, params.position.line, params.position.character)
    return lsp.CompletionList(is_incomplete=False, items=items)


# --- Hover ---

@server.feature(lsp.TEXT_DOCUMENT_HOVER)
def on_hover(params: lsp.HoverParams) -> lsp.Hover | None:
    uri = params.text_document.uri
    bp = _file_cache.get(uri)
    if not bp:
        return None
    return get_hover(bp, params.position.line, params.position.character)


# --- Go to definition ---

@server.feature(lsp.TEXT_DOCUMENT_DEFINITION)
def on_definition(params: lsp.DefinitionParams) -> list[lsp.Location]:
    uri = params.text_document.uri
    bp = _file_cache.get(uri)
    if not bp:
        return []
    return get_definition(bp, params.position.line, params.position.character, _module_index)


# --- Entry point ---

def main():
    logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
    server.start_io()


if __name__ == "__main__":
    main()
