import ast
import os
import hashlib
import json

ROOT = os.path.abspath('.')

def is_ignored_path(path):
    # Ignore virtual environment and cache directories
    parts = path.split(os.sep)
    return any(part.startswith('.') or part == '__pycache__' or part == '.venv' for part in parts)

def get_python_files():
    py_files = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        # Skip ignored directories
        dirnames[:] = [d for d in dirnames if not is_ignored_path(os.path.join(dirpath, d))]
        for f in filenames:
            if f.endswith('.py'):
                full = os.path.join(dirpath, f)
                if not is_ignored_path(full):
                    py_files.append(full)
    return py_files

def read_file(path):
    with open(path, 'r', encoding='utf-8') as fp:
        return fp.read()

class ImportCollector(ast.NodeVisitor):
    def __init__(self):
        self.imports = []  # list of (node, module, name, alias, lineno)
        self.used_names = set()
        self.current_file = None

    def visit_Import(self, node):
        for alias in node.names:
            name = alias.asname if alias.asname else alias.name
            self.imports.append((node, None, alias.name, name, node.lineno))
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        module = node.module
        for alias in node.names:
            name = alias.asname if alias.asname else alias.name
            self.imports.append((node, module, alias.name, name, node.lineno))
        self.generic_visit(node)

    def visit_Name(self, node):
        self.used_names.add(node.id)
        self.generic_visit(node)

    def visit_Attribute(self, node):
        # Capture attribute base name (e.g., os.path -> Name 'os')
        if isinstance(node.value, ast.Name):
            self.used_names.add(node.value.id)
        self.generic_visit(node)


def collect_unused_imports(file_path, source, collector):
    unused = []
    for node, module, orig_name, alias, lineno in collector.imports:
        # If alias (the name used in code) never appears, it's unused
        if alias not in collector.used_names:
            import_stmt = source.splitlines()[lineno-1].strip()
            unused.append({
                "file": file_path,
                "line": lineno,
                "import": import_stmt
            })
    return unused

def module_name_from_path(path):
    rel = os.path.relpath(path, ROOT)
    if rel.endswith('.py'):
        rel = rel[:-3]
    parts = rel.split(os.sep)
    # Drop "__init__" if present
    if parts[-1] == '__init__':
        parts = parts[:-1]
    return '.'.join(parts)

def is_entry_point(source):
    return "if __name__ == '__main__'" in source or "if __name__ == \"__main__\"" in source

def find_duplicate_functions(file_path, source):
    duplicates = []
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            # Extract source lines for the function body
            if hasattr(node, 'end_lineno'):
                lines = source.splitlines()[node.lineno-1:node.end_lineno]
            else:
                # Fallback: take from definition line to next blank line (approx)
                lines = source.splitlines()[node.lineno-1:]
                # stop at first top-level line with no indent
                for i, line in enumerate(lines[1:], start=1):
                    if not line.startswith('    '):
                        lines = lines[:i]
                        break
            func_src = '\n'.join(lines).strip()
            func_hash = hashlib.sha256(func_src.encode('utf-8')).hexdigest()
            duplicates.append((func_hash, file_path, node.lineno, node.name, func_src))
    return duplicates

def main():
    py_files = get_python_files()
    all_unused_imports = []
    module_usage = {module_name_from_path(p): p for p in py_files}
    imported_modules = set()
    duplicate_candidates = {}
    for f in py_files:
        src = read_file(f)
        collector = ImportCollector()
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        collector.visit(tree)
        # Record imports of whole modules (Import) and from imports (ImportFrom)
        for node, module, orig_name, alias, lineno in collector.imports:
            if module:
                # from X import Y – consider X as imported module
                imported_modules.add(module)
            else:
                # import X – alias is the top-level module name
                # alias may be like 'app.core.config' – take first part
                top = alias.split('.')[0]
                imported_modules.add(top)
        # Unused imports within file
        all_unused_imports.extend(collect_unused_imports(f, src, collector))
        # Duplicate functions
        for func_hash, file_path, lineno, func_name, func_src in find_duplicate_functions(f, src):
            duplicate_candidates.setdefault(func_hash, []).append({
                "file": file_path,
                "line": lineno,
                "name": func_name,
                "source": func_src
            })
    # Identify modules that are never imported elsewhere (excluding entry points)
    unused_modules = []
    for mod_name, path in module_usage.items():
        if mod_name == 'app.main':
            continue  # entry point
        if is_entry_point(read_file(path)):
            continue
        if mod_name not in imported_modules:
            unused_modules.append({"module": mod_name, "file": path})
    # Gather duplicate function groups (size >1)
    duplicate_functions = [group for group in duplicate_candidates.values() if len(group) > 1]
    report = {
        "unused_imports": all_unused_imports,
        "unused_modules": unused_modules,
        "duplicate_functions": duplicate_functions
    }
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
