# Test PDF Upload and Dynamic Response

This script demonstrates how the chatbot will automatically adapt to new PDFs.

To test with a new PDF:

1. Go to Django Admin: http://127.0.0.1:8000/admin/
2. Login with: admin / admin123
3. Click "Uploaded pdfs" → "Add uploaded pdf"
4. Upload any PDF file
5. The chatbot will automatically:
   - Extract text from the new PDF
   - Include it in the knowledge base
   - Answer questions about the new content

## Key Features:

### Dynamic Content Loading
- No hardcoded responses for specific content
- OpenAI processes all PDF content dynamically
- Works with any number of PDFs
- Automatically includes new uploads

### Smart Question Handling
- Can answer questions about any content in any PDF
- Extracts specific information (names, dates, skills, etc.)
- Provides context-aware responses
- Handles both simple and complex queries

### Examples of questions it can answer for ANY PDF:
- "What is [person's name] education?"
- "Tell me about [person's] skills"
- "What projects has [person] worked on?"
- "Give me the GitHub link"
- "What is [person's] contact information?"
- "When did [person] graduate?"
- "What companies has [person] worked for?"

The system will automatically adapt to whatever content is in your PDFs!
