#!/usr/bin/env python3
"""The ciris URI of CC 2.6.8.1, read from the text's words, gives the answer every pinned vector states.

manifests/uri_vectors.json holds the known answers. Each case is a URI, sometimes with what the reader was
handed beside it (the act at hand, the anchor of the bundle a party served, whether a row chains to the root,
the digests an alias resolved to), and the one answer: the parsed target, or a refusal by name.

The reader below is written from CC 2.6.8.1 and, for a code, from CC 2.6.8: prefix, canonical base32 without
padding, CRC-16-CCITT (polynomial 0x1021, initial 0xFFFF) over the payload, then the payload's layout.

  --write-vectors   rebuild the manifest from the cases in this file
  --self-test       plant three wrong readers (upper-case hex accepted; a query ignored; a node code taken as
                    a contact) and require the vectors to refuse each

stdlib only. Exit 0 when every check holds.
"""
import base64, json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PATH = os.path.join(ROOT, "manifests", "uri_vectors.json")
KINDS = {1: "user", 2: "agent", 3: "node", 4: "family", 5: "community"}
DIGEST = re.compile(r"sha256:[0-9a-f]{64}\Z")
DIGEST_ANY_CASE = re.compile(r"sha256:[0-9a-fA-F]{64}\Z")
SEGMENT = re.compile(r"[A-Za-z0-9._~-]+\Z")
TAKES = {"contact": {"user", "agent"}, "claim": {"node"}, "peer": {"node"}, "open_room": {"family", "community"}}


class Refused(Exception):
    pass


def crc16(data):
    crc = 0xFFFF
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


def b32(data):
    return base64.b32encode(data).decode().rstrip("=")


def endpoint(buf, at):
    """transport_identity(64) | hint_count(1) = 0..=8 | hint_count x [ type(1) | len(1) | body(len) ]"""
    if len(buf) < at + 65:
        raise Refused("fedcode_truncated")
    count = buf[at + 64]
    if count > 8:
        raise Refused("fedcode_hint_count")
    at += 65
    for _ in range(count):
        if len(buf) < at + 2 or len(buf) < at + 2 + buf[at + 1]:
            raise Refused("fedcode_truncated")
        at += 2 + buf[at + 1]
    return at


def read_code(text):
    """CC 2.6.8: the code of this mesh. Returns its kind."""
    text = re.sub(r"[\s-]", "", text).upper()
    for earlier in ("CIRISV1", "CIRISV2", "CIRISV3"):
        if text.startswith(earlier):
            raise Refused("fedcode_earlier_form")
    if not text.startswith("CIRISV4"):
        raise Refused("fedcode_prefix")
    body = text[len("CIRISV4"):]
    try:
        raw = base64.b32decode(body + "=" * (-len(body) % 8))
    except Exception:
        raise Refused("fedcode_base32")
    if b32(raw) != body:
        raise Refused("fedcode_base32")
    if len(raw) < 2 + 34:
        raise Refused("fedcode_truncated")
    payload, crc = raw[:-2], int.from_bytes(raw[-2:], "big")
    if crc16(payload) != crc:
        raise Refused("fedcode_crc")
    if len(payload) > 1024:
        raise Refused("fedcode_payload_too_large")
    if payload[0] != 4:
        raise Refused("fedcode_version")
    kind = KINDS.get(payload[1])
    if kind is None:
        raise Refused("fedcode_kind")
    at = 34
    if kind == "user":
        if len(payload) < 35:
            raise Refused("fedcode_truncated")
        nodes = payload[34]
        if nodes > 4:
            raise Refused("fedcode_node_count")
        at = 35
        for _ in range(nodes):
            if len(payload) < at + 32:
                raise Refused("fedcode_truncated")
            at = endpoint(payload, at + 32)
    elif kind == "node":
        at = endpoint(payload, at)
    if at != len(payload):
        raise Refused("fedcode_nodes_not_user" if kind not in ("user", "node") else "fedcode_trailing_bytes")
    return kind


def digest(text, pattern):
    if not pattern.match(text):
        raise Refused("uri_digest_malformed")
    return text


def read(uri, upper_hex=False, drop_query=False):
    """CC 2.6.8.1: the grammar. Returns the target as a dict."""
    pattern = DIGEST_ANY_CASE if upper_hex else DIGEST
    if uri[:8].lower() != "ciris://":
        raise Refused("uri_scheme")
    rest = uri[8:]
    if "?" in rest or "#" in rest:
        if not drop_query:
            raise Refused("uri_query_or_fragment")
        rest = re.split(r"[?#]", rest)[0]
    word, slash, tail = rest.partition("/")
    word = word.lower()
    if not slash or word not in ("code", "row", "blob", "root"):
        raise Refused("uri_target_unknown")
    if word == "code":
        return {"target": "code", "kind": read_code(tail)}
    if word in ("row", "blob"):
        return {"target": word, "digest": digest(tail, pattern)}
    anchor, slash, under = tail.partition("/")
    out = {"target": "root", "anchor": digest(anchor, pattern)}
    if not slash:
        return out
    word, slash, tail = under.partition("/")
    if not slash or word not in ("row", "blob", "name"):
        raise Refused("uri_target_unknown")
    if word == "name":
        segments = tail.split("/")
        if not all(SEGMENT.match(s) for s in segments):
            raise Refused("uri_segment_malformed")
        out["under"] = {"target": "name", "segments": segments}
    else:
        out["under"] = {"target": word, "digest": digest(tail, pattern)}
    return out


def resolve(case, node_is_contact=False, **reader):
    """The answer for one case: the grammar, then what the reader was handed beside the URI."""
    got = read(case["uri"], **reader)
    act = case.get("act")
    if act and got["target"] == "code":
        takes = TAKES[act] | ({"node"} if node_is_contact and act == "contact" else set())
        if got["kind"] not in takes:
            raise Refused("uri_code_kind_not_accepted")
    if got["target"] == "root":
        if "served_anchor" in case and case["served_anchor"] != got["anchor"]:
            raise Refused("uri_root_not_anchor")
        if case.get("chains") is False:
            raise Refused("uri_not_under_root")
        if len(set(case.get("alias_digests", []))) > 1:
            raise Refused("uri_alias_conflict")
    return got


def answer(case, **reader):
    try:
        return {"accept": resolve(case, **reader)}
    except Refused as r:
        return {"refuse": str(r)}


def web(url):
    """CC 2.6.8.1 web forms: the fragment form, and the root form whose path ends in the target."""
    if "#" in url:
        return url.split("#", 1)[1]
    at = url.find("/root/sha256:")
    return "ciris://" + url[at + 1:] if at >= 0 else None


def code(kind, nodes=(), tail=b""):
    kid = bytes(range(32))
    payload = bytes([4, kind]) + kid
    ep = lambda i: bytes([0x40 + i]) * 64 + bytes([1]) + bytes([1, 13]) + (4242).to_bytes(2, "big") + b"example.net"
    if kind == 1:
        payload += bytes([len(nodes)]) + b"".join(bytes([0x80 + i]) * 32 + ep(i) for i in nodes)
    elif kind == 3:
        payload += ep(0)
    payload += tail
    return "CIRIS-V4-" + b32(payload + crc16(payload).to_bytes(2, "big"))


def cases():
    a, b = "sha256:" + "0a" * 32, "sha256:" + "1b" * 32
    user, node, room = code(1, nodes=(0,)), code(3), code(5)
    bare = code(1)
    return [
        {"name": "a person's code with one node", "uri": "ciris://code/" + user, "act": "contact"},
        {"name": "a person's code with no node", "uri": "ciris://code/" + bare, "act": "contact"},
        {"name": "the scheme and the opening word in upper case", "uri": "CIRIS://CODE/" + bare},
        {"name": "a node's code, to claim it", "uri": "ciris://code/" + node, "act": "claim"},
        {"name": "a node's code is never a contact", "uri": "ciris://code/" + node, "act": "contact"},
        {"name": "a room's code", "uri": "ciris://code/" + room, "act": "open_room"},
        {"name": "a room's code carries nothing after its id", "uri": "ciris://code/" + code(5, tail=b"\x00")},
        {"name": "a code of the earlier form", "uri": "ciris://code/CIRIS-V3-AAAA"},
        {"name": "a code with one character changed", "uri": "ciris://code/" + bare[:20] + ("A" if bare[20] != "A" else "B") + bare[21:]},
        {"name": "a row", "uri": "ciris://row/" + a},
        {"name": "a row id in upper-case hexadecimal", "uri": "ciris://row/" + a.upper().replace("SHA256", "sha256")},
        {"name": "a row id that is short", "uri": "ciris://row/" + a[:-2]},
        {"name": "a row id with no digest form", "uri": "ciris://row/" + a[7:]},
        {"name": "bytes", "uri": "ciris://blob/" + a},
        {"name": "a query", "uri": "ciris://blob/" + a + "?key=00"},
        {"name": "a fragment", "uri": "ciris://row/" + a + "#top"},
        {"name": "a trust root", "uri": "ciris://root/" + a, "served_anchor": a},
        {"name": "a party serves another first bundle", "uri": "ciris://root/" + a, "served_anchor": b},
        {"name": "a row under a root", "uri": "ciris://root/" + a + "/row/" + b, "chains": True},
        {"name": "a row whose signer holds no grant under the root", "uri": "ciris://root/" + a + "/row/" + b, "chains": False},
        {"name": "bytes under a root", "uri": "ciris://root/" + a + "/blob/" + b, "chains": True},
        {"name": "an alias with one digest", "uri": "ciris://root/" + a + "/name/tool/1.0/tool.whl", "alias_digests": [b]},
        {"name": "an alias with two digests", "uri": "ciris://root/" + a + "/name/tool/1.0/tool.whl", "alias_digests": [a, b]},
        {"name": "an alias with an empty segment", "uri": "ciris://root/" + a + "/name/tool//tool.whl"},
        {"name": "an alias with a space", "uri": "ciris://root/" + a + "/name/my%20tool"},
        {"name": "a word no target opens with", "uri": "ciris://room/" + a},
        {"name": "an application's sign-in callback", "uri": "ciris://oauth/callback"},
        {"name": "a word no target opens with, under a root", "uri": "ciris://root/" + a + "/code/" + bare},
        {"name": "another scheme", "uri": "https://example.net/row/" + a},
    ]


def build():
    out = []
    for c in cases():
        out.append(dict(c, **answer(c)))
    a = "sha256:" + "0a" * 32
    forms = [
        {"name": "the whole URI as the fragment", "url": "https://example.net/open#ciris://row/" + a},
        {"name": "a root in the path", "url": "https://example.net/get/root/" + a + "/name/tool/1.0/tool.whl"},
    ]
    for f in forms:
        f["uri"] = web(f["url"])
    return {"section": "CC 2.6.8.1", "cases": out, "web_forms": forms}


def main():
    if "--write-vectors" in sys.argv:
        with open(PATH, "w") as f:
            json.dump(build(), f, indent=1)
            f.write("\n")
        print("wrote", os.path.relpath(PATH, ROOT))
        return 0
    held = json.load(open(PATH))
    if held != build():
        print("manifests/uri_vectors.json is not what the cases build: run --write-vectors")
        return 1
    bad = 0
    refusals = set()
    for c in held["cases"]:
        want = {k: c[k] for k in ("accept", "refuse") if k in c}
        if answer(c) != want:
            bad += 1
            print("FAIL", c["name"])
        refusals.add(c.get("refuse"))
    for f in held["web_forms"]:
        if web(f["url"]) != f["uri"] or "accept" not in answer({"uri": f["uri"]}):
            bad += 1
            print("FAIL", f["name"])
    named = {"uri_scheme", "uri_target_unknown", "uri_digest_malformed", "uri_segment_malformed",
             "uri_query_or_fragment", "uri_code_kind_not_accepted", "uri_root_not_anchor", "uri_not_under_root",
             "uri_alias_conflict"}
    text = open(os.path.join(ROOT, "constitution", "part_2_the_grammar.md")).read()
    for token in sorted(named):
        if token not in refusals:
            bad += 1
            print("no vector refuses with", token)
        if "`%s`" % token not in text:
            bad += 1
            print("the text does not name", token)
    if "--self-test" in sys.argv:
        for label, reader in (("upper-case hex accepted", {"upper_hex": True}), ("a query ignored", {"drop_query": True}),
                              ("a node code taken as a contact", {"node_is_contact": True})):
            caught = sum(answer(c, **reader) != {k: c[k] for k in ("accept", "refuse") if k in c} for c in held["cases"])
            if not caught:
                bad += 1
                print("self-test: no vector refuses the reader with", label)
            else:
                print("self-test: %d vector(s) refuse the reader with %s" % (caught, label))
    print("%d cases, %d web forms, %d refusals named: %s" % (len(held["cases"]), len(held["web_forms"]), len(named),
                                                              "ok" if not bad else "%d bad" % bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
