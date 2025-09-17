#!/usr/bin/env python3
import sys
import os
import base64
from anthropic import Anthropic
from config import ANTHROPIC_API_KEY

def read_pdf_as_base64(pdf_path):
    """Read PDF file and convert to base64"""
    with open(pdf_path, 'rb') as file:
        return base64.b64encode(file.read()).decode('utf-8')

def read_system_instructions():
    """Read system instructions from INSTRUCTIONS.md"""
    try:
        with open('INSTRUCTIONS.md', 'r') as file:
            return file.read()
    except FileNotFoundError:
        print("Warning: INSTRUCTIONS.md not found. Using default system prompt.")
        return "You are an expert analyst specializing in investment fund documents."

def get_pdf_files_in_folder(folder_path):
    """Get all PDF files in a folder"""
    pdf_files = []
    for file in os.listdir(folder_path):
        if file.lower().endswith('.pdf'):
            pdf_files.append(os.path.join(folder_path, file))
    return sorted(pdf_files)

def ask_question_about_fund(fund_folder, question):
    """Send all PDFs in a fund folder to Anthropic API with a question"""
    # Get all PDF files in the folder
    pdf_files = get_pdf_files_in_folder(fund_folder)
    
    if not pdf_files:
        raise ValueError(f"No PDF files found in {fund_folder}")
    
    # Initialize Anthropic client
    client = Anthropic(api_key=ANTHROPIC_API_KEY)
    
    # Read system instructions
    system_prompt = read_system_instructions()
    
    # Build content list with all PDFs
    content_list = []
    
    # Add all PDFs as documents
    for pdf_path in pdf_files:
        pdf_base64 = read_pdf_as_base64(pdf_path)
        content_list.append({
            "type": "document",
            "source": {
                "type": "base64",
                "media_type": "application/pdf",
                "data": pdf_base64
            }
        })
        print(f"  - Loaded: {os.path.basename(pdf_path)}")
    
    # Add the question
    content_list.append({
        "type": "text",
        "text": f"Please answer the following question based on all the provided documents for this fund: {question}"
    })
    
    # Create message to send to API
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=128,
        system=system_prompt,
        messages=[{
            "role": "user",
            "content": content_list
        }]
    )
    
    return message.content[0].text

def main():
    if len(sys.argv) != 3:
        print("Usage: python analyze_fund_folder.py <fund_name> <question>")
        print("Example: python analyze_fund_folder.py \"Multiball Capital\" \"What is the fund size?\"")
        print("\nAvailable funds:")
        funds_dir = "documents"
        if os.path.exists(funds_dir):
            for fund in os.listdir(funds_dir):
                fund_path = os.path.join(funds_dir, fund)
                if os.path.isdir(fund_path):
                    print(f"  - {fund}")
        sys.exit(1)
    
    fund_name = sys.argv[1]
    question = sys.argv[2]
    fund_folder = os.path.join("documents", fund_name)
    
    try:
        if not os.path.exists(fund_folder):
            print(f"Error: Fund folder '{fund_name}' not found in documents/")
            print("\nAvailable funds:")
            for fund in os.listdir("documents"):
                fund_path = os.path.join("documents", fund)
                if os.path.isdir(fund_path):
                    print(f"  - {fund}")
            sys.exit(1)
        
        print(f"Analyzing fund: {fund_name}")
        print(f"Question: {question}")
        print(f"\nLoading documents from {fund_folder}:")
        
        answer = ask_question_about_fund(fund_folder, question)
        
        print("\nAnswer:")
        print("-" * 50)
        print(answer)
        
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
