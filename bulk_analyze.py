#!/usr/bin/env python3
import sys
import os
import csv
import base64
from datetime import datetime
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

def read_questions(questions_file):
    """Read questions from a text file"""
    with open(questions_file, 'r') as file:
        questions = [line.strip() for line in file if line.strip()]
    return questions

def ask_questions_about_fund(fund_folder, questions):
    """Send all PDFs in a fund folder to Anthropic API with multiple questions"""
    # Get all PDF files in the folder
    pdf_files = get_pdf_files_in_folder(fund_folder)
    
    if not pdf_files:
        raise ValueError(f"No PDF files found in {fund_folder}")
    
    # Initialize Anthropic client
    client = Anthropic(api_key=ANTHROPIC_API_KEY)
    
    # Read system instructions
    system_prompt = read_system_instructions()
    
    # Load all PDFs once
    print(f"\nLoading documents from {fund_folder}:")
    pdf_contents = []
    for pdf_path in pdf_files:
        pdf_base64 = read_pdf_as_base64(pdf_path)
        pdf_contents.append({
            "type": "document",
            "source": {
                "type": "base64",
                "media_type": "application/pdf",
                "data": pdf_base64
            }
        })
        print(f"  - Loaded: {os.path.basename(pdf_path)}")
    
    # Ask each question
    answers = []
    total_questions = len(questions)
    
    print(f"\nProcessing {total_questions} questions...")
    for i, question in enumerate(questions, 1):
        print(f"  [{i}/{total_questions}] {question}")
        
        # Build content for this question
        content_list = pdf_contents.copy()
        content_list.append({
            "type": "text",
            "text": f"Please answer the following question based on all the provided documents for this fund: {question}"
        })
        
        try:
            # Create message to send to API
            message = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1024,
                system=system_prompt,
                messages=[{
                    "role": "user",
                    "content": content_list
                }]
            )
            
            answer = message.content[0].text.strip()
        except Exception as e:
            print(f"    Error: {str(e)}")
            answer = f"ERROR: {str(e)}"
        
        answers.append((question, answer))
    
    return answers

def save_to_csv(fund_name, answers):
    """Save questions and answers to a CSV file with timestamp"""
    # Create results directory if it doesn't exist
    os.makedirs('results', exist_ok=True)
    
    # Generate filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_fund_name = fund_name.replace(" ", "_").replace("/", "_")
    filename = f"results/{safe_fund_name}_{timestamp}.csv"
    
    # Write CSV
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Question', 'Answer'])  # Header
        writer.writerows(answers)
    
    return filename

def main():
    if len(sys.argv) != 3:
        print("Usage: python bulk_analyze.py <fund_name> <questions_file>")
        print("Example: python bulk_analyze.py \"Multiball Capital\" questions.txt")
        print("\nAvailable funds:")
        funds_dir = "documents"
        if os.path.exists(funds_dir):
            for fund in os.listdir(funds_dir):
                fund_path = os.path.join(funds_dir, fund)
                if os.path.isdir(fund_path):
                    print(f"  - {fund}")
        sys.exit(1)
    
    fund_name = sys.argv[1]
    questions_file = sys.argv[2]
    fund_folder = os.path.join("documents", fund_name)
    
    try:
        # Check if fund folder exists
        if not os.path.exists(fund_folder):
            print(f"Error: Fund folder '{fund_name}' not found in documents/")
            print("\nAvailable funds:")
            for fund in os.listdir("documents"):
                fund_path = os.path.join("documents", fund)
                if os.path.isdir(fund_path):
                    print(f"  - {fund}")
            sys.exit(1)
        
        # Check if questions file exists
        if not os.path.exists(questions_file):
            print(f"Error: Questions file '{questions_file}' not found")
            sys.exit(1)
        
        print(f"Analyzing fund: {fund_name}")
        print(f"Questions file: {questions_file}")
        
        # Read questions
        questions = read_questions(questions_file)
        print(f"Found {len(questions)} questions")
        
        # Get answers for all questions
        answers = ask_questions_about_fund(fund_folder, questions)
        
        # Save to CSV
        output_file = save_to_csv(fund_name, answers)
        print(f"\nResults saved to: {output_file}")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()