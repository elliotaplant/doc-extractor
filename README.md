# Fund Document Analyzer

A tool to extract information from investment fund documents using the Anthropic API.

## Features

- Analyze single PDFs with specific questions
- Bulk analyze fund documents with multiple questions
- Export results to CSV format
- Support for multiple documents per fund

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up your Anthropic API key in `.env`:
   ```
   ANTHROPIC_API_KEY=your_api_key_here
   ```

3. Place fund documents in organized folders:
   ```
   documents/
   └── Fund Name/
       ├── document1.pdf
       ├── document2.pdf
       └── ...
   ```

## Usage

### Single Question Analysis
```bash
python analyze_fund_folder.py "Fund Name" "What is the fund size?"
```

### Bulk Analysis with CSV Output
```bash
python bulk_analyze.py "Fund Name" questions.txt
```

Results are saved to `results/Fund_Name_YYYYMMDD_HHMMSS.csv`

## Customization

- Edit `INSTRUCTIONS.md` to modify the AI's analysis approach
- Edit `questions.txt` to customize the questions asked

## Directory Structure

```
doc-extractor/
├── analyze_fund.py          # Single PDF analyzer
├── analyze_fund_folder.py   # Multi-PDF analyzer for single question
├── bulk_analyze.py          # Bulk question analyzer with CSV output
├── config.py               # Configuration loader
├── INSTRUCTIONS.md         # AI system prompt
├── questions.txt           # Default questions for bulk analysis
├── documents/              # Fund documents (organized by fund)
└── results/               # CSV output files
```