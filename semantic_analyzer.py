import re

class SemanticAnalyzer:
    def __init__(self):
        self.warnings = []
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

    def analyze(self, code):
        """Analyze the code and return semantic analysis results."""
        self.warnings = []
        self.declared_variables.clear()
        
        lines = code.split('\n')
        
        # Check for common semantic issues
        if 'printf' in code and '<stdio.h>' not in code:
            self.warnings.append("Warning: printf used without including stdio.h")
        if 'main' not in code:
            self.warnings.append("Error: No main function found")
        
        # Analyze each line
        for i, line in enumerate(lines, 1):
            # Skip preprocessor directives
            if line.strip().startswith('#'):
                continue
                
            # Skip string literals
            line = re.sub(r'"[^"]*"', '', line)
            
            # Skip format specifiers in printf
            line = re.sub(r'%[a-zA-Z]', '', line)
            
            # Track variable declarations
            self._track_variable_declarations(line)
            
            # Check for assignments in conditions
            self._check_assignments_in_conditions(line, i)
            
            # Check for undeclared variables
            self._check_undeclared_variables(line, i)
        
        return {
            'warnings': self.warnings
        }

    def _track_variable_declarations(self, line):
        """Track variable declarations in the code."""
        var_decl = re.search(r'\b(int|char|float|double)\s+([a-zA-Z_][a-zA-Z0-9_]*)', line)
        if var_decl:
            self.declared_variables.add(var_decl.group(2))

    def _check_assignments_in_conditions(self, line, line_num):
        """Check for assignments in conditions."""
        if re.search(r'\b(if|while|for)\s*\([^=]*=[^=]', line):
            # Check if it's actually an assignment (single =) and not a comparison (==)
            assignments = re.findall(r'[^=!<>]=[^=]', line)
            for assign in assignments:
                if assign.strip() == '=':  # Only warn for single =, not ==
                    self.warnings.append(f"Line {line_num}: Warning - Assignment in condition (use == for comparison)")

    def _check_undeclared_variables(self, line, line_num):
        """Check for undeclared variables."""
        var_usages = re.findall(r'\b([a-zA-Z_][a-zA-Z0-9_]*)\b', line)
        for var in var_usages:
            if var not in self.declared_variables and var not in self.valid_c_tokens:
                self.warnings.append(f"Line {line_num}: Error - Undeclared variable: {var}") 