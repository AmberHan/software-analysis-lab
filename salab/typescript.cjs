// Only the explicitly supplied compiler runs. The host reads virtual sources from stdin.
const ts = require(process.argv[2]);
const files = JSON.parse(require("node:fs").readFileSync(0, "utf8"));
const sources = new Map(files.map(([name, text]) => [
    "/" + name, ts.createSourceFile("/" + name, text, ts.ScriptTarget.Latest, true)
]));
const host = {
    getSourceFile: name => sources.get(name),
    fileExists: name => sources.has(name),
    readFile: name => sources.get(name)?.text,
    getDefaultLibFileName: () => "/lib.d.ts",
    getCurrentDirectory: () => "/",
    getCanonicalFileName: name => name,
    useCaseSensitiveFileNames: () => true,
    getNewLine: () => "\n",
    writeFile: () => { throw Error("Read only"); }
};
const program = ts.createProgram([...sources.keys()], {
    noEmit: true, noLib: true, allowJs: true, checkJs: true, types: [],
    moduleResolution: ts.ModuleResolutionKind.Node10, jsx: ts.JsxEmit.Preserve
}, host);
const checker = program.getTypeChecker();
const graph = {symbols: [], calls: [], imports: [], behavior: [], parsed: [], skipped: [], unresolved: 0};
function behavior(fn) {
    const args = fn.parameters.map(p => ts.isIdentifier(p.name) ? p.name.text : "…");
    const counts = [0, ts.isBlock(fn.body) ? 0 : 1, 0, 0];
    function walk(n) {
        if (ts.isFunctionLike(n) || ts.isClassLike(n)) return;
        if (ts.isIfStatement(n) || ts.isConditionalExpression(n) || ts.isSwitchStatement(n)
            || ts.isIterationStatement(n, false)) counts[0]++;
        if (ts.isReturnStatement(n) || ts.isYieldExpression(n)) counts[1]++;
        if (ts.isThrowStatement(n)) counts[2]++;
        if (ts.isAwaitExpression(n)) counts[3]++;
        ts.forEachChild(n, walk);
    }
    walk(fn.body);
    return [args.join(", "), ...counts];
}
const symbols = new Map();
const pending = [];
for (const file of program.getSourceFiles()) {
    const path = file.fileName.slice(1);
    const line = node => file.getLineAndCharacterOfPosition(node.getStart(file)).line + 1;
    const errors = program.getSyntacticDiagnostics(file);
    if (errors.length) {
        graph.skipped.push([path, "TS" + errors[0].code,
            file.getLineAndCharacterOfPosition(errors[0].start ?? 0).line + 1]);
        continue;
    }
    graph.parsed.push(path);
    function visit(node, owner) {
        let name = node.name;
        let kind;
        if (ts.isClassDeclaration(node)) kind = "class";
        if (ts.isFunctionDeclaration(node)) kind = "function";
        if (ts.isMethodDeclaration(node)) kind = "method";
        if (ts.isArrowFunction(node) || ts.isFunctionExpression(node)) {
            kind = "function";
            name = node.parent.name || name;
        }
        if (kind && name && ts.isIdentifier(name) && (kind === "class" || node.body)) {
            owner = (owner || path) + "." + name.text;
            graph.symbols.push([owner, kind, path, line(node)]);
            if (kind !== "class") graph.behavior.push([owner, ...behavior(node)]);
            symbols.set(node, owner);
            if (name.parent !== node) symbols.set(name.parent, owner);
        }
        if (ts.isImportDeclaration(node)) {
            graph.imports.push([path, line(node), node.moduleSpecifier.text]);
        }
        if (ts.isCallExpression(node) || ts.isNewExpression(node)) {
            let sym = checker.getSymbolAtLocation(node.expression);
            if (sym && (sym.flags & ts.SymbolFlags.Alias)) sym = checker.getAliasedSymbol(sym);
            pending.push([owner || path + ".<module>", sym, path, line(node)]);
        }
        ts.forEachChild(node, child => visit(child, owner));
    }
    visit(file, null);
}
for (const [caller, sym, path, line] of pending) {
    const targets = (sym?.declarations || []).map(d => symbols.get(d)).filter(Boolean);
    if (targets.length === 1) graph.calls.push([caller, targets[0], path, line]);
    else graph.unresolved++;
}
process.stdout.write(JSON.stringify(graph));
