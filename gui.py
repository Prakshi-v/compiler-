import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog
import re
import webbrowser
from pathlib import Path
from parser import Parser
from semantic_analyzer import SemanticAnalyzer

class CodeAnalyzerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("C Code Analyzer")
        self.root.geometry("1200x800")
        
        # Create main container
        self.main_container = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel for code input
        self.input_frame = ttk.LabelFrame(self.main_container, text="Code Input")
        self.main_container.add(self.input_frame, weight=1)
        
        # Create frame for line numbers and code editor
        self.editor_frame = ttk.Frame(self.input_frame)
        self.editor_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Line numbers
        self.line_numbers = tk.Text(
            self.editor_frame,
            width=4,
            padx=3,
            pady=5,
            takefocus=0,
            border=0,
            background='#f0f0f0',
            state='disabled',
            font=("Consolas", 11)
        )
        self.line_numbers.pack(side=tk.LEFT, fill=tk.Y)
        
        # Code editor
        self.code_editor = scrolledtext.ScrolledText(
            self.editor_frame,
            wrap=tk.NONE,
            font=("Consolas", 11),
            width=50,
            height=30
        )
        self.code_editor.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Add placeholder text
        self.code_editor.insert(tk.END, "Enter your C code here...")
        self.code_editor.bind("<FocusIn>", self._on_focus_in)
        
        # Bind events for line numbers
        self.code_editor.bind("<Key>", self._update_line_numbers)
        self.code_editor.bind("<MouseWheel>", self._update_line_numbers)
        self.code_editor.bind("<Button-1>", self._update_line_numbers)
        self.code_editor.bind("<<Paste>>", self._update_line_numbers)
        
        # Initial line numbers
        self._update_line_numbers()
        
        # Right panel for analysis results
        self.result_frame = ttk.LabelFrame(self.main_container, text="Analysis Results")
        self.main_container.add(self.result_frame, weight=1)
        
        # Create notebook for different analysis views
        self.notebook = ttk.Notebook(self.result_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Lexical Analysis tab
        self.lexical_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.lexical_frame, text="Lexical Analysis")
        self.lexical_text = scrolledtext.ScrolledText(
            self.lexical_frame,
            wrap=tk.WORD,
            font=("Consolas", 11)
        )
        self.lexical_text.pack(fill=tk.BOTH, expand=True)
        
        # Syntax Analysis tab
        self.syntax_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.syntax_frame, text="Syntax Analysis")
        self.syntax_text = scrolledtext.ScrolledText(
            self.syntax_frame,
            wrap=tk.WORD,
            font=("Consolas", 11)
        )
        self.syntax_text.pack(fill=tk.BOTH, expand=True)
        
        # Semantic Analysis tab
        self.semantic_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.semantic_frame, text="Semantic Analysis")
        self.semantic_text = scrolledtext.ScrolledText(
            self.semantic_frame,
            wrap=tk.WORD,
            font=("Consolas", 11)
        )
        self.semantic_text.pack(fill=tk.BOTH, expand=True)
        
        # Recovery Analysis tab
        self.recovery_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.recovery_frame, text="Recovery Analysis")
        self.recovery_text = scrolledtext.ScrolledText(
            self.recovery_frame,
            wrap=tk.WORD,
            font=("Consolas", 11)
        )
        self.recovery_text.pack(fill=tk.BOTH, expand=True)
        
        # Suggestions tab
        self.suggestions_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.suggestions_frame, text="Suggestions")
        self.suggestions_text = scrolledtext.ScrolledText(
            self.suggestions_frame,
            wrap=tk.WORD,
            font=("Consolas", 11)
        )
        self.suggestions_text.pack(fill=tk.BOTH, expand=True)
        
        # Button frame
        self.button_frame = ttk.Frame(self.root)
        self.button_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # File operations frame
        self.file_frame = ttk.Frame(self.button_frame)
        self.file_frame.pack(side=tk.LEFT, padx=5)
        
        # Open file button
        self.open_button = ttk.Button(
            self.file_frame,
            text="Open File",
            command=self.open_file
        )
        self.open_button.pack(side=tk.LEFT, padx=5)
        
        # Save file button
        self.save_button = ttk.Button(
            self.file_frame,
            text="Save File",
            command=self.save_file
        )
        self.save_button.pack(side=tk.LEFT, padx=5)
        
        # Help frame
        self.help_frame = ttk.Frame(self.button_frame)
        self.help_frame.pack(side=tk.LEFT, padx=5)
        
        # Documentation button
        self.docs_button = ttk.Button(
            self.help_frame,
            text="Open Documentation",
            command=self.open_documentation
        )
        self.docs_button.pack(side=tk.LEFT, padx=5)
        
        # Analysis buttons frame
        self.analysis_frame = ttk.Frame(self.button_frame)
        self.analysis_frame.pack(side=tk.RIGHT, padx=5)
        
        # Analyze button
        self.analyze_button = ttk.Button(
            self.analysis_frame,
            text="Analyze Code",
            command=self.analyze_code
        )
        self.analyze_button.pack(side=tk.LEFT, padx=5)
        
        # Clear Results button
        self.clear_results_button = ttk.Button(
            self.analysis_frame,
            text="Clear Results",
            command=self.clear_results
        )
        self.clear_results_button.pack(side=tk.LEFT, padx=5)
        
        # Clear Code button
        self.clear_code_button = ttk.Button(
            self.analysis_frame,
            text="Clear Code",
            command=self.clear_code
        )
        self.clear_code_button.pack(side=tk.LEFT, padx=5)
        
        # Add variables for tracking
        self.declared_variables = set()
        self.valid_c_tokens = set([
            # Keywords
            'int', 'char', 'float', 'double', 'void', 'if', 'else', 'while', 'for',
            'return', 'break', 'continue', 'switch', 'case', 'default', 'do', 'goto',
            'struct', 'union', 'enum', 'typedef', 'sizeof', 'auto', 'register', 'static',
            'extern', 'const', 'volatile', 'signed', 'unsigned', 'long', 'short',
            # Common functions
            'printf', 'scanf', 'main', 'include',
            # Common headers
            'stdio.h', 'stdlib.h', 'string.h', 'math.h',
            # Operators
            '=', '==', '!=', '<', '>', '<=', '>=', '&&', '||', '!', '&', '|', '^', '~',
            '+', '-', '*', '/', '%', '++', '--', '+=', '-=', '*=', '/=', '%=',
            # Other tokens
            '(', ')', '{', '}', '[', ']', ';', ',', '.', '->', '?', ':'
        ])
        
        # Add valid escape sequences
        self.valid_escape_sequences = set([
            '\\n', '\\t', '\\r', '\\b', '\\f', '\\v', '\\a', '\\\\', '\\\'', '\\"', '\\?'
        ])
        
        # Initialize parser and semantic analyzer
        self.parser = Parser()
        self.semantic_analyzer = SemanticAnalyzer()
        
        # Track current file path
        self.current_file = None
    
    def _update_line_numbers(self, event=None):
        """Update the line numbers display."""
        # Get the number of lines in the editor
        line_count = self.code_editor.get("1.0", tk.END).count("\n")
        
        # Update line numbers
        self.line_numbers.config(state='normal')
        self.line_numbers.delete("1.0", tk.END)
        for i in range(1, line_count + 1):
            # Right-align the line numbers
            self.line_numbers.insert(tk.END, f"{i:3d}\n")
        self.line_numbers.config(state='disabled')
        
        # Synchronize scrolling
        self.line_numbers.yview_moveto(self.code_editor.yview()[0])
    
    def _on_focus_in(self, event):
        """Clear placeholder text when the user clicks in the text area."""
        if self.code_editor.get("1.0", tk.END).strip() == "Enter your C code here...":
            self.code_editor.delete("1.0", tk.END)
            self._update_line_numbers()
    
    def clear_code(self):
        """Clear the code input area."""
        self.code_editor.delete("1.0", tk.END)
        self.code_editor.insert(tk.END, "Enter your C code here...")
        self._update_line_numbers()
    
    def analyze_code(self):
        """Analyze the code and display results."""
        code = self.code_editor.get("1.0", tk.END)
        
        # Don't analyze if only placeholder text is present
        if code.strip() == "Enter your C code here...":
            return
        
        # Clear previous results and tracking
        self.clear_results()
        self.declared_variables.clear()
        
        # Perform lexical analysis
        self.perform_lexical_analysis(code)
        
        # Perform syntax analysis with recovery
        self.perform_syntax_analysis(code)
        
        # Perform semantic analysis
        self.perform_semantic_analysis(code)
        
        # Generate suggestions
        self.generate_suggestions(code)
    
    def perform_lexical_analysis(self, code):
        """Perform lexical analysis on the code."""
        tokens = []
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Skip empty lines
            if not line.strip():
                continue
                
            # Skip preprocessor directives
            if line.strip().startswith('#'):
                continue
            
            # Handle string literals first
            string_literals = re.findall(r'"[^"\\]*(?:\\.[^"\\]*)*"', line)
            for string in string_literals:
                # Check for invalid escape sequences in strings
                escape_sequences = re.findall(r'\\.', string)
                for esc in escape_sequences:
                    if esc not in self.valid_escape_sequences:
                        tokens.append(f"Line {i}: Warning - Invalid escape sequence in string: {esc}")
            
            # Remove string literals and character literals for further analysis
            line = re.sub(r'"[^"\\]*(?:\\.[^"\\]*)*"', '', line)  # Remove string literals
            line = re.sub(r"'[^'\\]*(?:\\.[^'\\]*)*'", '', line)  # Remove character literals
            
            # Check for invalid characters (excluding valid operators and punctuation)
            invalid_chars = re.findall(r'[^a-zA-Z0-9\s\{\}\(\)\[\]\;\:\,\"\'\+\-\*\/\%\=\!\<\>\&\|\^\.\#]', line)
            if invalid_chars:
                tokens.append(f"Line {i}: Error - Invalid characters found: {', '.join(set(invalid_chars))}")
            
            # Check for common lexical errors
            if '//' in line and '/*' in line:
                tokens.append(f"Line {i}: Warning - Mixed comment styles")
            if len(line) > 100:
                tokens.append(f"Line {i}: Warning - Line too long")
            
            # Check for invalid tokens (excluding numbers and valid identifiers)
            words = re.findall(r'\b\w+\b', line)
            for word in words:
                # Skip if it's a number
                if word.isdigit():
                    continue
                # Skip if it's a valid identifier
                if re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', word):
                    continue
                # Skip if it's a valid C token
                if word in self.valid_c_tokens:
                    continue
                # If none of the above, it's an invalid token
                tokens.append(f"Line {i}: Error - Invalid token: {word}")
            
            # Track variable declarations
            var_decl = re.search(r'\b(int|char|float|double)\s+([a-zA-Z_][a-zA-Z0-9_]*)', line)
            if var_decl:
                self.declared_variables.add(var_decl.group(2))
        
        self.lexical_text.insert(tk.END, "Lexical Analysis Results:\n\n")
        if tokens:
            for token in tokens:
                self.lexical_text.insert(tk.END, f"{token}\n")
        else:
            self.lexical_text.insert(tk.END, "No lexical issues found.\n")
    
    def perform_syntax_analysis(self, code):
        """Perform syntax analysis on the code with recovery."""
        # Use the parser to analyze the code
        results = self.parser.parse(code)
        
        # Display syntax analysis results
        self.syntax_text.insert(tk.END, "Syntax Analysis Results:\n\n")
        if results['errors']:
            for error in results['errors']:
                self.syntax_text.insert(tk.END, f"{error}\n")
        else:
            self.syntax_text.insert(tk.END, "No syntax issues found.\n")
        
        # Display recovery analysis
        self.recovery_text.insert(tk.END, "Recovery Analysis Results:\n\n")
        if results['recovery_actions']:
            for action in results['recovery_actions']:
                self.recovery_text.insert(tk.END, f"{action}\n")
        else:
            self.recovery_text.insert(tk.END, "No recovery actions needed.\n")
    
    def perform_semantic_analysis(self, code):
        """Perform semantic analysis on the code."""
        # Use the semantic analyzer to analyze the code
        results = self.semantic_analyzer.analyze(code)
        
        self.semantic_text.insert(tk.END, "Semantic Analysis Results:\n\n")
        if results['warnings']:
            for warning in results['warnings']:
                self.semantic_text.insert(tk.END, f"{warning}\n")
        else:
            self.semantic_text.insert(tk.END, "No semantic issues found.\n")
    
    def generate_suggestions(self, code):
        """Generate suggestions for improving the code."""
        suggestions = []
        
        # Generate suggestions based on analysis
        if 'printf' in code and '<stdio.h>' not in code:
            suggestions.append("Add #include <stdio.h> at the beginning of the file")
        if code.count('{') != code.count('}'):
            suggestions.append("Check for missing or extra braces")
        
        # Additional suggestions
        if re.search(r'\b(if|while|for)\s*\([^=]*=[^=]', code):
            suggestions.append("Use == instead of = for comparisons in conditions")
        if re.search(r'\bwhile\s*\(\s*1\s*\)', code):
            suggestions.append("Consider adding a break condition to prevent infinite loops")
        if re.search(r'\b(int|char|float|double)\s+\w+\s*;', code):
            suggestions.append("Initialize variables when declaring them")
        
        self.suggestions_text.insert(tk.END, "Suggestions for Improvement:\n\n")
        if suggestions:
            for suggestion in suggestions:
                self.suggestions_text.insert(tk.END, f"â€¢ {suggestion}\n")
        else:
            self.suggestions_text.insert(tk.END, "No suggestions. Your code looks good!\n")
    
    def clear_results(self):
        """Clear all analysis results."""
        self.lexical_text.delete("1.0", tk.END)
        self.syntax_text.delete("1.0", tk.END)
        self.semantic_text.delete("1.0", tk.END)
        self.recovery_text.delete("1.0", tk.END)
        self.suggestions_text.delete("1.0", tk.END)

    def open_file(self):
        """Open a C source file."""
        file_path = filedialog.askopenfilename(
            title="Open C Source File",
            filetypes=[("C Source Files", "*.c"), ("All Files", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, 'r') as file:
                    self.code_editor.delete("1.0", tk.END)
                    self.code_editor.insert("1.0", file.read())
                self.current_file = Path(file_path)
                self.root.title(f"C Code Analyzer - {self.current_file.name}")
                self._update_line_numbers()
            except Exception as e:
                tk.messagebox.showerror("Error", f"Could not open file: {str(e)}")

    def save_file(self):
        """Save the current code to a file."""
        if not self.current_file:
            file_path = filedialog.asksaveasfilename(
                title="Save C Source File",
                defaultextension=".c",
                filetypes=[("C Source Files", "*.c"), ("All Files", "*.*")]
            )
            if file_path:
                self.current_file = Path(file_path)
            else:
                return
        
        try:
            with open(self.current_file, 'w') as file:
                file.write(self.code_editor.get("1.0", tk.END))
            self.root.title(f"C Code Analyzer - {self.current_file.name}")
        except Exception as e:
            tk.messagebox.showerror("Error", f"Could not save file: {str(e)}")

    def open_documentation(self):
        """Open C programming documentation in the default web browser."""
        docs_url = "https://en.cppreference.com/w/c"
        webbrowser.open(docs_url)

def main():
    root = tk.Tk()
    app = CodeAnalyzerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main() 