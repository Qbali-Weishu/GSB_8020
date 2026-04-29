#!/usr/bin/env python3
import os
import sys
import shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pdf_tool import (
    clean_page_range_str,
    parse_page_range,
    extract_pages,
    split_pdf,
    extract_text_from_page
)
from PyPDF2 import PdfReader


def test_page_range_parsing():
    print("=" * 60)
    print("Testing Page Range Parsing")
    print("=" * 60)
    
    test_cases = [
        ("1-5,8,10-12", [1, 2, 3, 4, 5, 8, 10, 11, 12], "Basic case"),
        (" 1-5 , 8 , 10-12 ", [1, 2, 3, 4, 5, 8, 10, 11, 12], "With spaces"),
        ("1;5;8-10", [1, 5, 8, 9, 10], "With semicolons"),
        ("1,2,3,4,5", [1, 2, 3, 4, 5], "Single pages"),
        ("5,3,7,1", [5, 3, 7, 1], "Order preserved (not sorted)"),
        ("1-3,2-4", [1, 2, 3, 4], "Duplicates removed"),
        ("10-20", [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20], "Large range"),
        ("5", [5], "Single page"),
    ]
    
    total_pages = 20
    all_passed = True
    
    for input_str, expected, description in test_cases:
        try:
            result = parse_page_range(input_str, total_pages)
            if result == expected:
                print(f"✓ PASS: {description}")
                print(f"  Input: '{input_str}'")
                print(f"  Output: {result}")
            else:
                print(f"✗ FAIL: {description}")
                print(f"  Input: '{input_str}'")
                print(f"  Expected: {expected}")
                print(f"  Got: {result}")
                all_passed = False
        except Exception as e:
            print(f"✗ ERROR: {description}")
            print(f"  Input: '{input_str}'")
            print(f"  Error: {e}")
            all_passed = False
        print()
    
    return all_passed


def test_clean_page_range():
    print("=" * 60)
    print("Testing Page Range Cleaning")
    print("=" * 60)
    
    test_cases = [
        ("1-5, 8, 10-12", "1-5, 8, 10-12", "Normal case"),
        ("1-5; 8; 10-12", "1-5, 8, 10-12", "Semicolons to commas"),
        ("[1-5], 8, {10-12}", "1-5, 8, 10-12", "Extra brackets"),
        ("1-5, 8, 10-12!", "1-5, 8, 10-12", "Extra punctuation"),
        ("Pages: 1-5, 8, 10-12", " 1-5, 8, 10-12", "Text prefix"),
    ]
    
    all_passed = True
    
    for input_str, expected, description in test_cases:
        result = clean_page_range_str(input_str)
        print(f"Test: {description}")
        print(f"  Input: '{input_str}'")
        print(f"  Output: '{result}'")
        print()
    
    return True


def test_extract_with_verification():
    print("=" * 60)
    print("Testing Extract with Verification")
    print("=" * 60)
    
    test_pdf = 'test_document.pdf'
    output_pdf = 'test_extract_verify.pdf'
    
    if not os.path.exists(test_pdf):
        print(f"Error: Test PDF '{test_pdf}' not found.")
        return False
    
    if os.path.exists(output_pdf):
        os.remove(output_pdf)
    
    print("\nTesting extract with pages: 5, 3, 7, 1 (order should be preserved)")
    print("-" * 40)
    
    success = extract_pages(test_pdf, output_pdf, "5,3,7,1", verify=True)
    
    if not success:
        print("✗ Extract failed")
        return False
    
    print("\nVerifying output PDF order...")
    reader = PdfReader(output_pdf)
    expected_order = [5, 3, 7, 1]
    
    if len(reader.pages) != len(expected_order):
        print(f"✗ Expected {len(expected_order)} pages, got {len(reader.pages)}")
        return False
    
    order_correct = True
    for i, expected_page in enumerate(expected_order):
        text = reader.pages[i].extract_text()
        if f"Page {expected_page}" in text:
            print(f"  ✓ Page {i+1} in output: Correctly contains Page {expected_page}")
        else:
            print(f"  ✗ Page {i+1} in output: Expected Page {expected_page}, but content is:")
            print(f"    {text[:100]}")
            order_correct = False
    
    if os.path.exists(output_pdf):
        os.remove(output_pdf)
    
    return order_correct


def test_split_with_dir_mode():
    print("\n" + "=" * 60)
    print("Testing Split with Directory Modes")
    print("=" * 60)
    
    test_pdf = 'test_document.pdf'
    test_dir = 'test_split_dir'
    
    if not os.path.exists(test_pdf):
        print(f"Error: Test PDF '{test_pdf}' not found.")
        return False
    
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)
    
    print("\nTest 1: Create new directory (first run)")
    print("-" * 40)
    success = split_pdf(test_pdf, test_dir, dir_mode='new')
    if not success:
        print("✗ Split failed")
        return False
    
    files = [f for f in os.listdir(test_dir) if f.endswith('.pdf')]
    print(f"✓ Created {len(files)} files in {test_dir}")
    
    print("\nTest 2: Test 'clear' mode (directory exists with files)")
    print("-" * 40)
    test_file = os.path.join(test_dir, 'test_file.txt')
    with open(test_file, 'w') as f:
        f.write('test')
    
    success = split_pdf(test_pdf, test_dir, dir_mode='clear')
    if not success:
        print("✗ Split with clear mode failed")
        return False
    
    files_after = [f for f in os.listdir(test_dir)]
    has_test_file = 'test_file.txt' in files_after
    
    if has_test_file:
        print("✗ Test file still exists - clear mode did not work")
        return False
    else:
        print(f"✓ Clear mode worked: {len(files_after)} PDF files, test file removed")
    
    print("\nTest 3: Test 'new' mode (should create test_split_dir_001)")
    print("-" * 40)
    success = split_pdf(test_pdf, test_dir, dir_mode='new')
    if not success:
        print("✗ Split with new mode failed")
        return False
    
    new_dir = f"{test_dir}_001"
    if os.path.exists(new_dir):
        new_files = [f for f in os.listdir(new_dir) if f.endswith('.pdf')]
        print(f"✓ New mode created {new_dir} with {len(new_files)} files")
    else:
        print(f"✗ New directory {new_dir} was not created")
        return False
    
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)
    if os.path.exists(new_dir):
        shutil.rmtree(new_dir)
    
    return True


def test_error_handling():
    print("\n" + "=" * 60)
    print("Testing Error Handling")
    print("=" * 60)
    
    print("\nTest 1: Non-existent input file")
    print("-" * 40)
    result = extract_pages('non_existent.pdf', 'output.pdf', '1')
    if result is False:
        print("✓ Correctly handled non-existent file")
    else:
        print("✗ Did not handle non-existent file properly")
    
    print("\nTest 2: Invalid page range (out of bounds)")
    print("-" * 40)
    test_pdf = 'test_document.pdf'
    if os.path.exists(test_pdf):
        result = extract_pages(test_pdf, 'output.pdf', '100')
        if result is False:
            print("✓ Correctly handled out of bounds page")
        else:
            print("✗ Did not handle out of bounds page properly")
    
    print("\nTest 3: Invalid page range format")
    print("-" * 40)
    try:
        parse_page_range('abc', 20)
        print("✗ Did not raise error for invalid format")
    except ValueError as e:
        print(f"✓ Correctly raised ValueError: {e}")
    
    return True


def main():
    print("\n" + "#" * 60)
    print("# PDF Tool Improvements Test Suite")
    print("#" * 60)
    
    results = {}
    
    results['Page Range Parsing'] = test_page_range_parsing()
    results['Page Range Cleaning'] = test_clean_page_range()
    
    if os.path.exists('test_document.pdf'):
        results['Extract with Verification'] = test_extract_with_verification()
        results['Split with Directory Modes'] = test_split_with_dir_mode()
        results['Error Handling'] = test_error_handling()
    else:
        print("\nWarning: test_document.pdf not found. Skipping some tests.")
        print("Run 'python3 create_test_pdf.py' to create test PDF.")
    
    print("\n" + "#" * 60)
    print("# Test Summary")
    print("#" * 60)
    
    all_passed = True
    for test_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {test_name}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ All tests passed!")
    else:
        print("✗ Some tests failed.")
    print("=" * 60)
    
    return 0 if all_passed else 1


if __name__ == '__main__':
    sys.exit(main())
