from pathlib import Path
from docx import Document as DocxDocument
import fitz
from .models import Document, FileMetadata


TEXT_EXTENSIONS = {
    ".txt",
    ".md",
    ".py",
    ".cpp",
    ".c",
    ".h",
    ".hpp",
    ".java",
    ".js",
    ".ts",
    ".json",
}

def build_document(metadata: FileMetadata) -> Document:
    text = extract_text(metadata.path)

    return Document(
        metadata=metadata,
        text=text
    )

def extract_pdf(path: Path) -> str:
    text_parts = []

    with fitz.open(path) as pdf:
        for page in pdf:
            text_parts.append(page.get_text())

    return "\n".join(text_parts)

def extract_docx(path: Path) -> str:
    document = DocxDocument(path)

    paragraphs = [
        paragraph.text
        for paragraph in document.paragraphs
    ]

    return "\n".join(paragraphs)

def extract_text(path: Path) -> str:
    extension = path.suffix.lower()

    if extension in {
        ".txt", ".md", ".py", ".cpp", ".c",
        ".h", ".hpp", ".java", ".js", ".ts", ".json"
    }:
        return path.read_text(
            encoding="utf-8",
            errors="ignore"
        )

    if extension == ".pdf":
        return extract_pdf(path)

    if extension == ".docx":
        return extract_docx(path)

    raise ValueError(f"Unsupported file type: {extension}")