
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader
from docx import Document as WordDocument
from pptx import Presentation

from .models import DocumentChunk


import os

from django.conf import settings
from dotenv import load_dotenv
from google import genai


from pgvector.django import CosineDistance



def extract_pdf_text(file_bytes):
    """Extract text from a PDF file."""

    reader = PdfReader(BytesIO(file_bytes))

    extracted_pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""

        if page_text.strip():
            extracted_pages.append(
                f"--- Page {page_number} ---\n{page_text}"
            )

    return "\n\n".join(extracted_pages).strip()


def extract_docx_text(file_bytes):
    """Extract text from a Word document."""

    document = WordDocument(BytesIO(file_bytes))

    extracted_parts = []

    # Extract paragraphs.
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()

        if text:
            extracted_parts.append(text)

    # Extract tables.
    for table in document.tables:
        for row in table.rows:
            cells = [
                cell.text.strip()
                for cell in row.cells
                if cell.text.strip()
            ]

            if cells:
                extracted_parts.append(" | ".join(cells))

    return "\n\n".join(extracted_parts).strip()


def extract_pptx_text(file_bytes):
    """Extract text from a PowerPoint presentation."""

    presentation = Presentation(BytesIO(file_bytes))

    extracted_slides = []

    for slide_number, slide in enumerate(
        presentation.slides, start=1
    ):
        slide_parts = []

        for shape in slide.shapes:

            if shape.has_text_frame:
                text = shape.text.strip()

                if text:
                    slide_parts.append(text)

            if shape.has_table:
                for row in shape.table.rows:
                    cells = [
                        cell.text.strip()
                        for cell in row.cells
                        if cell.text.strip()
                    ]

                    if cells:
                        slide_parts.append(" | ".join(cells))

        if slide_parts:
            extracted_slides.append(
                f"--- Slide {slide_number} ---\n"
                + "\n".join(slide_parts)
            )

    return "\n\n".join(extracted_slides).strip()


def extract_document_text(document):
    """
    Read an uploaded knowledge-base document
    and extract its text according to its file type.
    """

    with document.file.open("rb") as uploaded_file:
        file_bytes = uploaded_file.read()

    file_type = Path(document.original_filename).suffix.lower()

    if file_type == ".pdf":
        extracted_text = extract_pdf_text(file_bytes)

    elif file_type == ".docx":
        extracted_text = extract_docx_text(file_bytes)

    elif file_type == ".pptx":
        extracted_text = extract_pptx_text(file_bytes)

    else:
        raise ValueError("Unsupported document format.")

    if not extracted_text:
        raise ValueError(
            "No readable text was found in this document. "
            "It may be empty, image-based, or scanned."
        )

    return extracted_text

def chunk_text(text, chunk_size=1000, overlap=150):
    """
    Split extracted document text into smaller chunks.

    chunk_size: Maximum approximate characters per chunk.
    overlap: Number of characters shared between chunks.
    """

    if not text or not text.strip():
        return []

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "overlap must be non-negative and smaller than chunk_size."
        )

    paragraphs = [
        paragraph.strip()
        for paragraph in text.split("\n")
        if paragraph.strip()
    ]

    chunks = []
    current_chunk = ""

    def save_chunk(value):
        value = value.strip()
        if value:
            chunks.append(value)

    for paragraph in paragraphs:

        # Split exceptionally long paragraphs.
        if len(paragraph) > chunk_size:

            if current_chunk:
                save_chunk(current_chunk)
                current_chunk = ""

            start = 0

            while start < len(paragraph):
                end = min(start + chunk_size, len(paragraph))
                save_chunk(paragraph[start:end])

                if end == len(paragraph):
                    break

                start = end - overlap

            continue

        candidate = (
            f"{current_chunk}\n{paragraph}"
            if current_chunk
            else paragraph
        )

        if len(candidate) <= chunk_size:
            current_chunk = candidate

        else:
            save_chunk(current_chunk)

            # Preserve some context between chunks.
            if overlap:
                current_chunk = current_chunk[-overlap:]
            else:
                current_chunk = ""

            if current_chunk:
                current_chunk += "\n"

            current_chunk += paragraph

    save_chunk(current_chunk)

    return chunks



def save_document_chunks(document, chunk_size=1000, overlap=150):
    """
    Split an extracted document into chunks
    and save them in the database.
    """

    if not document.extracted_text.strip():
        raise ValueError(
            "Extract document text before creating chunks."
        )

    # Remove old chunks when reprocessing a document.
    DocumentChunk.objects.filter(
        document=document
    ).delete()

    extracted_text = document.extracted_text

    # Preserve page and slide sections.
    import re

    sections = re.split(
        r"(?=--- (?:Page|Slide) \d+ ---)",
        extracted_text
    )

    chunk_index = 0

    for section in sections:

        section = section.strip()

        if not section:
            continue

        page_match = re.search(
            r"--- Page (\d+) ---",
            section
        )

        slide_match = re.search(
            r"--- Slide (\d+) ---",
            section
        )

        page_number = (
            int(page_match.group(1))
            if page_match else None
        )

        slide_number = (
            int(slide_match.group(1))
            if slide_match else None
        )

        # Remove the page/slide heading from chunk content.
        clean_text = re.sub(
            r"^--- (?:Page|Slide) \d+ ---\s*",
            "",
            section
        ).strip()

        section_chunks = chunk_text(
            clean_text,
            chunk_size=chunk_size,
            overlap=overlap
        )

        for content in section_chunks:

            DocumentChunk.objects.create(
                document=document,
                chunk_index=chunk_index,
                content=content,
                page_number=page_number,
                slide_number=slide_number,
                metadata={
                    "file_type": document.file_type,
                    "original_filename": document.original_filename,
                },
            )

            chunk_index += 1

    return chunk_index


load_dotenv(settings.BASE_DIR / ".env")


def get_embedding_client():
    """
    Create a Gemini client for text embeddings.
    """

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing from the backend .env file."
        )

    return genai.Client(api_key=api_key)


def generate_embedding(text):
    """
    Generate a 768-dimensional embedding using Gemini.
    """

    if not text or not text.strip():
        raise ValueError(
            "Text cannot be empty."
        )

    client = get_embedding_client()

    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text,
        config={
            "output_dimensionality": 768,
        },
    )

    embedding = response.embeddings[0].values

    if len(embedding) != 768:
        raise ValueError(
            f"Expected 768 dimensions, received {len(embedding)}."
        )

    return embedding


def save_chunk_embedding(chunk):
    """
    Generate and save a Gemini embedding
    for one DocumentChunk in PostgreSQL.
    """

    if not chunk.content.strip():
        raise ValueError("Chunk content cannot be empty.")

    embedding = generate_embedding(chunk.content)

    chunk.embedding = embedding

    chunk.save(
        update_fields=["embedding"]
    )

    return chunk


def generate_document_embeddings(document_id, batch_size=10):
    """
    Generate and save embeddings for all chunks
    belonging to a document.

    Processes a limited number at a time so that
    progress is saved if an API request fails.
    """

    from apps.knowledge_base.models import Document, DocumentChunk

    if batch_size < 1:
        raise ValueError("Batch size must be at least 1.")

    document = Document.objects.get(id=document_id)

    pending_chunks = DocumentChunk.objects.filter(
        document=document,
        embedding__isnull=True,
    ).order_by("chunk_index")

    total_pending = pending_chunks.count()
    processed = 0
    failed = 0

    print("Document:", document.title)
    print("Pending chunks:", total_pending)

    for start in range(0, total_pending, batch_size):

        batch = list(
            pending_chunks[start:start + batch_size]
        )

        print(
            f"\nProcessing batch "
            f"{start // batch_size + 1}..."
        )

        for chunk in batch:

            try:
                save_chunk_embedding(chunk)
                processed += 1

                print(
                    f"Saved chunk {chunk.chunk_index}"
                )

            except Exception as error:
                failed += 1

                print(
                    f"Failed chunk {chunk.chunk_index}: {error}"
                )

        print(
            f"Progress: {processed} successful, "
            f"{failed} failed"
        )

    remaining = DocumentChunk.objects.filter(
        document=document,
        embedding__isnull=True,
    ).count()

    return {
        "total_pending_at_start": total_pending,
        "processed": processed,
        "failed": failed,
        "remaining": remaining,
    }




def generate_query_embedding(query):
    """
    Generate an embedding for a user's search query.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    client = get_embedding_client()

    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=query,
        config={
            "output_dimensionality": 768,
            "task_type": "RETRIEVAL_QUERY",
        },
    )

    embedding = response.embeddings[0].values

    if len(embedding) != 768:
        raise ValueError(
            "Query embedding must contain 768 dimensions."
        )

    return embedding




def semantic_search(query, user=None, limit=5, document_id=None):
    """
    Find relevant document chunks using PostgreSQL cosine distance.

    Supports:
    1. Searching all documents belonging to a student.
    2. Searching one specifically selected document.
    """

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if limit < 1 or limit > 20:
        raise ValueError("Limit must be between 1 and 20.")

    if document_id is not None and user is None:
        raise ValueError(
            "An authenticated user is required for document-specific search."
        )

    results = DocumentChunk.objects.filter(
        embedding__isnull=False
    )

    # Restrict search to the authenticated user's documents.
    if user is not None:
        results = results.filter(
            document__uploaded_by=user
        )

    # Optionally restrict search to one selected document.
    if document_id is not None:
        results = results.filter(
            document_id=document_id
        )

    query_embedding = generate_query_embedding(query)

    results = results.annotate(
        distance=CosineDistance(
            "embedding",
            query_embedding
        )
    ).order_by("distance")[:limit]

    return results
