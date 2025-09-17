#!/usr/bin/env python3
import sys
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

def ask_question_about_pdf(pdf_path, question):
    """Send PDF to Anthropic API with a question and get answer"""
    # Initialize Anthropic client
    client = Anthropic(api_key=ANTHROPIC_API_KEY)
    
    # Read PDF and convert to base64
    pdf_base64 = read_pdf_as_base64(pdf_path)
    
    # Read system instructions
    system_prompt = read_system_instructions()
    
    # Create message to send to API
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        system=system_prompt,
        messages=[{
            "role": "user",
            "content": [
                {
                    "type": "document",
                    "source": {
                        "type": "base64",
                        "media_type": "application/pdf",
                        "data": pdf_base64
                    }
                },
                {
                    "type": "text",
                    "text": f"Please answer the following question based on the document: {question}"
                }
            ]
        }]
    )
    
    return message.content[0].text

def main():
    if len(sys.argv) != 3:
        print("Usage: python analyze_fund.py <pdf_file_path> <question>")
        print("Example: python analyze_fund.py documents/fund.pdf \"What is the fund's investment strategy?\"")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    question = sys.argv[2]
    
    try:
        print(f"Analyzing PDF: {pdf_path}")
        print(f"Question: {question}")
        print("\nGetting answer from Anthropic API...\n")
        
        answer = ask_question_about_pdf(pdf_path, question)
        
        print("Answer:")
        print("-" * 50)
        print(answer)
        
    except FileNotFoundError:
        print(f"Error: Could not find PDF file at {pdf_path}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()