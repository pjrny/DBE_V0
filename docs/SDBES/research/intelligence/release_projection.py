"""Deterministic release projection. No network, AI, or automatic approval."""
import argparse
import datetime as dt
import json
from pathlib import Path
from urllib.parse import urlparse
import xml.etree.ElementTree as ET

def https(value):
    p = urlparse(value)
    return p.scheme == "https" and bool(p.netloc) and not p.username and not p.password

def project(index, policy):
    allowed = {c["id"] for c in policy["categories"]}
    tags = set(policy["additional_tags"])
    seen, released = set(), []
    for r in index["records"]:
        if r["id"] in seen:
            raise ValueError("duplicate record")
        seen.add(r["id"])
        if r.get("publication_status") != "approved_public":
            continue
        required = ("id", "title", "summary", "public_url", "source_url",
                    "source_revision", "approved_by", "published_at", "rights",
                    "evidence_scope", "category")
        if any(not isinstance(r.get(k), str) or not r[k].strip() for k in required):
            raise ValueError("missing publication evidence")
        if r.get("public_safe") is not True or r.get("rights") != "cleared":
            raise ValueError("publication not cleared")
        if not https(r["public_url"]) or not https(r["source_url"]):
            raise ValueError("invalid URL")
        if r["category"] not in allowed or not set(r.get("tags", [])) <= tags:
            raise ValueError("unknown topic")
        date = dt.datetime.fromisoformat(r["published_at"].replace("Z", "+00:00"))
        if date.tzinfo is None:
            raise ValueError("timezone required")
        released.append({k:r[k] for k in required if k not in ("approved_by", "rights")} |
                        {"tags": r.get("tags", [])})
    return sorted(released, key=lambda r:(dt.datetime.fromisoformat(r["published_at"].replace("Z", "+00:00")),r["id"]), reverse=True)

def rss(records, topic, site_url):
    from email.utils import format_datetime
    root = ET.Element("rss", version="2.0")
    c = ET.SubElement(root, "channel")
    for k,v in [("title","DBE Research Intelligence — "+topic),("link",site_url),("description","Reviewed DBE research release records")]:
        ET.SubElement(c,k).text=v
    for r in records:
        if topic != "all" and topic != r["category"] and topic not in r["tags"]:
            continue
        it = ET.SubElement(c,"item")
        for k,v in [("title",r["title"]),("link",r["public_url"]),("description",r["summary"]+" | Scope: "+r["evidence_scope"]),("pubDate",format_datetime(dt.datetime.fromisoformat(r["published_at"].replace("Z","+00:00"))))]:
            ET.SubElement(it,k).text=v
        ET.SubElement(it,"guid",isPermaLink="false").text="urn:dbe:research:"+r["id"]
    return ET.tostring(root,encoding="utf-8",xml_declaration=True)

def build(index, policy, output, site_url):
    if not https(site_url):
        raise ValueError("explicit HTTPS website required")
    records = project(index,policy)
    output.mkdir(parents=True,exist_ok=True)
    (output/"index.json").write_text(json.dumps(records,indent=2)+"\n")
    topics = ["all"]+[c["id"] for c in policy["categories"]]+policy["additional_tags"]
    for topic in sorted(set(topics)):
        if not topic.replace("-","").isalnum():
            raise ValueError("invalid topic")
        (output/(topic+".rss")).write_bytes(rss(records,topic,site_url))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("index",type=Path);p.add_argument("policy",type=Path)
    p.add_argument("output",type=Path);p.add_argument("--site-url",required=True)
    a=p.parse_args()
    build(json.loads(a.index.read_text()),json.loads(a.policy.read_text()),a.output,a.site_url)
