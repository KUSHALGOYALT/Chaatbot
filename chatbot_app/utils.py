import fitz  # PyMuPDF
from django.conf import settings
import os
import re
from fuzzywuzzy import fuzz, process

def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    return text

def get_all_pdf_content():
    """Get content from all PDFs in the database with better formatting"""
    from .models import UploadedPDF
    
    pdfs = UploadedPDF.objects.all()
    all_content = ""  # Initialize the variable at the start
    
    for pdf in pdfs:
        try:
            # Construct full path
            if pdf.pdf_file:
                # Try the original path first
                pdf_path = os.path.join(settings.BASE_DIR, str(pdf.pdf_file))
                
                # If file doesn't exist, try different variations
                if not os.path.exists(pdf_path):
                    # Try media directory directly
                    pdf_path = os.path.join(settings.BASE_DIR, 'media', str(pdf.pdf_file))
                    
                if not os.path.exists(pdf_path):
                    # Try finding the file by name in media directory
                    import glob
                    filename = os.path.basename(str(pdf.pdf_file))
                    possible_paths = glob.glob(os.path.join(settings.BASE_DIR, 'media', '**', '*'), recursive=True)
                    for path in possible_paths:
                        if os.path.isfile(path) and path.endswith('.pdf'):
                            if filename.replace(' ', '_') in path or filename.replace('_', ' ') in path:
                                pdf_path = path
                                break
                
                if os.path.exists(pdf_path):
                    print(f"Extracting content from: {pdf_path}")
                    content = extract_text_from_pdf(pdf_path)
                    # Clean and structure the content better
                    cleaned_content = content.replace('\n\n', '\n').strip()
                    if cleaned_content:  # Only add if content exists
                        all_content += f"\n=== DOCUMENT: {pdf.filename} ===\n{cleaned_content}\n=== END DOCUMENT ===\n"
                else:
                    print(f"PDF file not found: {pdf.pdf_file}")
        except Exception as e:
            print(f"Error processing PDF {pdf.filename}: {e}")
            continue
    
    return all_content

def train_with_pdf(pdf_path):
    """Extract text from PDF (for immediate processing)"""
    return extract_text_from_pdf(pdf_path)

class SmartContentExtractor:
    """Dynamic content extraction with fuzzy matching - NO HARDCODING!"""
    
    def __init__(self, knowledge_base):
        self.knowledge_base = knowledge_base
        self.lines = knowledge_base.split('\n')
        
    def find_urls(self):
        """Find all URLs dynamically without any hardcoded assumptions"""
        url_patterns = [
            r'https?://[\w\-\.]+\.[a-zA-Z]{2,}[^\s]*',
            r'www\.[\w\-\.]+\.[a-zA-Z]{2,}[^\s]*',
            r'[\w\-\.]+\.com[^\s]*',
            r'[\w\-\.]+\.org[^\s]*',
            r'[\w\-\.]+\.net[^\s]*',
        ]
        
        found_urls = []
        for pattern in url_patterns:
            matches = re.findall(pattern, self.knowledge_base, re.IGNORECASE)
            for match in matches:
                clean_url = match.strip('.,;!?()[]{}')
                if not clean_url.startswith(('http://', 'https://')):
                    clean_url = f"https://{clean_url}"
                if clean_url not in found_urls:
                    found_urls.append(clean_url)
        return found_urls
    
    def fuzzy_search(self, query_words, threshold=30):
        """Dynamic fuzzy search that adapts to any PDF content structure"""
        if isinstance(query_words, str):
            query_words = query_words.lower().split()
        
        scored_lines = []
        
        # Score each line based on relevance to query
        for i, line in enumerate(self.lines):
            line_lower = line.lower().strip()
            if len(line_lower) < 5:
                continue
            
            line_score = 0
            match_count = 0
            
            # Calculate relevance score for this line
            for query_word in query_words:
                if len(query_word) > 2:  # Skip very short words
                    # Exact word match (highest score)
                    if f" {query_word} " in f" {line_lower} ":
                        line_score += 100
                        match_count += 1
                    # Word at start or end of line
                    elif line_lower.startswith(query_word) or line_lower.endswith(query_word):
                        line_score += 90
                        match_count += 1
                    # Fuzzy matching score
                    else:
                        fuzz_score = fuzz.partial_ratio(query_word, line_lower)
                        if fuzz_score >= threshold:
                            line_score += fuzz_score
                            match_count += 1
            
            # Bonus for lines that match multiple query words
            if match_count > 1:
                line_score += match_count * 20
            
            # Bonus for shorter lines (likely headers or key info)
            if len(line) < 80 and line_score > 0:
                line_score += 25
            
            if line_score > 0:
                scored_lines.append((line.strip(), line_score, i))
        
        # Sort by score and return best matches
        scored_lines.sort(key=lambda x: x[1], reverse=True)
        
        # Return unique lines (remove duplicates while preserving order)
        seen = set()
        unique_results = []
        for line, score, idx in scored_lines:
            if line not in seen:
                seen.add(line)
                unique_results.append(line)
                if len(unique_results) >= 10:  # Limit results
                    break
        
        return unique_results
    
    def extract_contact_info(self):
        """Extract contact information dynamically"""
        contact_info = {}
        
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, self.knowledge_base)
        if emails:
            contact_info['email'] = emails[0]
            
        phone_patterns = [
            r'[+]?[\d\s\-\(\)]{10,}',
            r'\+\d{1,3}\s?\d{10}',
            r'\d{3}[-.\s]?\d{3}[-.\s]?\d{4}'
        ]
        
        for pattern in phone_patterns:
            phones = re.findall(pattern, self.knowledge_base)
            if phones:
                contact_info['phone'] = phones[0].strip()
                break
                
        return contact_info

    def detect_all_sections(self):
        """Automatically detect all sections in the PDF - works with any document structure"""
        sections = []
        
        for i, line in enumerate(self.lines):
            line_clean = line.strip()
            if len(line_clean) < 2:
                continue
                
            # Detect potential section headers based on patterns
            is_potential_header = False
            
            # Pattern 1: Line ends with colon
            if line_clean.endswith(':') and len(line_clean) < 60:
                is_potential_header = True
            
            # Pattern 2: Line is mostly uppercase and short
            elif line_clean.isupper() and len(line_clean) < 80 and len(line_clean) > 3:
                is_potential_header = True
            
            # Pattern 3: Line is title case and short
            elif line_clean.istitle() and len(line_clean) < 50 and len(line_clean) > 5:
                is_potential_header = True
            
            # Pattern 4: Line has formatting markers
            elif any(marker in line_clean for marker in ['===', '---', '***', '###']):
                is_potential_header = True
            
            # Pattern 5: Line contains common header words and is short
            elif any(word in line_clean.lower() for word in 
                    ['section', 'chapter', 'part', 'article', 'clause', 'features', 'process', 'details']) and len(line_clean) < 60:
                is_potential_header = True
            
            if is_potential_header:
                sections.append({
                    'line_number': i,
                    'header': line_clean,
                    'keywords': line_clean.lower().replace(':', '').split()
                })
        
        return sections

    def get_available_topics(self):
        """Get a list of all available topics that users can ask about"""
        sections = self.detect_all_sections()
        topics = []
        
        for section in sections:
            # Clean up the header for user-friendly display
            header = section['header'].replace(':', '').strip()
            if len(header) > 3:
                topics.append(header)
        
        return topics[:15]  # Return top 15 topics
    def find_exact_section(self, keyword):
        """Find the exact section containing the keyword - completely dynamic for any PDF"""
        keyword_lower = keyword.lower().strip()
        
        # Look through all lines to find the best match for the keyword
        best_match_line = -1
        best_match_score = 0
        
        for i, line in enumerate(self.lines):
            line_clean = line.strip()
            if len(line_clean) < 2:
                continue
                
            # Score different types of matches
            score = 0
            line_lower = line_clean.lower()
            
            # Exact keyword match gets highest score
            if line_lower == keyword_lower or line_lower == keyword_lower + ":":
                score = 100
            # Keyword at start of line (likely header)
            elif line_lower.startswith(keyword_lower):
                score = 90
            # Keyword with colon (section header format)
            elif keyword_lower + ":" in line_lower:
                score = 85
            # Multi-word phrase exact match
            elif len(keyword_lower.split()) > 1 and keyword_lower in line_lower:
                score = 80
            # Single word contained in line
            elif keyword_lower in line_lower:
                # Higher score if line is short (likely a header)
                if len(line_clean) < 50:
                    score = 70
                # Lower score for long lines (likely content)
                else:
                    score = 30
            
            if score > best_match_score:
                best_match_score = score
                best_match_line = i
        
        if best_match_line == -1:
            return []
            
        # Now extract the complete section starting from the best match
        section_lines = [self.lines[best_match_line].strip()]
        
        # Collect content after the header until we hit a natural boundary
        for j in range(best_match_line + 1, len(self.lines)):
            next_line = self.lines[j].strip()
            
            # Skip empty lines but continue
            if len(next_line) == 0:
                continue
                
            # Dynamic detection of section boundaries
            is_likely_new_section = False
            
            # Check for patterns that indicate a new section
            if len(next_line) < 60:  # Short lines are often headers
                # Line ends with colon (common header pattern)
                if next_line.endswith(':'):
                    is_likely_new_section = True
                # Line is mostly uppercase (header pattern)
                elif next_line.isupper() and len(next_line) > 3:
                    is_likely_new_section = True
                # Line is title case and short (header pattern)
                elif next_line.istitle() and len(next_line) < 40:
                    is_likely_new_section = True
                # Line has specific formatting patterns
                elif any(pattern in next_line for pattern in ['===', '---', '***', '###']):
                    is_likely_new_section = True
            
            # Only stop if we have collected enough content and found a clear boundary
            if is_likely_new_section and len(section_lines) >= 4:
                break
            
            section_lines.append(next_line)
            
            # Prevent infinite collection - stop at reasonable length
            if len(section_lines) >= 25:
                break
        
        return section_lines
    
    def get_contextual_answer(self, query):
        """Get comprehensive contextual answer using exact section matching"""
        query_lower = query.lower()
        
        # First try to find exact sections for the query
        section_content = self.find_exact_section(query_lower)
        
        # If no exact section found, try key phrases from the query
        if not section_content and len(query_lower.split()) > 1:
            for phrase in query_lower.split():
                if len(phrase) > 3:  # Skip short words
                    section_content = self.find_exact_section(phrase)
                    if section_content:
                        break
        
        # If we found a good section, use AI to format the response
        if section_content and len(section_content) > 2:
            context_text = '\n'.join(section_content[:15])
            
            # Try AI for better formatting
            ai_response = self._get_ai_response(query, context_text)
            if ai_response and len(ai_response) > 50:
                return ai_response
                
            # Fallback to clean section presentation
            return f"Here's the information about {query}:\n\n{context_text}"
        
        # Handle specific query types if no section found
        if any(word in query_lower for word in ['contact', 'email', 'phone', 'reach']):
            contact = self.extract_contact_info()
            if contact:
                result = "Here are the contact details:\n"
                if 'email' in contact:
                    result += f"📧 Email: {contact['email']}\n"
                if 'phone' in contact:
                    result += f"📞 Phone: {contact['phone']}"
                return result.strip()
        
        # Last resort: use fuzzy search but with better filtering
        relevant_lines = self.fuzzy_search(query_lower.split(), threshold=40)
        if relevant_lines:
            # Filter out very short or fragmented lines
            filtered_lines = [line for line in relevant_lines if len(line) > 10]
            if filtered_lines:
                context_text = '\n'.join(filtered_lines[:6])
                ai_response = self._get_ai_response(query, context_text)
                if ai_response:
                    return ai_response
                return f"Here's what I found regarding your query:\n\n{context_text}"
        
        return "I couldn't find specific information about that topic in the current documents. Could you try rephrasing your question or check if the relevant document has been uploaded?"

    def _get_ai_response(self, query, context_text):
        """Get AI-enhanced response using OpenRouter"""
        try:
            import openai
            from openai import OpenAI
            
            openrouter_client = OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=os.getenv('OPENROUTER_API_KEY')
            )
            
            # Enhanced prompt for more natural responses
            prompt = f"""You are an intelligent assistant for Hexa Climate Solutions. Based on the following document content, provide a clear, professional, and comprehensive answer to the user's question: "{query}"

Document Content:
{context_text}

Instructions:
- Provide a direct, natural response without prefacing with "Based on..." 
- Include all relevant details from the document
- Format the response in a user-friendly way
- If it's a policy or procedure, explain it clearly
- If it's about benefits or features, list them comprehensively

Answer:"""
            
            response = openrouter_client.chat.completions.create(
                model="meta-llama/llama-3.1-8b-instruct:free",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"OpenRouter API error: {e}")
            return None

def get_chatbot_response(query):
    """Main chatbot response function - completely dynamic and adaptive to any PDF"""
    query_lower = query.lower().strip()
    
    # Basic conversational responses
    greetings = ['hi', 'hello', 'hey', 'good morning', 'good afternoon', 'good evening']
    if any(greeting in query_lower for greeting in greetings):
        return "Hello! I can help you with information from the uploaded documents. You can ask me about any topic from the uploaded PDFs. What would you like to know?"
    
    # Special queries for document exploration
    if any(phrase in query_lower for phrase in ['what can you help', 'what topics', 'what sections', 'available topics', 'help me']):
        try:
            content = get_all_pdf_content()
            extractor = SmartContentExtractor(content)
            topics = extractor.get_available_topics()
            if topics:
                topic_list = "\n".join([f"• {topic}" for topic in topics])
                return f"I can help you with information about these topics from the document:\n\n{topic_list}\n\nJust ask me about any of these topics!"
            else:
                return "I can help you with any questions about the uploaded documents. Try asking about specific topics, policies, or procedures."
        except Exception as e:
            return "I can help you with questions about the uploaded documents. Try asking about specific topics or sections you're interested in."
    
    # Handle goodbyes
    if any(bye in query_lower for bye in ['bye', 'goodbye', 'thanks', 'thank you']):
        return "You're welcome! Feel free to ask if you need any more information from the documents."
    
    # Main document query processing
    try:
        content = get_all_pdf_content()
        extractor = SmartContentExtractor(content)
        answer = extractor.get_contextual_answer(query)
        if answer:
            return answer
        else:
            return "I couldn't find specific information about that topic in the current documents. Could you try rephrasing your question or ask about available topics?"
    except Exception as e:
        print(f"Error in chatbot response: {e}")
        return "I'm sorry, I encountered an error while searching the documents. Please try rephrasing your question."
