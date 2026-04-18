from pathlib import Path
from datetime import datetime

def read_file(filepath: str) -> dict:
    """Read PDF, TXT, or DOCX files and return structured content."""
    path = Path(filepath)

    if not path.exists():
        return {"success": False, "error": f"File not found: {filepath}"}

    ext = path.suffix.lower()
    content = ""

    try:
        if ext == ".txt":
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()

        elif ext == ".pdf":
            import pdfplumber
            with pdfplumber.open(path) as pdf:
                content = "\n".join(
                    page.extract_text() or "" for page in pdf.pages
                )

        elif ext == ".docx":
            from docx import Document
            doc = Document(path)
            content = "\n".join(p.text for p in doc.paragraphs)

        else:
            return {"success": False, "error": f"Unsupported file type: {ext}"}

        stat = path.stat()
        return {
            "success": True,
            "filepath": str(path),
            "filename": path.name,
            "extension": ext,
            "content": content,
            "metadata": {
                "size_bytes": stat.st_size,
                "modified_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            },
        }

    except Exception as e:
        return {"success": False, "error": str(e)}

def list_files(directory: str, extension: str = None) -> list:
    """List files in a directory, optionally filtered by extension."""
    path = Path(directory)

    if not path.exists():
        return [{"success": False, "error": f"Directory not found: {directory}"}]

    results = []
    for f in path.iterdir():
        if not f.is_file():
            continue
        if extension and f.suffix.lower() != f".{extension.lstrip('.')}":
            continue

        stat = f.stat()
        results.append({
            "filename": f.name,
            "filepath": str(f),
            "extension": f.suffix.lower(),
            "size_bytes": stat.st_size,
            "modified_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
        })

    return results

def write_file(filepath: str, content: str) -> dict:
    """Write content to a file, creating directories if needed."""
    path = Path(filepath)

    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

        return {
            "success": True,
            "filepath": str(path),
            "bytes_written": len(content.encode("utf-8")),
        }

    except Exception as e:
        return {"success": False, "error": str(e)}

def search_in_file(filepath: str, keyword: str) -> dict:
    """Search for a keyword in file content (case-insensitive), return matches with context."""
    read_result = read_file(filepath)

    if not read_result["success"]:
        return read_result

    content = read_result["content"]
    lines = content.splitlines()
    keyword_lower = keyword.lower()
    matches = []

    for i, line in enumerate(lines):
        if keyword_lower in line.lower():
            context_start = max(0, i - 1)
            context_end = min(len(lines), i + 2)
            matches.append({
                "line_number": i + 1,
                "line": line.strip(),
                "context": "\n".join(lines[context_start:context_end]),
            })

    return {
        "success": True,
        "filepath": filepath,
        "keyword": keyword,
        "match_count": len(matches),
        "matches": matches,
    }
