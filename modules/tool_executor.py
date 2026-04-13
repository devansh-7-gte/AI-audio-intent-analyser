"""
Tool Executor Module
Executes actions based on classified intent
"""

import os
import json
import requests
from pathlib import Path
from datetime import datetime


class ToolExecutor:
    """Execute tools based on classified intent"""
    
    def __init__(self, output_dir="output", ollama_url="http://localhost:11434", model="llama3.2:latest"):
        """
        Initialize tool executor
        
        Args:
            output_dir (str): Safe directory for file operations
            ollama_url (str): Ollama API base URL
            model (str): Model name for code generation
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.ollama_url = ollama_url
        self.model = model
        self.api_endpoint = f"{ollama_url}/api/generate"
        self.execution_history = []
    
    def execute(self, intent_data, transcribed_text):
        """
        Execute the appropriate tool based on intent
        
        Args:
            intent_data (dict): Intent classification result
            transcribed_text (str): Original transcribed text
            
        Returns:
            dict: Execution result
        """
        intent = intent_data.get('intent', 'general_chat')
        
        # Route to appropriate executor
        if intent == 'create_file':
            result = self._execute_create_file(intent_data, transcribed_text)
        elif intent == 'write_code':
            result = self._execute_write_code(intent_data, transcribed_text)
        elif intent == 'summarize':
            result = self._execute_summarize(intent_data, transcribed_text)
        elif intent == 'general_chat':
            result = self._execute_general_chat(intent_data, transcribed_text)
        else:
            result = {
                'success': False,
                'message': f'Unknown intent: {intent}',
                'output': None
            }
        
        # Log execution
        self._log_execution(intent, result)
        
        return result
    
    def _execute_create_file(self, intent_data, text):
        """Create a new file or folder"""
        try:
            params = intent_data.get('parameters', {})
            filename = params.get('filename', '')
            
            # If no filename specified, generate one
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"new_file_{timestamp}.txt"
            
            # Ensure safe path
            filepath = self.output_dir / filename
            
            # Create the file
            content = params.get('content', f'File created by voice command: {text}')
            
            with open(filepath, 'w') as f:
                f.write(content)
            
            return {
                'success': True,
                'action': 'create_file',
                'message': f'Successfully created file: {filename}',
                'output': str(filepath),
                'details': {
                    'filename': filename,
                    'path': str(filepath),
                    'size': os.path.getsize(filepath)
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'action': 'create_file',
                'message': f'Failed to create file: {str(e)}',
                'output': None
            }
    
    def _execute_write_code(self, intent_data, text):
        """Generate and save code to a file"""
        try:
            params = intent_data.get('parameters', {})
            language = params.get('language', 'python')
            filename = params.get('filename', '')
            
            # Generate filename if not provided
            if not filename:
                ext = self._get_file_extension(language)
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"generated_code_{timestamp}.{ext}"
            
            # Generate code using LLM
            code = self._generate_code(text, language)
            
            # Save to file
            filepath = self.output_dir / filename
            with open(filepath, 'w') as f:
                f.write(code)
            
            return {
                'success': True,
                'action': 'write_code',
                'message': f'Successfully generated and saved code to: {filename}',
                'output': code,
                'details': {
                    'filename': filename,
                    'path': str(filepath),
                    'language': language,
                    'lines': len(code.split('\n'))
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'action': 'write_code',
                'message': f'Failed to generate code: {str(e)}',
                'output': None
            }
    
    def _execute_summarize(self, intent_data, text):
        """Summarize text content"""
        try:
            # Extract content to summarize
            params = intent_data.get('parameters', {})
            content = params.get('content', text)
            
            # Generate summary using LLM
            summary = self._generate_summary(content)
            
            return {
                'success': True,
                'action': 'summarize',
                'message': 'Successfully generated summary',
                'output': summary,
                'details': {
                    'original_length': len(content),
                    'summary_length': len(summary)
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'action': 'summarize',
                'message': f'Failed to generate summary: {str(e)}',
                'output': None
            }
    
    def _execute_general_chat(self, intent_data, text):
        """Handle general chat queries"""
        try:
            # Generate response using LLM
            response = self._generate_chat_response(text)
            
            return {
                'success': True,
                'action': 'general_chat',
                'message': 'Chat response generated',
                'output': response,
                'details': {}
            }
            
        except Exception as e:
            return {
                'success': False,
                'action': 'general_chat',
                'message': f'Failed to generate response: {str(e)}',
                'output': None
            }
    
    def _generate_code(self, prompt, language):
        """Generate code using LLM"""
        code_prompt = f"""Generate {language} code based on this request: {prompt}

Provide ONLY the code without any explanation or markdown formatting.
The code should be complete and ready to run."""
        
        response = self._call_ollama(code_prompt)
        
        # Clean up response
        code = response.strip()
        # Remove markdown code blocks if present
        if code.startswith('```'):
            code = '\n'.join(code.split('\n')[1:-1])
        
        return code
    
    def _generate_summary(self, content):
        """Generate summary using LLM"""
        summary_prompt = f"""Provide a concise summary of the following text:

{content}

Summary:"""
        
        return self._call_ollama(summary_prompt).strip()
    
    def _generate_chat_response(self, text):
        """Generate chat response using LLM"""
        chat_prompt = f"""You are a helpful AI assistant. Respond to this user message:

{text}

Response:"""
        
        return self._call_ollama(chat_prompt).strip()
    
    def _call_ollama(self, prompt):
        """Call Ollama API"""
        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False
            }
            
            response = requests.post(
                self.api_endpoint,
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('response', '')
            else:
                raise Exception(f"Ollama API error: {response.status_code}")
                
        except Exception as e:
            raise Exception(f"Failed to call Ollama: {str(e)}")
    
    def _get_file_extension(self, language):
        """Get file extension for programming language"""
        extensions = {
            'python': 'py',
            'javascript': 'js',
            'typescript': 'ts',
            'java': 'java',
            'cpp': 'cpp',
            'c': 'c',
            'go': 'go',
            'rust': 'rs',
            'ruby': 'rb',
            'php': 'php',
            'html': 'html',
            'css': 'css'
        }
        return extensions.get(language.lower(), 'txt')
    
    def _log_execution(self, intent, result):
        """Log execution to history"""
        self.execution_history.append({
            'timestamp': datetime.now().isoformat(),
            'intent': intent,
            'success': result.get('success', False),
            'action': result.get('action', 'unknown')
        })
    
    def get_execution_history(self):
        """Get execution history"""
        return self.execution_history
    
    def list_output_files(self):
        """List all files in output directory"""
        try:
            files = []
            for item in self.output_dir.iterdir():
                if item.is_file():
                    files.append({
                        'name': item.name,
                        'path': str(item),
                        'size': item.stat().st_size,
                        'modified': datetime.fromtimestamp(item.stat().st_mtime).isoformat()
                    })
            return files
        except Exception as e:
            print(f"Error listing files: {str(e)}")
            return []