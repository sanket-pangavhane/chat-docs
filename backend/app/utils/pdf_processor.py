from typing import List
from PyPDF2 import PdfReader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document


class PDFProcessingError(Exception):
    """Custom exception for PDF processing errors"""
    pass


class PDFProcessor:
    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        from ..core.config import settings
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
        )

    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file"""
        try:
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            raise PDFProcessingError(f"Error extracting text: {str(e)}")

    def split_text_into_chunks(self, text: str,
                               metadata: dict = None) -> List[Document]:
        """Split text into chunks using LangChain text splitter"""
        if metadata is None:
            metadata = {}

        documents = [Document(page_content=text, metadata=metadata)]
        chunks = self.text_splitter.split_documents(documents)
        return chunks

    def process_pdf(self, file_path: str,
                    metadata: dict = None) -> List[Document]:
        """Process PDF file and return chunks"""
        # Extract text
        text = self.extract_text_from_pdf(file_path)

        # Add file metadata
        if metadata is None:
            metadata = {}
        metadata.update({
            "source": file_path,
            "file_type": "pdf"
        })

        # Split into chunks
        chunks = self.split_text_into_chunks(text, metadata)
        return chunks
