#!/usr/bin/env python3
from PyPDF2 import PdfReader


def verify_pdf_pages(pdf_path, expected_pages=None):
    reader = PdfReader(pdf_path)
    total_pages = len(reader.pages)
    
    print(f"PDF: {pdf_path}")
    print(f"Total pages: {total_pages}")
    
    if expected_pages is not None and total_pages != expected_pages:
        print(f"WARNING: Expected {expected_pages} pages, but got {total_pages}!")
        return False
    
    print("\nPage contents (text extracted):")
    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        print(f"\n--- Page {i + 1} ---")
        print(text)
    
    return True


if __name__ == '__main__':
    print("=" * 60)
    print("Verifying extracted_pages.pdf (should have 4 pages: 3, 5, 6, 7)")
    print("=" * 60)
    verify_pdf_pages('extracted_pages.pdf', expected_pages=4)
    
    print("\n" + "=" * 60)
    print("Verifying original test_document.pdf (should have 20 pages)")
    print("=" * 60)
    verify_pdf_pages('test_document.pdf', expected_pages=20)
