#!/usr/bin/env python3
"""Validation of a UML use case diagram model (python3, standard library only).

    validate(model) -> list[str]                        every problem found, empty when the model is valid
    python3 uml_use_case_diagram_model.py <model.json>  print the problems, exit 1 when there are any

The model format is described in ../references/model.md.
"""
import json
import re
import sys

NOTATIONS = ("figure", "box")
RELATIONSHIP_KINDS = ("association", "include", "extend", "generalization")
MAX_SUBJECTS = 16
MULTIPLICITY = re.compile(r"^(\*|\d+|\d+\.\.(\d+|\*))$")
MULTIPLICITY_FORMS = "n, n..m, n..* or *, with whole numbers and n not greater than m"

MODEL_FIELDS = ("title", "description", "actors", "useCases", "subjects", "relationships")
ACTOR_FIELDS = ("id", "name", "notation", "abstract", "stereotypes")
USE_CASE_FIELDS = ("id", "name", "subject", "abstract", "stereotypes", "extensionPoints")
SUBJECT_FIELDS = ("id", "name")
RELATIONSHIP_FIELDS = ("kind", "from", "to", "fromMultiplicity", "toMultiplicity", "condition",
                       "extensionPoint", "label")

# Markup, as far as a model can tell it from plain text: a closing tag, a comment or declaration, or an
# opening tag of an HTML element (a one-letter element only with an attribute).
MARKUP = re.compile(
    r"</|<[!?]|"
    r"<\s*(script|style|iframe|object|embed|link|meta|svg|img|form|input|div|span|table|html|body|head|base|"
    r"template|button|textarea|br|hr)(?=[\s/>])|"
    r"<\s*[a-z]\s+[a-z-]+\s*=",
    re.I)


def _q(value):
    return '"%s"' % value


def _nonempty(value):
    return isinstance(value, str) and value.strip() != ""


def _check_fields(obj, allowed, where, errors):
    for key in obj:
        if key not in allowed:
            errors.append("%s: unknown field %s; a model holds data only (allowed: %s), never markup, "
                          "styles, scripts or positions" % (where, _q(key), ", ".join(allowed)))


def _scan_markup(value, where, errors):
    if isinstance(value, str):
        if MARKUP.search(value):
            errors.append("%s: contains markup; write plain text only" % where)
    elif isinstance(value, dict):
        for k, v in value.items():
            _scan_markup(v, "%s.%s" % (where, k), errors)
    elif isinstance(value, list):
        for i, v in enumerate(value):
            _scan_markup(v, "%s[%d]" % (where, i), errors)


def _bad_multiplicity(value):
    """True when `value` is not a multiplicity: n, n..m, n..* or *, with n not greater than m."""
    if not isinstance(value, str) or not MULTIPLICITY.match(value):
        return True
    if ".." in value:
        low, high = value.split("..")
        return high != "*" and int(low) > int(high)
    return False


def _string_list(value, where, errors):
    if not isinstance(value, list) or not all(_nonempty(v) for v in value):
        errors.append("%s: must be a list of non-empty text values" % where)
        return False
    return True


def _abstract_flag(obj, where, errors):
    if "abstract" in obj and not isinstance(obj["abstract"], bool):
        errors.append("%s: abstract must be true or false" % where)


def _validate_subjects(model, errors):
    ids = set()
    subjects = model.get("subjects", [])
    if not isinstance(subjects, list):
        errors.append("subjects: must be a list")
        return ids
    if len(subjects) > MAX_SUBJECTS:
        errors.append("subjects: %d subjects, at most %d are allowed (the five group colors cycle, and every "
                      "zone is labelled); merge subjects or split the diagram" % (len(subjects), MAX_SUBJECTS))
    for i, s in enumerate(subjects):
        where = "subjects[%d]" % i
        if not isinstance(s, dict):
            errors.append("%s: must be an object with id and name" % where)
            continue
        _check_fields(s, SUBJECT_FIELDS, where, errors)
        sid = s.get("id")
        if not _nonempty(sid):
            errors.append("%s: id is required (a non-empty string)" % where)
            continue
        if sid in ids:
            errors.append("%s: duplicate subject id %s" % (where, _q(sid)))
        ids.add(sid)
        if not _nonempty(s.get("name")):
            errors.append("subject %s: name is required (a non-empty string)" % _q(sid))
    return ids


def _validate_actors(model, errors):
    """Return {id: notation}."""
    result = {}
    actors = model.get("actors")
    if not isinstance(actors, list) or not actors:
        errors.append("actors: at least one actor is required")
        return result
    for i, a in enumerate(actors):
        where = "actors[%d]" % i
        if not isinstance(a, dict):
            errors.append("%s: must be an object with an id and a name" % where)
            continue
        aid = a.get("id")
        if not _nonempty(aid):
            errors.append("%s: id is required (a non-empty string)" % where)
            continue
        aw = "actor %s" % _q(aid)
        if "subject" in a:
            errors.append("%s: an actor stands outside every subject; drop the subject field" % aw)
        _check_fields({k: v for k, v in a.items() if k != "subject"}, ACTOR_FIELDS, aw, errors)
        if aid in result:
            errors.append("%s: duplicate id %s" % (where, _q(aid)))
        if not _nonempty(a.get("name")):
            errors.append("%s: name is required (a non-empty string)" % aw)
        notation = a.get("notation", "figure")
        if notation not in NOTATIONS:
            errors.append("%s: notation %s is not allowed; use one of: %s" % (aw, _q(notation), ", ".join(NOTATIONS)))
        _abstract_flag(a, aw, errors)
        if "stereotypes" in a:
            _string_list(a["stereotypes"], "%s: stereotypes" % aw, errors)
        result[aid] = notation
    return result


def _validate_use_cases(model, subject_ids, actor_ids, errors):
    """Return {id: [extension points]}."""
    result = {}
    use_cases = model.get("useCases")
    if not isinstance(use_cases, list) or not use_cases:
        errors.append("useCases: at least one use case is required")
        return result
    for i, u in enumerate(use_cases):
        where = "useCases[%d]" % i
        if not isinstance(u, dict):
            errors.append("%s: must be an object with an id and a name" % where)
            continue
        uid = u.get("id")
        if not _nonempty(uid):
            errors.append("%s: id is required (a non-empty string)" % where)
            continue
        uw = "use case %s" % _q(uid)
        _check_fields(u, USE_CASE_FIELDS, uw, errors)
        if uid in result:
            errors.append("%s: duplicate id %s" % (where, _q(uid)))
        elif uid in actor_ids:
            errors.append("%s: duplicate id %s (an actor and a use case share it; ids are one namespace)"
                          % (where, _q(uid)))
        if not _nonempty(u.get("name")):
            errors.append("%s: name is required (a non-empty string)" % uw)
        subject = u.get("subject")
        if "subject" in u and subject not in subject_ids:
            known = ", ".join(sorted(subject_ids)) if subject_ids else "none defined"
            errors.append("%s: unknown subject %s (known subjects: %s)" % (uw, _q(subject), known))
        _abstract_flag(u, uw, errors)
        if "stereotypes" in u:
            _string_list(u["stereotypes"], "%s: stereotypes" % uw, errors)
        points = []
        if "extensionPoints" in u and _string_list(u["extensionPoints"], "%s: extensionPoints" % uw, errors):
            for p in u["extensionPoints"]:
                if p in points:
                    errors.append("%s: duplicate extension point %s" % (uw, _q(p)))
                points.append(p)
        result.setdefault(uid, points)
    return result


def _cycle(edges):
    """The first cycle of a directed graph as a list of ids closed on its start, or None."""
    graph = {}
    for a, b in edges:
        graph.setdefault(a, []).append(b)
    state, stack = {}, []

    def visit(n):
        state[n] = 1
        stack.append(n)
        for m in graph.get(n, []):
            if state.get(m) == 1:
                return stack[stack.index(m):] + [m]
            if m not in state:
                found = visit(m)
                if found:
                    return found
        stack.pop()
        state[n] = 2
        return None

    for n in list(graph):
        if n not in state:
            found = visit(n)
            if found:
                return found
    return None


def _validate_ends(r, label, errors):
    kind = r.get("kind")
    for field in ("fromMultiplicity", "toMultiplicity"):
        if field not in r:
            continue
        if kind != "association":
            errors.append("%s: %s is allowed only on an association" % (label, field))
        elif _bad_multiplicity(r[field]):
            errors.append("%s: %s %s is not allowed; use %s" % (label, field, _q(r[field]), MULTIPLICITY_FORMS))
    for field in ("condition", "extensionPoint"):
        if field in r:
            if kind != "extend":
                errors.append("%s: %s is allowed only on an extend" % (label, field))
            elif not _nonempty(r[field]):
                errors.append("%s: %s must be a non-empty string" % (label, field))
    if "label" in r and not isinstance(r["label"], str):
        errors.append("%s: label must be text" % label)


def _validate_relationships(model, actors, use_cases, errors):
    rels = model.get("relationships", [])
    if not isinstance(rels, list):
        errors.append("relationships: must be a list")
        return
    includes, generalizations = [], []
    for i, r in enumerate(rels):
        if not isinstance(r, dict):
            errors.append("relationships[%d]: must be an object" % i)
            continue
        label = "relationships[%d] (%s -> %s)" % (i, r.get("from"), r.get("to"))
        _check_fields(r, RELATIONSHIP_FIELDS, label, errors)
        kind = r.get("kind")
        if kind not in RELATIONSHIP_KINDS:
            errors.append("%s: kind %s is not allowed; use one of: %s"
                          % (label, _q(kind) if kind is not None else "missing", ", ".join(RELATIONSHIP_KINDS)))
        known = True
        for end in ("from", "to"):
            v = r.get(end)
            if not _nonempty(v):
                errors.append("%s: %s is required (an actor or use case id)" % (label, _q(end)))
                known = False
            elif v not in actors and v not in use_cases:
                errors.append("%s: unknown element %s in %s" % (label, _q(v), _q(end)))
                known = False
        _validate_ends(r, label, errors)
        if not known:
            continue
        src, dst = r["from"], r["to"]
        if src == dst:
            errors.append("%s: an element cannot be joined to itself" % label)
            continue
        src_actor, dst_actor = src in actors, dst in actors
        if kind == "association" and src_actor == dst_actor:
            errors.append("%s: an association joins an actor and a use case" % label)
        elif kind in ("include", "extend") and (src_actor or dst_actor):
            errors.append("%s: an %s joins two use cases" % (label, kind))
        elif kind == "generalization" and src_actor != dst_actor:
            errors.append("%s: a generalization joins two actors or two use cases" % label)
        if kind == "include":
            includes.append((src, dst))
        elif kind == "generalization":
            generalizations.append((src, dst))
        elif kind == "extend" and _nonempty(r.get("extensionPoint")) and not src_actor and not dst_actor:
            if r["extensionPoint"] not in use_cases[dst]:
                have = ", ".join(use_cases[dst]) if use_cases[dst] else "none"
                errors.append("%s: unknown extension point %s (the use case %s lists: %s)"
                              % (label, _q(r["extensionPoint"]), _q(dst), have))
    for word, edges in (("include", includes), ("generalization", generalizations)):
        cycle = _cycle(edges)
        if cycle:
            errors.append("relationships: %s cycle %s" % (word, " -> ".join(cycle)))


def validate(model):
    """Return the list of problems found in a UML use case diagram model; an empty list means valid."""
    errors = []
    if not isinstance(model, dict):
        return ["model: must be a JSON object"]
    _check_fields(model, MODEL_FIELDS, "model", errors)
    if not _nonempty(model.get("title")):
        errors.append("title: required (a non-empty string)")
    if "description" in model and not isinstance(model["description"], str):
        errors.append("description: must be text")
    subject_ids = _validate_subjects(model, errors)
    actors = _validate_actors(model, errors)
    use_cases = _validate_use_cases(model, subject_ids, actors, errors)
    _validate_relationships(model, actors, use_cases, errors)
    _scan_markup(model, "model", errors)
    return errors


def main(argv):
    if len(argv) != 2:
        print("usage: uml_use_case_diagram_model.py <model.json>", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            model = json.load(fh)
    except (OSError, ValueError) as exc:
        print("%s: cannot read the model: %s" % (argv[1], exc), file=sys.stderr)
        return 2
    problems = validate(model)
    for p in problems:
        print("%s: %s" % (argv[1], p))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
