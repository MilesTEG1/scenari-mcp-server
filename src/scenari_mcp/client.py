"""Bounded transport around the official Scenari Python client."""

import hashlib
import re
import xml.etree.ElementTree as ET
from collections import deque
from urllib.parse import parse_qs, urlsplit

import requests
import scenaripy_api
from defusedxml import ElementTree as SafeET
from scsuitestarter_6_5.api.item import ESrcField
from scsuitestarter_6_5.api.search import ELinkAxis, Request, SearchFree, SearchItemLinks
from scsuitestarter_6_5.portal import ScPortal

from .catalog import describe_type
from .config import Settings

SC_NS = "http://www.utc.fr/ics/scenari/v3/core"


class ScenariError(RuntimeError):
    """A stable error without response bodies, credentials or raw HTTP exceptions."""

    def __init__(self, code: str, message: str):
        self.code = code
        super().__init__(f"{code}: {message}")


class ReadOnlySession(requests.Session):
    """Discovery GETs; subclasses may explicitly enable the sole content PUT action."""

    content_writes = False

    def __init__(self, settings: Settings):
        super().__init__()
        self.settings = settings
        self.auth = (settings.username, settings.password)
        self._base = f"{settings.url.rstrip('/')}/~~chain/{settings.exec_frame}/u/"

    def send(self, request: requests.PreparedRequest, **kwargs) -> requests.Response:
        allowed = {
            "adminServer": {"GetServerInfo"},
            "adminWsp": {"List"},
            "itemType": {"List"},
            "wspSrc": {"GetSrc"},
            "search": {None},
        }
        target = urlsplit(request.url)
        base = urlsplit(self._base)
        service = target.path.removeprefix(base.path)
        actions = parse_qs(target.query).get("cdaction", [None])
        read = request.method == "GET" and service in allowed and actions[0] in allowed[service]
        write = (
            self.content_writes
            and self.settings.enable_writes
            and request.method == "PUT"
            and service == "wspSrc"
            and actions == ["PutSrc"]
        )
        if (
            not (read or write)
            or target.scheme != base.scheme
            or target.netloc != base.netloc
            or not target.path.startswith(base.path)
            or len(actions) != 1
        ):
            raise ScenariError(
                "READ_ONLY", "This session rejects requests outside its API allowlist."
            )
        kwargs["timeout"] = self.settings.timeout_seconds
        kwargs["allow_redirects"] = False
        kwargs["stream"] = True
        response = None
        try:
            response = super().send(request, **kwargs)
            status = response.status_code
            if status == 401:
                raise ScenariError(
                    "AUTHENTICATION_FAILED", "Check the configured Scenari username and password."
                )
            if status == 403:
                raise ScenariError(
                    "ACCESS_DENIED",
                    "The account cannot access this service or workspace. "
                    "Check permissions and SCENARI_EXEC_FRAME.",
                )
            if status == 404:
                raise ScenariError(
                    "NOT_FOUND", "The requested service, workspace or item was not found."
                )
            if status in {409, 412}:
                raise ScenariError("CONFLICT", "Scenari rejected a conflicting content change.")
            if 300 <= status < 400:
                raise ScenariError(
                    "REDIRECT",
                    "The API redirected the request. Check SCENARI_URL and the API frame; "
                    "redirects are not followed.",
                )
            if status != 200:
                raise ScenariError("HTTP_ERROR", f"Scenari returned HTTP {status}.")
            chunks = []
            size = 0
            for chunk in response.iter_content(65536):
                size += len(chunk)
                if size > self.settings.max_item_bytes:
                    raise ScenariError(
                        "RESPONSE_TOO_LARGE",
                        "The response exceeds SCENARI_MAX_ITEM_BYTES. "
                        "Narrow the request or adjust the configured limit.",
                    )
                chunks.append(chunk)
            response._content = b"".join(chunks)
            return response
        except requests.exceptions.SSLError:
            raise ScenariError(
                "TLS_ERROR", "TLS verification failed. Check the certificate trust configuration."
            ) from None
        except requests.exceptions.Timeout:
            raise ScenariError(
                "TIMEOUT", "Scenari did not respond within SCENARI_TIMEOUT_SECONDS."
            ) from None
        except requests.exceptions.RequestException:
            raise ScenariError(
                "CONNECTION_FAILED",
                "Cannot reach Scenari. Check the configured URL, network and DNS.",
            ) from None
        finally:
            if response is not None:
                response.close()


def validate_reference(value: str, *, folder: bool = False) -> str:
    if not value or any(ord(c) < 32 for c in value):
        raise ScenariError(
            "INVALID_REFERENCE", "Provide an absolute workspace path or an id: reference."
        )
    if not folder and value.startswith("id:") and re.fullmatch(r"id:[A-Za-z0-9_-]+", value):
        return value
    if not value.startswith("/") or any(part in {".", ".."} for part in value.split("/")):
        raise ScenariError(
            "INVALID_REFERENCE", "Use an absolute workspace path without . or .. segments."
        )
    return "/" + "/".join(part for part in value.split("/") if part)


def build_search(query: str, mode: str, model: str | None, path: str) -> SearchFree:
    """Use the SDK's free criterion with safe XML attribute quoting.

    The SDK's convenience criteria use text escaping inside XML attributes,
    which does not escape double quotes. ElementTree handles both correctly.
    """
    root = ET.Element("and")
    prefix = path.rstrip("/") + "/"
    ET.SubElement(root, "exp", type="Items", afterUri=prefix, beforeEndFolder=prefix)
    if query:
        if mode == "title":
            # Escape only regex metacharacters; Python's re.escape adds Java-invalid escapes.
            escaped = re.sub(r"([\\.^$|?*+()\[\]{}])", r"\\\1", query)
            ET.SubElement(root, "exp", type="ItemCodeOrTitle", regexp="(?i)" + escaped)
        else:
            ET.SubElement(root, "exp", type="FullText", textSearch=query, options=";c;")
    if model:
        if not re.fullmatch(r"[A-Za-z0-9_]+", model):
            raise ScenariError("INVALID_MODEL", "Use a model ID returned by list_item_types.")
        ET.SubElement(root, "exp", type="ItemModel", models=model)
    return SearchFree(ET.tostring(root, encoding="unicode"))


def workspace_summary(wsp: dict) -> dict:
    return {
        "code": wsp["wspCd"],
        "title": wsp.get("title", ""),
        "status": wsp.get("status"),
        "model": wsp.get("wspType", {}),
        "extensions": wsp.get("wspOptions", []),
        "description": wsp.get("props", {}).get("desc", ""),
    }


class ScenariClient:
    """One short-lived SDK session per MCP call; no shared mutable session state."""

    session_type = ReadOnlySession

    def __init__(self, settings: Settings):
        self.settings = settings
        self.session = self.session_type(settings)
        self.portal = ScPortal(settings.username, settings.password)
        self.portal.add_chain_portlet(
            f"{settings.url.rstrip('/')}/~~chain", exec_frame=settings.exec_frame
        )
        self.chain = self.portal["chain"]
        for name in ("adminServer", "adminWsp", "itemType", "wspSrc", "search"):
            getattr(self.chain, name).set_session(self.session)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.session.close()

    def check_connection(self) -> dict:
        info = self.chain.adminServer.get_server_info()
        all_workspaces = self.list_workspaces()
        dokiel_workspaces = [
            w for w in all_workspaces["workspaces"] if w["model"].get("key") == "dokiel"
        ]
        version = str(info.get("serverVersion", ""))
        return {
            "connected": True,
            "read_only": not self.settings.enable_writes,
            "writes_enabled": self.settings.enable_writes,
            "url": self.settings.url,
            "api_frame": self.settings.exec_frame,
            "server": info,
            "sdk": {
                "application": "scsuitestarter-6-5",
                "client_version": "5",
                "api_version": "6.5.3",
            },
            "compatibility": "6.5" if version.startswith("6.5") else "unverified_server_version",
            "workspaces": all_workspaces["workspaces"],
            "dokiel_workspaces": dokiel_workspaces,
        }

    def list_workspaces(self, model_filter: str | None = None, dokiel_only: bool = False) -> dict:
        wsps = self.chain.adminWsp.list()["wsps"]
        target_model = "dokiel" if dokiel_only else (model_filter.lower() if model_filter else None)
        summaries = [
            workspace_summary(w)
            for w in wsps
            if not target_model or str(w.get("wspType", {}).get("key", "")).lower() == target_model
        ]
        return {"workspaces": summaries, "count": len(summaries)}

    def _workspace(self, workspace: str) -> dict:
        # Require an exact code from discovery: never silently pick a similarly named workspace.
        for wsp in self.chain.adminWsp.list()["wsps"]:
            if wsp["wspCd"] == workspace:
                return wsp
        raise ScenariError(
            "WORKSPACE_NOT_FOUND", "Use an exact workspace code returned by list_workspaces."
        )

    def list_item_types(
        self, workspace: str, model_prefix: str | None = None, dokiel_only: bool = False
    ) -> dict:
        wsp = self._workspace(workspace)
        prefix = "dk_" if dokiel_only else model_prefix
        types = [describe_type(t["model"], t["sgn"]) for t in self.chain.itemType.list(workspace)]
        if prefix:
            types = [t for t in types if t["model"] and t["model"].startswith(prefix)]
        types.sort(key=lambda t: t["model"] or "")
        return {
            "workspace": workspace_summary(wsp),
            "item_types": types,
            "count": len(types),
            "read_only": True,
        }

    def list_items(self, workspace: str, path: str = "/", limit: int = 50, offset: int = 0) -> dict:
        self._workspace(workspace)
        path = validate_reference(path, folder=True)
        _validate_page(limit, offset)
        result = self.chain.wspSrc.get_src_fields(
            workspace, path, [ESrcField.srcUri, ESrcField.itTi, ESrcField.itModel], depth=1
        )
        children = result.get("ch", [])
        entries = [
            {
                "path": validate_reference(c["srcUri"]),
                "title": c.get("itTi"),
                "model": c.get("itModel"),
                "is_folder": not c.get("itModel"),
            }
            for c in children
        ]
        return {
            "workspace": workspace,
            "path": path,
            "items": entries[offset : offset + limit],
            "total": len(entries),
            "next_offset": offset + limit if offset + limit < len(entries) else None,
        }

    def search_items(
        self,
        workspace: str,
        query: str = "",
        mode: str = "title",
        model: str | None = None,
        path: str = "/",
        limit: int = 25,
        offset: int = 0,
    ) -> dict:
        self._workspace(workspace)
        _validate_page(limit, offset)
        if mode not in {"title", "full_text"}:
            raise ScenariError("INVALID_SEARCH_MODE", "mode must be title or full_text.")
        if len(query) > 500:
            raise ScenariError("INVALID_QUERY", "Search text must contain at most 500 characters.")
        path = validate_reference(path, folder=True)
        criterion = build_search(query, mode, model, path)
        request = Request(criterion, number_of_results=limit + 1, start_offset=offset)
        rows = scenaripy_api.wsp_search(self.portal, workspace, request)
        items = [{"path": row[0], "title": row[1], "model": row[2]} for row in rows[:limit]]
        return {
            "workspace": workspace,
            "items": items,
            "count": len(items),
            "offset": offset,
            "next_offset": offset + limit if len(rows) > limit else None,
        }

    def read_item(self, workspace: str, reference: str) -> dict:
        self._workspace(workspace)
        reference = validate_reference(reference)
        xml = scenaripy_api.wsp_get_item(self.portal, workspace, reference)
        if not isinstance(xml, str):
            raise ScenariError("INVALID_RESPONSE", "Scenari did not return XML for this item.")
        try:
            root = SafeET.fromstring(xml)
        except Exception:
            raise ScenariError(
                "INVALID_XML",
                "The item is not valid, safe XML. "
                "Select an XML content item, rather than a folder or binary resource.",
            ) from None
        if root.tag != f"{{{SC_NS}}}item":
            raise ScenariError("NOT_AN_ITEM", "The reference does not point to a Scenari XML item.")
        links = list(
            dict.fromkeys(
                e.attrib[f"{{{SC_NS}}}refUri"]
                for e in root.iter()
                if f"{{{SC_NS}}}refUri" in e.attrib
            )
        )
        # XML is returned intact for inspecting the actual model, with a digest for future updates.
        return {
            "workspace": workspace,
            "reference": reference,
            "xml": xml,
            "sha256": hashlib.sha256(xml.encode("utf-8")).hexdigest(),
            "references": links,
            "bytes": len(xml.encode("utf-8")),
        }

    def get_workspace_tree(
        self, workspace: str, path: str = "/", max_depth: int = 3, max_items: int = 500
    ) -> dict:
        self._workspace(workspace)
        root_path = validate_reference(path, folder=True)
        if not 1 <= max_depth <= 10:
            raise ScenariError("INVALID_PAGINATION", "max_depth must be between 1 and 10.")
        if not 1 <= max_items <= 2000:
            raise ScenariError("INVALID_PAGINATION", "max_items must be between 1 and 2000.")
        entries = []
        queue = deque([(root_path, 1)])
        visited_folders = {root_path}
        truncated = False
        while queue:
            current_path, depth = queue.popleft()
            result = self.chain.wspSrc.get_src_fields(
                workspace,
                current_path,
                [ESrcField.srcUri, ESrcField.itTi, ESrcField.itModel],
                depth=1,
            )
            for child in result.get("ch", []):
                if len(entries) >= max_items:
                    truncated = True
                    break
                child_path = validate_reference(child["srcUri"])
                is_folder = not child.get("itModel")
                entries.append(
                    {
                        "path": child_path,
                        "title": child.get("itTi"),
                        "model": child.get("itModel"),
                        "is_folder": is_folder,
                        "depth": depth,
                    }
                )
                if is_folder and child_path not in visited_folders:
                    if depth < max_depth:
                        visited_folders.add(child_path)
                        queue.append((child_path, depth + 1))
                    else:
                        truncated = True
            if truncated:
                break
        return {
            "workspace": workspace,
            "path": root_path,
            "items": entries,
            "count": len(entries),
            "max_depth": max_depth,
            "truncated": truncated,
            "read_only": True,
        }

    def _inspect_node_meta(self, workspace: str, reference: str) -> dict:
        try:
            result = self.chain.wspSrc.get_src_fields(
                workspace,
                reference,
                [
                    ESrcField.srcUri,
                    ESrcField.srcSt,
                    ESrcField.srcId,
                    ESrcField.itModel,
                    ESrcField.itSt,
                ],
                depth=0,
            )
        except ScenariError as exc:
            if exc.code == "NOT_FOUND":
                return {"srcSt": -1}
            raise
        if result.get("srcSt") not in {-1, 1, 2}:
            raise ScenariError("INVALID_RESPONSE", "Scenari did not return a resource status.")
        return result

    def get_link_graph(
        self, workspace: str, reference: str, max_depth: int = 3, max_nodes: int = 100
    ) -> dict:
        self._workspace(workspace)
        start_ref = validate_reference(reference)
        if not 1 <= max_depth <= 10:
            raise ScenariError("INVALID_PAGINATION", "max_depth must be between 1 and 10.")
        if not 1 <= max_nodes <= 500:
            raise ScenariError("INVALID_PAGINATION", "max_nodes must be between 1 and 500.")

        status_map = {1: "valid", 2: "warning", 3: "invalid", 11: "pending"}
        nodes: dict[str, dict] = {}
        edges: list[dict] = []
        broken_references: list[dict] = []
        cycles: list[dict] = []
        truncated = False
        seen_edges: set[tuple[str, str, str]] = set()
        queue = deque([(start_ref, 0, [start_ref])])

        while queue:
            ref, depth, trail = queue.popleft()
            meta = self._inspect_node_meta(workspace, ref)
            canonical = meta.get("srcUri") or ref
            if canonical.startswith("//"):
                canonical = validate_reference(canonical)
            if canonical in nodes:
                continue
            if len(nodes) >= max_nodes:
                truncated = True
                break

            src_st = meta.get("srcSt")
            model = meta.get("itModel")
            it_st = meta.get("itSt")
            if src_st not in {1, 2}:
                node_type = "missing"
                node_status = "missing"
            elif not model:
                node_type = "folder"
                node_status = "unknown"
            elif model.startswith(("sf_", "sfile_")):
                node_type = "binary"
                node_status = status_map.get(it_st, "unknown")
            else:
                node_type = "xml"
                node_status = status_map.get(it_st, "unknown")

            nodes[canonical] = {
                "path": canonical,
                "src_id": meta.get("srcId"),
                "model": model,
                "status": node_status,
                "type": node_type,
                "depth": depth,
            }

            if node_type != "xml":
                continue

            try:
                item = self.read_item(workspace, canonical)
            except ScenariError as exc:
                if exc.code in {"INVALID_XML", "NOT_AN_ITEM", "INVALID_RESPONSE"}:
                    nodes[canonical]["type"] = "binary"
                    continue
                raise

            outgoing = item.get("references", [])
            if depth >= max_depth and outgoing:
                truncated = True
                continue

            for raw_ref in outgoing:
                target_ref = validate_reference(raw_ref)
                target_meta = self._inspect_node_meta(workspace, target_ref)
                target_canonical = target_meta.get("srcUri") or target_ref
                if target_canonical.startswith("//"):
                    target_canonical = validate_reference(target_canonical)

                edge_key = (canonical, target_canonical, raw_ref)
                if edge_key not in seen_edges:
                    seen_edges.add(edge_key)
                    edge = {"source": canonical, "target": target_canonical}
                    if raw_ref != target_canonical:
                        edge["raw_ref"] = raw_ref
                    edges.append(edge)

                if target_meta.get("srcSt") not in {1, 2} or not target_meta.get("itModel"):
                    broken_references.append(
                        {
                            "source": canonical,
                            "target": target_canonical,
                            "raw_ref": raw_ref,
                            "reason": "folder_without_model"
                            if target_meta.get("srcSt") in {1, 2}
                            else "missing",
                        }
                    )
                    if target_canonical not in nodes and len(nodes) < max_nodes:
                        nodes[target_canonical] = {
                            "path": target_canonical,
                            "src_id": target_meta.get("srcId"),
                            "model": None,
                            "status": "missing"
                            if target_meta.get("srcSt") not in {1, 2}
                            else "unknown",
                            "type": "missing"
                            if target_meta.get("srcSt") not in {1, 2}
                            else "folder",
                            "depth": depth + 1,
                        }
                    continue

                if target_canonical in trail:
                    cycles.append(
                        {
                            "source": canonical,
                            "target": target_canonical,
                            "path": trail + [target_canonical],
                        }
                    )
                    continue

                if target_canonical not in nodes:
                    queue.append((target_canonical, depth + 1, trail + [target_canonical]))

        return {
            "workspace": workspace,
            "root": start_ref,
            "nodes": list(nodes.values()),
            "edges": edges,
            "broken_references": broken_references,
            "cycles": cycles,
            "truncated": truncated,
            "read_only": True,
        }

    def get_backlinks(
        self, workspace: str, reference: str, limit: int = 50, offset: int = 0
    ) -> dict:
        self._workspace(workspace)
        ref = validate_reference(reference)
        _validate_page(limit, offset)
        criterion = SearchItemLinks(link_axis=ELinkAxis.LinkParents, ref_uri=ref)
        request = Request(criterion, number_of_results=limit + 1, start_offset=offset)
        rows = scenaripy_api.wsp_search(self.portal, workspace, request)
        items = [{"path": row[0], "title": row[1], "model": row[2]} for row in rows[:limit]]
        return {
            "workspace": workspace,
            "reference": ref,
            "backlinks": items,
            "count": len(items),
            "offset": offset,
            "next_offset": offset + limit if len(rows) > limit else None,
            "read_only": True,
        }


def _validate_page(limit: int, offset: int) -> None:
    if not 1 <= limit <= 100 or offset < 0:
        raise ScenariError(
            "INVALID_PAGINATION", "limit must be 1–100 and offset must be nonnegative."
        )
