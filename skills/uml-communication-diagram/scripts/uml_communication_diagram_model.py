#!/usr/bin/env python3
"""Validation of a UML communication diagram model (python3, standard library only).

    validate(model) -> list[str]                             every problem found, empty when the model is valid
    python3 uml_communication_diagram_model.py <model.json>  print the problems, exit 1 when there are any

The model format is described in ../references/model.md. Every problem names the element by its path
(messages[0].steps[1]) and, once it is a message, by its sequence number and label
(message 1.2a "charge(total)"), the numbers the page derives from order and nesting.
"""
import json
import re
import string
import sys

MAX_BOXES = 16
MAX_BRANCHES = 26
LIFELINE_KINDS = ("lifeline", "actor")
MESSAGE_KINDS = ("sync", "async")

MODEL_FIELDS = ("title", "description", "boxes", "lifelines", "links", "messages")
BOX_FIELDS = ("id", "label")
LIFELINE_FIELDS = ("name", "kind", "type", "box", "stereotypes")
LINK_FIELDS = ("from", "to")
MESSAGE_FIELDS = ("message", "kind", "from", "to", "guard", "iteration", "reply", "steps")
CONCURRENT_FIELDS = ("concurrent",)

# Markup, as far as a model can tell it from a generic type such as List<Order>: a closing tag, a comment
# or declaration, or an opening tag of an HTML element that no type is named after (a one-letter element
# only with an attribute).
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
        if key in allowed:
            continue
        if key == "number":
            errors.append("%s: unknown field \"number\"; message numbers are derived from order and nesting, "
                          "never written in a model" % where)
        else:
            errors.append("%s: unknown field %s; a model holds data only (allowed: %s), never markup, "
                          "styles, scripts, positions or numbers" % (where, _q(key), ", ".join(allowed)))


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


def _lifeline(names, value, where, field, errors):
    """Check that `value` names a lifeline of the model."""
    if not _nonempty(value):
        errors.append("%s: %s must name a lifeline" % (where, field))
    elif value not in names:
        errors.append("%s: %s names %s, which is not a lifeline of the model" % (where, field, _q(value)))


def _check_message(step, where, number, names, errors):
    path = where
    label = step.get("message")
    if _nonempty(label):
        where = "%s (message %s %s)" % (where, number, _q(label))   # a problem names the message
    else:
        where = "%s (message %s)" % (where, number)
        errors.append("%s: message must be a non-empty label" % where)
    _check_fields(step, MESSAGE_FIELDS, where, errors)
    kind = step.get("kind")
    if kind not in MESSAGE_KINDS:
        errors.append("%s: kind %s is not allowed; use one of: %s" % (
            where, _q(kind) if kind is not None else "(missing)", ", ".join(MESSAGE_KINDS)))
    for field in ("from", "to"):
        if field not in step:
            errors.append("%s: %s must name a lifeline" % (where, field))
        else:
            _lifeline(names, step[field], where, field, errors)
    if "guard" in step and "iteration" in step:
        errors.append("%s: a message has a guard or an iteration, not both" % where)
    if "guard" in step and not _nonempty(step["guard"]):
        errors.append("%s: guard must be a non-empty text when present" % where)
    if "iteration" in step and not isinstance(step["iteration"], str):
        errors.append("%s: iteration must be a text (empty for a bare *) when present" % where)
    if "reply" in step:
        if kind != "sync":
            errors.append("%s: only a sync message has a reply, not %s" % (where, _q(kind)))
        elif not (step["reply"] is True or _nonempty(step["reply"])):
            errors.append("%s: reply must be a label or true" % where)
    if "steps" in step:
        _check_steps(step["steps"], path + ".steps", number, names, errors)


def _check_concurrent(step, where, number, names, errors):
    _check_fields(step, CONCURRENT_FIELDS, where, errors)
    branches = step.get("concurrent")
    if not isinstance(branches, list):
        errors.append("%s: concurrent must be a list of two to %d messages" % (where, MAX_BRANCHES))
        return
    if len(branches) < 2:
        errors.append("%s: a concurrent step needs at least two branches, found %d" % (where, len(branches)))
    if len(branches) > MAX_BRANCHES:
        errors.append("%s: a concurrent step has at most %d branches, found %d" % (where, MAX_BRANCHES, len(branches)))
    for j, branch in enumerate(branches[:MAX_BRANCHES]):
        here = "%s.concurrent[%d]" % (where, j)
        if not isinstance(branch, dict) or "message" not in branch:
            errors.append("%s: a branch is exactly one message" % here)
            continue
        _check_message(branch, here, number + string.ascii_lowercase[j], names, errors)


def _check_steps(steps, where, prefix, names, errors):
    if not isinstance(steps, list):
        errors.append("%s: must be a list of steps" % where)
        return
    for i, step in enumerate(steps):
        here = "%s[%d]" % (where, i)
        number = "%s%d" % (prefix + "." if prefix else "", i + 1)
        if not isinstance(step, dict):
            errors.append("%s: a step must be an object" % here)
        elif "concurrent" in step:
            _check_concurrent(step, here, number, names, errors)
        elif "message" in step:
            _check_message(step, here, number, names, errors)
        else:
            errors.append("%s: a step is a message or a concurrent step" % here)
            _check_fields(step, MESSAGE_FIELDS + CONCURRENT_FIELDS, here, errors)


def _validate_boxes(model, errors):
    boxes = model.get("boxes", [])
    ids = set()
    if not isinstance(boxes, list):
        errors.append("boxes: must be a list")
        return ids
    if len(boxes) > MAX_BOXES:
        errors.append("boxes: %d boxes, at most %d boxes are allowed; merge boxes or split the diagram" % (len(boxes), MAX_BOXES))
    for i, b in enumerate(boxes):
        where = "boxes[%d]" % i
        if not isinstance(b, dict):
            errors.append("%s: must be an object with id and label" % where)
            continue
        _check_fields(b, BOX_FIELDS, where, errors)
        if not _nonempty(b.get("id")):
            errors.append("%s: id required (a non-empty string)" % where)
        elif b["id"] in ids:
            errors.append("%s: duplicate box %s" % (where, _q(b["id"])))
        else:
            ids.add(b["id"])
        if not _nonempty(b.get("label")):
            errors.append("%s: label required (a non-empty string)" % where)
    return ids


def _validate_lifelines(model, box_ids, errors):
    names = []
    items = model.get("lifelines")
    if not isinstance(items, list) or not items:
        errors.append("lifelines: required (a non-empty list)")
        return names
    seen = set()
    for i, p in enumerate(items):
        where = "lifelines[%d]" % i
        if not isinstance(p, dict):
            errors.append("%s: must be an object" % where)
            continue
        _check_fields(p, LIFELINE_FIELDS, where, errors)
        name = p.get("name")
        if not _nonempty(name):
            errors.append("%s: name required (a non-empty string)" % where)
        elif name in seen:
            errors.append("%s: duplicate lifeline %s" % (where, _q(name)))
        else:
            seen.add(name)
            names.append(name)
        if "kind" in p and p["kind"] not in LIFELINE_KINDS:
            errors.append("%s: kind %s is not allowed; use one of: %s" % (where, _q(p["kind"]), ", ".join(LIFELINE_KINDS)))
        if "type" in p and not _nonempty(p["type"]):
            errors.append("%s: type must be a non-empty text when present" % where)
        if "box" in p and p["box"] not in box_ids:
            errors.append("%s: lifeline %s names the box %s, which the model does not define" % (where, _q(name), _q(p["box"])))
        stereo = p.get("stereotypes", [])
        if not isinstance(stereo, list) or not all(_nonempty(s) for s in stereo):
            errors.append("%s: stereotypes must be a list of non-empty texts" % where)
    if len(items) < 2:
        errors.append("lifelines: a communication diagram needs at least two lifelines, found %d" % len(items))
    return names


def _validate_links(model, names, errors):
    links = model.get("links", [])
    if not isinstance(links, list):
        errors.append("links: must be a list")
        return
    seen = {}
    for i, l in enumerate(links):
        where = "links[%d]" % i
        if not isinstance(l, dict):
            errors.append("%s: must be an object with from and to" % where)
            continue
        _check_fields(l, LINK_FIELDS, where, errors)
        for field in ("from", "to"):
            _lifeline(names, l.get(field), where, field, errors)
        if _nonempty(l.get("from")) and _nonempty(l.get("to")):
            pair = frozenset((l["from"], l["to"]))
            if pair in seen:
                errors.append("%s: duplicate link between %s and %s (declared at links[%d]); a pair is declared once, "
                              "whichever way round" % (where, _q(l["from"]), _q(l["to"]), seen[pair]))
            else:
                seen[pair] = i


def validate(model):
    """Return the list of problems found in a UML communication diagram model; an empty list means valid."""
    errors = []
    if not isinstance(model, dict):
        return ["model: must be a JSON object"]
    _check_fields(model, MODEL_FIELDS, "model", errors)
    if not _nonempty(model.get("title")):
        errors.append("title: required (a non-empty string)")
    if "description" in model and not isinstance(model["description"], str):
        errors.append("description: must be text")
    box_ids = _validate_boxes(model, errors)
    names = _validate_lifelines(model, box_ids, errors)
    _validate_links(model, names, errors)
    steps = model.get("messages")
    if not isinstance(steps, list) or not steps:
        errors.append("messages: required, at least one message (a non-empty list of steps)")
    else:
        _check_steps(steps, "messages", "", set(names), errors)
    _scan_markup(model, "model", errors)
    return errors


def main(argv):
    if len(argv) != 2:
        print("usage: uml_communication_diagram_model.py <model.json>", file=sys.stderr)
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
