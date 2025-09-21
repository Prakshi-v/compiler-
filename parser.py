import re

class Parser:
    def __init__(self):
        self.errors = []
        self.recovery_actions = []
        self.brace_stack = []
        self.paren_stack = []
        self.in_panic_mode = False
        self.panic_mode_start = 0
        self.main_brace_line = None

    def parse(self, code):
        """Parse the code and return syntax analysis results."""
        self.errors = []
        self.recovery_actions = []
        self.brace_stack = []
        self.paren_stack = []
        self.in_panic_mode = False
        self.panic_mode_start = 0
        self.main_brace_line = None

        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            line = line.strip()
            if not line:  # Skip empty lines
                continue
                
            # Track main function's opening brace
            if 'main()' in line and '{' in line:
                self.main_brace_line = i
            
            # Panic mode recovery
            if self.in_panic_mode:
                # Look for synchronizing tokens
                if ';' in line or '{' in line or '}' in line:
                    self.recovery_actions.append(f"Panic Mode Recovery: Skipped from line {self.panic_mode_start} to line {i}")
                    self.in_panic_mode = False
                continue
            
            # Check for basic syntax errors
            for char in line:
                if char == '{':
                    self.brace_stack.append(i)
                elif char == '}':
                    if not self.brace_stack:
                        self.errors.append(f"Line {i}: Error - Unexpected closing brace")
                        self.in_panic_mode = True
                        self.panic_mode_start = i
                    else:
                        self.brace_stack.pop()
                elif char == '(':
                    self.paren_stack.append(i)
                elif char == ')':
                    if not self.paren_stack:
                        self.errors.append(f"Line {i}: Error - Unexpected closing parenthesis")
                        self.in_panic_mode = True
                        self.panic_mode_start = i
                    else:
                        self.paren_stack.pop()
            
            # Check control statements
            self._check_control_statements(line, i, lines)
            
            # Check for missing semicolons
            self._check_semicolons(line, i)
        
        # Check for unclosed braces/parentheses
        self._check_unclosed_delimiters(lines)
        
        return {
            'errors': self.errors,
            'recovery_actions': self.recovery_actions
        }

    def _check_control_statements(self, line, line_num, all_lines):
        """Check control statements for proper syntax."""
        control_match = re.search(r'\b(if|while|for|else)\s*\([^)]*\)', line)
        if control_match:
            # Look at the next non-empty line
            next_line_idx = line_num
            while next_line_idx < len(all_lines) and not all_lines[next_line_idx].strip():
                next_line_idx += 1
            
            if next_line_idx < len(all_lines):
                next_line = all_lines[next_line_idx].strip()
                # If next line doesn't start with {, it should be a single statement
                if not next_line.startswith('{'):
                    # Check if it's a valid single statement
                    is_valid_single = (
                        next_line.startswith('if') or
                        next_line.startswith('while') or
                        next_line.startswith('for') or
                        next_line.startswith('else') or
                        next_line.startswith('return') or
                        next_line.startswith('break') or
                        next_line.startswith('continue') or
                        re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*\s*=', next_line) or
                        re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*\s*\(', next_line)
                    )
                    
                    if not is_valid_single:
                        self.errors.append(f"Line {line_num}: Error - Control statement should be followed by braces")
                        self.recovery_actions.append(f"Phrase-Level Recovery: Add braces after line {line_num}")
                        self.recovery_actions.append(f"  Original: {line}")
                        self.recovery_actions.append(f"  Fixed:    {line}\n    {{")

    def _check_semicolons(self, line, line_num):
        """Check for missing semicolons."""
        if line and not line.endswith(';') and not line.endswith('{') and not line.endswith('}') and not line.startswith('#'):
            # Skip semicolon check for control statements
            is_control_line = (
                line.strip().startswith('else') or
                line.strip().startswith('if') or
                line.strip().startswith('while') or
                line.strip().startswith('for')
            )
            
            if not is_control_line:
                self.errors.append(f"Line {line_num}: Error - Missing semicolon")
                self.recovery_actions.append(f"Phrase-Level Recovery: Suggested adding semicolon at line {line_num}")
                self.recovery_actions.append(f"  Original: {line}")
                self.recovery_actions.append(f"  Fixed:    {line};")

    def _check_unclosed_delimiters(self, lines):
        """Check for unclosed braces and parentheses."""
        for line_num in self.brace_stack:
            self.errors.append(f"Line {line_num}: Error - Unclosed brace")
            if line_num == self.main_brace_line:
                last_line = len(lines)
                self.recovery_actions.append(f"Phrase-Level Recovery: Add closing brace after line {last_line}")
            else:
                self.recovery_actions.append(f"Phrase-Level Recovery: Add closing brace after line {line_num}")
        
        for line_num in self.paren_stack:
            self.errors.append(f"Line {line_num}: Error - Unclosed parenthesis")
            self.recovery_actions.append(f"Phrase-Level Recovery: Add closing parenthesis after line {line_num}") 