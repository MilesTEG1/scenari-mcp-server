"""Tests for recursive link graph traversal and backlink discovery."""

from scenari_mcp.client import ScenariClient


def test_link_graph_detects_broken_links_cycles_and_backlinks(api):
    api.items = {
        "/a.unit": (
            '<?xml version="1.0"?>'
            '<sc:item xmlns:sc="http://www.utc.fr/ics/scenari/v3/core" '
            'xmlns:cp="canope.fr:canoprof">'
            "<cp:textActivity>"
            '<sp:next xmlns:sp="http://www.utc.fr/ics/scenari/v3/primitive" sc:refUri="/b.unit"/>'
            '<sp:bad xmlns:sp="http://www.utc.fr/ics/scenari/v3/primitive" '
            'sc:refUri="/missing.unit"/>'
            "</cp:textActivity></sc:item>"
        ),
        "/b.unit": (
            '<?xml version="1.0"?>'
            '<sc:item xmlns:sc="http://www.utc.fr/ics/scenari/v3/core" '
            'xmlns:op="utc.fr:ics/opale3">'
            "<op:expM>"
            '<sp:back xmlns:sp="http://www.utc.fr/ics/scenari/v3/primitive" sc:refUri="/a.unit"/>'
            "</op:expM></sc:item>"
        ),
    }

    with ScenariClient(api.settings) as client:
        graph = client.get_link_graph("dokiel-test", "/a.unit", max_depth=3)
        paths = {n["path"]: n for n in graph["nodes"]}
        assert paths["/a.unit"]["model"] == "cp_textActivity"
        assert paths["/b.unit"]["model"] == "op_expM"
        assert paths["/missing.unit"]["type"] == "missing"
        assert len(graph["broken_references"]) == 1
        assert graph["broken_references"][0]["target"] == "/missing.unit"
        assert len(graph["cycles"]) == 1
        assert graph["cycles"][0]["target"] == "/a.unit"
        assert graph["truncated"] is False

        backlinks = client.get_backlinks("dokiel-test", "/b.unit")
        assert backlinks["count"] == 1
        assert backlinks["backlinks"][0]["path"] == "/a.unit"


def test_link_graph_respects_max_depth_truncation(api):
    api.items = {
        "/root.unit": (
            '<?xml version="1.0"?>'
            '<sc:item xmlns:sc="http://www.utc.fr/ics/scenari/v3/core" '
            'xmlns:cp="canope.fr:canoprof">'
            "<cp:textActivity>"
            '<sp:next xmlns:sp="http://www.utc.fr/ics/scenari/v3/primitive" '
            'sc:refUri="/leaf.unit"/>'
            "</cp:textActivity></sc:item>"
        ),
        "/leaf.unit": (
            '<?xml version="1.0"?>'
            '<sc:item xmlns:sc="http://www.utc.fr/ics/scenari/v3/core" '
            'xmlns:cp="canope.fr:canoprof">'
            "<cp:textActivity>"
            '<sp:next xmlns:sp="http://www.utc.fr/ics/scenari/v3/primitive" '
            'sc:refUri="/deep.unit"/>'
            "</cp:textActivity></sc:item>"
        ),
        "/deep.unit": (
            '<?xml version="1.0"?>'
            '<sc:item xmlns:sc="http://www.utc.fr/ics/scenari/v3/core" '
            'xmlns:cp="canope.fr:canoprof">'
            "<cp:textActivity/></sc:item>"
        ),
    }

    with ScenariClient(api.settings) as client:
        graph = client.get_link_graph("dokiel-test", "/root.unit", max_depth=1)
        assert graph["truncated"] is True
        assert {n["path"] for n in graph["nodes"]} == {"/root.unit", "/leaf.unit"}
