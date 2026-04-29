#!/usr/bin/env python3
import os
from PyPDF2 import PdfReader


def verify_split_files(split_dir, expected_count=20):
    if not os.path.exists(split_dir):
        print(f"Error: Directory '{split_dir}' does not exist.")
        return False
    
    pdf_files = sorted([f for f in os.listdir(split_dir) if f.endswith('.pdf')])
    actual_count = len(pdf_files)
    
    print(f"Split directory: {split_dir}")
    print(f"Expected files: {expected_count}")
    print(f"Actual files: {actual_count}")
    
    if actual_count != expected_count:
        print(f"WARNING: File count mismatch! Expected {expected_count}, got {actual_count}")
        return False
    
    print("\nVerifying each file content:")
    all_correct = True
    
    for i, filename in enumerate(pdf_files, 1):
        filepath = os.path.join(split_dir, filename)
        reader = PdfReader(filepath)
        pages = len(reader.pages)
        
        if pages != 1:
            print(f"ERROR: {filename} has {pages} pages (expected 1)")
            all_correct = False
            continue
        
        text = reader.pages[0].extract_text()
        expected_page_num = i
        
        if f"Page {expected_page_num}" in text and f"This is page {expected_page_num} of 20" in text:
            print(f"✓ {filename}: Correct (Page {expected_page_num})")
        else:
            print(f"✗ {filename}: Content mismatch! Expected Page {expected_page_num}")
            print(f"  Content: {text[:100]}...")
            all_correct = False
    
    return all_correct


if __name__ == '__main__':
    print("=" * 60)
    print("Verifying split PDF files")
    print("=" * 60)
    
    result = verify_split_files('split_pages', expected_count=20)
    
    print("\n" + "=" * 60)
    if result:
        print("✓ All split files verified successfully!")
    else:
        print("✗ Some verification errors found!")
    print("=" * 60)
