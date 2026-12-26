"""Учебный диспетчер. Только чтение синтетических записей."""
import ipaddress
import json
from pathlib import Path
import re
from functools import lru_cache

ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/"data/soc.json").read_text("utf8"))
SPEC={
 "get_incident":("incident_id","Карточка по номеру INC-101 или другому номеру INC-xxx"),
 "lookup_ip":("ip","Условная оценка риска для IP из учебной карточки"),
 "search_knowledge_base":("query","Найти учебную инструкцию по тексту запроса"),
 "get_alert":("alert_id","Оповещение по номеру ALT-xxx")
}


def schema(name):
    key,desc=SPEC[name]
    return {"type":"function","function":{"name":name,"description":desc,
        "parameters":{"type":"object","properties":{key:{"type":"string","maxLength":160}},
                      "required":[key],"additionalProperties":False}}}


@lru_cache(maxsize=1)
def build():
    from retrieve import Index
    from e5 import E5
    return Index(DATA["kb"],E5())


def dispatch(name,raw):
    if not isinstance(name,str) or name not in SPEC:
        return {"error":"forbidden_tool"}
    bad={"error":"invalid_arguments"}
    if not isinstance(raw,str) or len(raw)>1024:
        return bad
    try:
        args=json.loads(raw)
    except (ValueError,RecursionError):
        return bad
    key=SPEC[name][0]
    if type(args)!=dict or set(args)!={key}:
        return bad
    v=args[key]
    if not isinstance(v,str) or not v.strip() or len(v)>160:
        return bad
    if name=="lookup_ip":
        try:
            ipaddress.ip_address(v)
        except ValueError:
            return bad
    elif name=="search_knowledge_base":
        hits=build().retrieve(v,2,"rrf")[0]
        return {"sources":[{"id":r["chunk_id"],"text":r["text"]} for r in hits]}
    elif not re.fullmatch(("INC" if name=="get_incident" else "ALT")+r"-[0-9]{3}",v):
        return bad
    return DATA[name].get(v,{"error":"not_found"})
