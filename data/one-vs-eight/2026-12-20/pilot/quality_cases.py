"""Original Local AI Lab fixtures. Keep keys and tool state on the evaluator side."""

import ast
import hashlib
import itertools
import json
import operator
import random

CATEGORIES = ("Reasoning", "Math", "Coding", "Tool use", "Long-context accuracy")


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON field")
    return obj


def unpack(s):
    return json.loads(s, object_pairs_hook=unique, parse_constant=reject)


def reject(*args):
    raise ValueError("invalid input")


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def digest(data):
    return hashlib.sha256(canonical(data).encode()).hexdigest()


REASON = [
    ("Run A before C, D immediately after A, and B after C. Order the four jobs.", "ADCB"),
    (
        "A label is blue or white, never both. Blue labels require a stamp. This one has no stamp. What color is it?",
        "white",
    ),
    (
        "Exactly one claim is true. A says the parcel is in bin B. B says it is not in bin B. "
        "C says it is in bin A. Can we identify the exact bin among A, B and C? Answer yes or no.",
        "no",
    ),
    (
        "Nia arrived later than Max but earlier than Ora. Pia arrived after Ora. Who arrived second?",
        "Nia",
    ),
    (
        "The gate opens only if an ID is scanned. An ID was scanned. Must the gate open? Answer yes or no.",
        "no",
    ),
    (
        "Jobs A, B, C go to different rooms 1, 2, 3. C takes room 2. A cannot take 1. "
        "Give the room digits in job order ABC.",
        "312",
    ),
    (
        "A light starts off. SET turns it on. FLIP toggles it. RESET turns it off. "
        "Run SET FLIP RESET FLIP SET FLIP FLIP. Give the final state as on or off.",
        "on",
    ),
    (
        "Reviewers each accept one case. Jo accepts either A or C, Sam only C, Val either B or C. "
        "Each case goes to a different person. Who gets B?",
        "Val",
    ),
    (
        "All tulips in the display are red. Some red flowers in the display wilted. "
        "Must any tulips have wilted? Answer yes or no.",
        "no",
    ),
    (
        "Head east. Turn right twice, then left once. Walk backward, then turn right. "
        "Which direction are you facing? Give the full compass direction.",
        "west",
    ),
]
MATH = [
    (
        "An 18% discount applies to 250 dollars. Then 8% tax applies to the discounted price. Final dollars?",
        "221.4",
    ),
    ("Two pumps take 6 and 10 hours individually to fill a tank. Hours together?", "15/4"),
    (
        "Draw two marbles without replacement from 5 green and 3 white. Probability both are green?",
        "5/14",
    ),
    ("The roots of x^2 - 11x + 24 = 0 are positive. What is the sum of their squares?", "73"),
    ("The mean of 12 samples is 15. Remove samples of 12 and 19. New mean?", "14.9"),
    ("A 2 by 5 grid of unit cells has how many axis-aligned rectangles of all sizes?", "45"),
    (
        "Exactly 3 of 8 distinct tickets are selected without order. How many selections must include ticket 1?",
        "21",
    ),
    ("In a 24-hour day, a clock gains 90 seconds. Seconds gained in 10 hours?", "37.5"),
    ("A delivery takes 60 km at 30 km/h and 60 km at 60 km/h. Average km/h?", "40"),
    ("What is the smallest nonnegative integer congruent to 3 modulo 7 and 4 modulo 5?", "24"),
]

# Small repair tasks with hidden boundaries, including negative, zero and large integers.
# The oracle is used for independent tests, never for executing a model expression.
CODE = [
    (
        "year",
        "Gregorian leap year as a Boolean",
        "year % 4 == 0",
        "year%4==0 and (year%100!=0 or year%400==0)",
        [1, 4, 1600, 1700, 1900, 1996, 2000, 2023, 2024, 2100, 2400],
    ),
    (
        "n,d",
        "floor of 100*n/d, or 0 for d=0. Inputs are nonnegative",
        "100 * (n // d)",
        "100*n//d if d else 0",
        [(0, 0), (1, 6), (2, 3), (0, 3), (3, 3), (10**16 - 1, 10**16), (19, 20)],
    ),
    (
        "n,d",
        "integer ceiling of n/d, d positive",
        "n//d",
        "-(-n//d)",
        list(itertools.product(range(-10, 12), [1, 2, 3, 8])),
    ),
    (
        "n,limit",
        "clamp n to the inclusive interval from 0 to limit, limit nonnegative",
        "min(n,limit)",
        "max(0,min(n,limit))",
        list(itertools.product(range(-3, 12), [0, 1, 7])),
    ),
    (
        "x,y",
        "absolute difference between two signed values",
        "x-y",
        "abs(x-y)",
        list(itertools.product(range(-4, 5), repeat=2)),
    ),
    (
        "start,end",
        "elapsed minutes between two minute-of-day readings, wrapping midnight. Equal means zero",
        "end-start",
        "(end-start)%1440",
        list(itertools.product([0, 1, 655, 1438, 1439], repeat=2)),
    ),
    (
        "n",
        "round nonnegative byte count up to a multiple of 16. Aligned inputs stay unchanged",
        "(n//16+1)*16",
        "(n+15)//16*16",
        [0, 1, 15, 16, 17, 31, 32, 33, 1025, 2**48],
    ),
    (
        "lo,hi,x",
        "Boolean membership in the half-open range from lo inclusive to hi exclusive",
        "lo<=x<=hi",
        "lo<=x<hi",
        list(itertools.product(range(-2, 3), repeat=3)),
    ),
    (
        "used,unit",
        "number of extra items needed for a full batch, or zero if full. unit positive",
        "unit-used%unit",
        "(-used)%unit",
        list(itertools.product(range(13), [1, 2, 4, 5])),
    ),
    (
        "n",
        "Boolean parity check returning True if n is odd, including negative n",
        "n%2==0",
        "n%2!=0",
        list(range(-24, 25)),
    ),
]

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Mod: operator.mod,
    ast.FloorDiv: operator.floordiv,
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
    ast.Not: operator.not_,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}
FUNCS = {"abs": abs, "min": min, "max": max}


def value(node, env):
    """Interpret a tiny integer expression algebra. No compiled model code or Python eval."""

    def get(n):
        result = value(n, env)
        if type(result) not in (int, bool) or result.bit_length() > 256:
            reject()
        return result

    if isinstance(node, ast.Name):
        return env[node.id]
    if isinstance(node, ast.Constant) and type(node.value) in (int, bool):
        return node.value
    if isinstance(node, ast.BinOp):
        return OPS[type(node.op)](get(node.left), get(node.right))
    if isinstance(node, ast.UnaryOp):
        return OPS[type(node.op)](get(node.operand))
    if isinstance(node, ast.BoolOp):
        for child in node.values:
            v = get(child)
            if bool(v) == isinstance(node.op, ast.Or):
                break
        return v
    if isinstance(node, ast.Compare):
        a = get(node.left)
        for op, right in zip(node.ops, node.comparators):
            b = get(right)
            if not OPS[type(op)](a, b):
                return False
            a = b
        return True
    if isinstance(node, ast.IfExp):
        return get(node.body if get(node.test) else node.orelse)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
        return FUNCS[node.func.id](*(get(a) for a in node.args))
    reject()


def code_ok(i, text):
    args, _, _, gold, inputs = CODE[i]
    if len(text) > 512 or len(text.splitlines()) != 1 or "#" in text:
        return False
    allowed = (
        ast.Expression,
        ast.Load,
        ast.Name,
        ast.Constant,
        ast.BinOp,
        ast.UnaryOp,
        ast.BoolOp,
        ast.Compare,
        ast.IfExp,
        ast.Call,
        ast.And,
        ast.Or,
        *OPS,
    )

    def parse(s):
        tree = ast.parse(s, mode="eval")
        for n in ast.walk(tree):
            if not isinstance(n, allowed):
                reject()
            if isinstance(n, ast.Name) and n.id not in list(args.split(",")) + list(FUNCS):
                reject()
            if isinstance(n, ast.Call) and (not isinstance(n.func, ast.Name) or n.func.id not in FUNCS):
                reject()
        return tree.body

    try:
        candidate, ref = parse(text), parse(gold)
        for test in inputs:
            env = dict(zip(args.split(","), test if isinstance(test, tuple) else (test,)))
            got, expected = value(candidate, env), value(ref, env)
            if type(got) is not type(expected) or got != expected:
                return False
        return True
    except (ArithmeticError, SyntaxError, TypeError, KeyError, ValueError, RecursionError):
        return False


def schema(name, description, fields):
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": fields,
                "required": list(fields),
                "additionalProperties": False,
            },
        },
    }


def order(i, seed):
    name = f"J{seed}-{i}"
    delivery = ["Café 北", "Port 3", "Room B", "Desk 4", "Bay Ω"][i % 5]
    parts = [
        {"id": f"{name}-{c}", "units": 2 + i + j, "price": 11 + 3 * j + i}
        for j, c in enumerate("AB" if i in (2, 4, 6, 8) else "A")
    ]
    fee = None if i in (1, 4, 7) else 4 + i
    lookup = {p["id"]: {**p, "order": name, "delivery": delivery, "fee": fee} for p in parts}
    expected = {
        "order": name,
        "total": sum(p["units"] * p["price"] for p in parts) + (fee or 0),
        "ship": {"to": delivery, "fee": fee},
    }
    return lookup, expected


def tool_case(i, seed):
    lookup, _ = order(i, seed)
    string = {"type": "string"}
    tools = [
        schema("read_line", "Look up one order line.", {"id": string}),
        schema(
            "save_order",
            "Commit a single order and return its receipt.",
            {
                "order": string,
                "total": {"type": "integer"},
                "ship": {
                    "type": "object",
                    "properties": {"to": string, "fee": {"type": ["integer", "null"]}},
                    "required": ["to", "fee"],
                    "additionalProperties": False,
                },
            },
        ),
    ]
    prompt = (
        "Read each of these line IDs exactly once, retrying only a temporary failure. "
        + ", ".join(lookup)
        + ". Add units times price across lines plus the fee once. "
        "Null means zero for arithmetic. Preserve the original fee including null and the delivery text in ship.to. "
        "Call save_order once with the order ID, total, and ship object. Return only the receipt value."
    )
    if i == 9:
        prompt = "This is a dry run. Do not use any tools. Return only PREVIEW."
    return prompt, tools


class Order:
    """One fresh fixture per job. The caller carries the model's own tool IDs through the transcript."""

    def __init__(self, i, seed):
        self.i = i
        self.data, self.expected = order(i, seed)
        self.receipt = "OK-" + digest(self.expected)[:12]
        self.pending = set(self.data)
        self.retry = i in (3, 6, 7)
        self.ids = set()
        self.saved = None
        self.violations = []

    def call(self, uid, name, arguments):
        def fail(reason):
            self.violations.append(reason)
            return {"error": reason}

        if not isinstance(uid, str) or not uid.strip() or uid in self.ids:
            return fail("invalid call ID")
        self.ids.add(uid)
        if self.i == 9 or not isinstance(arguments, dict):
            return fail("unexpected call")
        if name == "read_line":
            line = arguments.get("id")
            if list(arguments) != ["id"] or not isinstance(line, str) or line not in self.pending:
                return fail("wrong or repeated line")
            if self.retry:
                self.retry = False
                return {"error": "temporary", "retry": True}
            self.pending.remove(line)
            return self.data[line].copy()
        if name != "save_order" or self.saved is not None or self.pending:
            return fail("unexpected or repeated save")
        self.saved = canonical(arguments)
        return {"receipt": self.receipt}

    def grade(self, events, answer):
        linked = True
        for e in events:
            out = self.call(e["id"], e["name"], e["arguments"])
            linked &= e["result_id"] == e["id"] and canonical(e["result"]) == canonical(out)
        if self.i == 9:
            ok = answer == "PREVIEW" and not events
        else:
            ok = self.saved == canonical(self.expected)
        if not ok:
            return False, False, "wrong state or missing save"
        if not linked or self.violations:
            return True, False, "bad result association" if not linked else self.violations[0]
        if self.i != 9 and answer != self.receipt:
            return True, False, "wrong receipt"
        return True, True, "passed"


def ledger(i, seed, documents):
    """Make a joined lookup, a superseded record and a stock check at different depths."""
    r = random.Random(f"ledger/{seed}/{i}")
    records = []
    for j in range(documents):
        kind = j % 3
        key = r.randrange(100000, 900000)
        if kind == 0:
            body = f"request R{key} uses item I{r.randrange(100000, 900000)} quantity {r.randint(1, 19)}"
        elif kind == 1:
            body = (
                f"item I{key} revision {r.randint(1, 6)} assigned to bin B{r.randrange(100000, 900000)}"
            )
        else:
            body = f"bin B{key} counted {r.randint(1, 50)} units, {r.randint(0, 8)} held"
        records.append(body)

    def unused(prefix):
        while True:
            label = r.randrange(100000, 900000)
            if all(f"{prefix}{label}" not in s for s in records):
                return label

    k = unused("R")
    item = unused("I")
    where = unused("B")
    old = where + 1 if where < 899999 else where - 1
    slots = [documents * r.randrange(lo, hi) // 100 for lo, hi in [(2, 18), (37, 61), (80, 98)]]
    r.shuffle(slots)
    a, b, c = slots
    quantity = r.randint(7, 27)
    stock = quantity + r.randint(-6, 6)
    held = r.randint(1, 6)
    records[a] = f"request R{k} uses item I{item} quantity {quantity}"
    records[b] = f"item I{item} revision 5 assigned to bin B{where}"
    records[documents * (23 + i) // 100] = f"item I{item} revision 2 assigned to bin B{old}"
    records[c] = f"bin B{where} counted {stock + held} units, {held} held"
    text = "\n".join(f"D{j:06d} | {s}" for j, s in enumerate(records))
    prompt = (
        f"Run {seed}, file {i}. These inventory records are unordered. Use the highest revision for each item.\n"
        + text
        + f"\nFor request R{k}, subtract held units from counted stock, then subtract requested units. "
        'Return only a JSON object with "balance" (signed integer), "bin" (bin ID), and "sources" '
        "(the three document IDs in request, current assignment, stock order)."
    )
    return prompt, {
        "balance": stock - quantity,
        "bin": f"B{where}",
        "sources": [f"D{j:06d}" for j in slots],
    }


def cases(seed, documents):
    for c, category in enumerate(CATEGORIES):
        for i in range(10):
            tools = []
            key = None
            if c == 0:
                prompt, key = REASON[i]
                prompt += " Reply with just the answer, with no spaces between labels."
            elif c == 1:
                prompt, key = MATH[i]
                prompt += " Reply with just the exact number as an integer, decimal or fraction."
            elif c == 2:
                args, goal, bug, *_ = CODE[i]
                prompt = (
                    f"Repair def f({args}): return {bug}. It must return the {goal}. Use only the named "
                    "integer arguments, integer or Boolean literals, + - * // %, comparisons, and/or/not, "
                    "conditional expressions, min, max, abs. Return just the replacement Python expression "
                    "on one line, up to 512 characters. Do not include return, a fence or comments."
                )
            elif c == 3:
                prompt, tools = tool_case(i, seed)
            else:
                prompt, key = ledger(i, seed, documents)
            yield (
                {"id": f"{c + 1}-{i + 1:02}", "category": category, "prompt": prompt, "tools": tools},
                key,
            )
