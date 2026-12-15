"""Collect lexical bindings first, then resolve direct calls within the input tree."""

import ast
from collections import defaultdict


def behavior(node):
    """Count control-flow sites in this body, excluding nested definitions."""
    counts = [0, 0, 0, 0]
    pending = list(node.body)
    while pending:
        part = pending.pop()
        if isinstance(part, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            continue
        counts[0] += isinstance(part, (ast.If, ast.IfExp, ast.While, ast.For, ast.AsyncFor, ast.Match))
        counts[1] += isinstance(part, (ast.Return, ast.Yield, ast.YieldFrom))
        counts[2] += isinstance(part, ast.Raise)
        counts[3] += isinstance(part, ast.Await)
        pending.extend(ast.iter_child_nodes(part))
    args = node.args
    params = [a.arg for a in (*args.posonlyargs, *args.args, args.vararg, *args.kwonlyargs, args.kwarg) if a]
    return [", ".join(params), *counts]


class Index(ast.NodeVisitor):
    def __init__(self, graph):
        self.graph = graph
        self.bindings = defaultdict(dict)
        self.parents = {}
        self.calls = []
        self.definitions = defaultdict(list)
        self.scope = None

    def bind(self, name, target=None):
        names = self.bindings[self.scope]
        if name in names and names[name] != target:
            target = None
        names[name] = target

    def module(self, path, text):
        try:
            tree = ast.parse(text)
        except (SyntaxError, ValueError, RecursionError) as error:
            self.graph["skipped"].append([path, type(error).__name__, getattr(error, "lineno", None)])
            return
        parts = path[:-3].split("/")
        self.package = parts[:-1]
        if parts[-1] == "__init__" and len(parts) > 1:
            parts.pop()
        self.name = ".".join(parts)
        self.path = path
        self.scope = tree
        self.owner = None
        self.parents[tree] = None
        self.graph["parsed"].append(path)
        self.visit(tree)

    def define(self, node):
        qualified = self.name + "." + node.name
        self.bind(node.name, qualified)
        self.definitions[qualified].append((self.path, node.lineno))
        kind = "class" if isinstance(node, ast.ClassDef) else "function"
        if kind == "function" and isinstance(self.scope, ast.ClassDef):
            kind = "method"
        self.graph["symbols"].append([qualified, kind, self.path, node.lineno])
        if kind != "class":
            self.graph["behavior"].append([qualified, *behavior(node)])
        previous = self.scope, self.name, self.owner
        self.parents[node] = self.parents[self.scope] if isinstance(self.scope, ast.ClassDef) else self.scope
        self.scope, self.name, self.owner = node, qualified, qualified
        if kind != "class":
            args = node.args
            positional = args.posonlyargs + args.args
            for arg in [*positional, *args.kwonlyargs, args.vararg, args.kwarg]:
                if arg:
                    self.bind(arg.arg)
            if kind == "method" and positional and positional[0].arg in ("self", "cls"):
                self.bindings[node][positional[0].arg] = previous[1]
        for child in node.body:
            self.visit(child)
        self.scope, self.name, self.owner = previous

    visit_ClassDef = visit_FunctionDef = visit_AsyncFunctionDef = define

    def visit_Import(self, node):
        for alias in node.names:
            base = alias.name.split(".")[0]
            self.bind(alias.asname or base, alias.name if alias.asname else base)
            self.graph["imports"].append([self.path, node.lineno, alias.name])

    def visit_ImportFrom(self, node):
        parts = []
        if node.level:
            if node.level > len(self.package) + 1:
                return
            parts = self.package[:len(self.package) + 1 - node.level]
        if node.module:
            parts.append(node.module)
        for alias in node.names:
            target = ".".join([*parts, alias.name])
            self.graph["imports"].append([self.path, node.lineno, target])
            self.bind(alias.asname or alias.name, target)

    def visit_Name(self, node):
        if isinstance(node.ctx, (ast.Store, ast.Del)):
            self.bind(node.id)

    def visit_Lambda(self, node):
        # Anonymous bindings are deliberately outside this named graph.
        pass

    def visit_Call(self, node):
        obj = node.func
        suffix = []
        while isinstance(obj, ast.Attribute):
            suffix.append(obj.attr)
            obj = obj.value
        if isinstance(obj, ast.Name):
            self.calls.append((self.scope, self.owner or self.name + ".<module>",
                               obj.id, list(reversed(suffix)), self.path, node.lineno))
        else:
            self.graph["unresolved"] += 1
        self.generic_visit(node)

    def resolve(self):
        for scope, caller, root, suffix, path, line in self.calls:
            while scope is not None and root not in self.bindings[scope]:
                scope = self.parents[scope]
            target = self.bindings[scope].get(root) if scope is not None else None
            if target:
                target = ".".join([target, *suffix])
            if target and len(self.definitions.get(target, ())) == 1:
                self.graph["calls"].append([caller, target, path, line])
            else:
                self.graph["unresolved"] += 1
