"""
HANU-BAI Command Router
Handles parsing, routing, and execution of user commands
"""
import re
import logging
from typing import Dict, List, Any, Callable, Optional, Tuple, Union
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class Command:
    """Data class representing a command definition"""
    name: str
    description: str
    handler: Callable
    pattern: Optional[str] = None
    aliases: List[str] = None
    requires_auth: bool = True
    
    def __post_init__(self):
        if self.aliases is None:
            self.aliases = []
        if self.pattern is None:
            self.pattern = f'^{re.escape(self.name)}$'

class CommandRouter:
    """
    Handles command parsing, routing, and execution.
    Uses a plugin architecture to support modular command handlers.
    """
    
    def __init__(self):
        """Initialize the command router"""
        self.commands: Dict[str, Command] = {}
        self._help_text_cache = None
        self._register_builtin_commands()
        logger.info("Command router initialized")
    
    def _register_builtin_commands(self):
        """Register built-in commands"""
        self.register_command(
            name="help",
            description="Show this help message",
            handler=self._handle_help,
            aliases=["h", "?"],
            requires_auth=False
        )
        
        self.register_command(
            name="exit",
            description="Exit the application",
            handler=self._handle_exit,
            aliases=["quit", "q", "bye"]
        )
        
        self.register_command(
            name="clear",
            description="Clear the screen",
            handler=self._handle_clear,
            aliases=["cls"]
        )
    
    def register_command(
        self,
        name: str,
        description: str,
        handler: Callable,
        pattern: str = None,
        aliases: List[str] = None,
        requires_auth: bool = True
    ) -> None:
        """
        Register a new command with the router.
        
        Args:
            name: Primary name of the command
            description: Help text description
            handler: Function to call when command is executed
            pattern: Optional regex pattern for matching
            aliases: List of alternative names for the command
            requires_auth: Whether authentication is required
        """
        if aliases is None:
            aliases = []
            
        command = Command(
            name=name,
            description=description,
            handler=handler,
            pattern=pattern,
            aliases=aliases,
            requires_auth=requires_auth
        )
        
        # Register primary name
        self.commands[name.lower()] = command
        
        # Register aliases
        for alias in aliases:
            self.commands[alias.lower()] = command
        
        # Invalidate help cache
        self._help_text_cache = None
        
        logger.debug(f"Registered command: {name} (aliases: {', '.join(aliases) if aliases else 'None'})")
    
    def route_command(self, command_text: str, **context) -> str:
        """
        Parse and route a command to the appropriate handler.
        
        Args:
            command_text: Raw command text from user input
            **context: Additional context to pass to command handlers
            
        Returns:
            str: Response from the command handler
        """
        if not command_text.strip():
            return ""
        
        logger.debug(f"Routing command: {command_text}")
        
        # Split command into parts
        parts = command_text.split()
        cmd_name = parts[0].lower()
        args = parts[1:]
        
        # Find matching command
        command = self.find_command(cmd_name)
        if not command:
            return f"Unknown command: {cmd_name}. Type 'help' for available commands."
        
        # Check authentication if required
        if command.requires_auth and not context.get('authenticated', False):
            return "Authentication required. Please log in first."
        
        try:
            # Execute the command with context
            result = command.handler(args=args, **context)
            
            # Log the command execution
            self._log_command_execution(
                command=cmd_name,
                args=args,
                context=context,
                success=True
            )
            
            return result
            
        except Exception as e:
            error_msg = f"Error executing command '{cmd_name}': {str(e)}"
            logger.error(error_msg, exc_info=True)
            
            # Log the failed command
            self._log_command_execution(
                command=cmd_name,
                args=args,
                context=context,
                success=False,
                error=str(e)
            )
            
            return error_msg
    
    def find_command(self, command_name: str) -> Optional[Command]:
        """
        Find a command by name or alias.
        
        Args:
            command_name: Name or alias of the command to find
            
        Returns:
            Command object if found, None otherwise
        """
        # First try exact match
        command = self.commands.get(command_name.lower())
        if command:
            return command
        
        # Then try regex pattern matching
        for cmd in self.commands.values():
            if cmd.pattern and re.match(cmd.pattern, command_name, re.IGNORECASE):
                return cmd
        
        return None
    
    def get_help_text(self) -> str:
        """Generate help text for all registered commands"""
        if self._help_text_cache:
            return self._help_text_cache
        
        # Group commands by module/plugin
        commands_by_module: Dict[str, List[Command]] = {}
        for cmd in self.commands.values():
            # Use the module name of the handler function
            module_name = cmd.handler.__module__.split('.')[-1]
            if module_name not in commands_by_module:
                commands_by_module[module_name] = []
            
            # Avoid duplicates (from aliases)
            if cmd not in commands_by_module[module_name]:
                commands_by_module[module_name].append(cmd)
        
        # Generate help text
        help_lines = ["\nHANU-BAI Command Reference\n"]
        
        for module, cmds in sorted(commands_by_module.items()):
            help_lines.append(f"\n{module.upper()} Commands:")
            help_lines.append("-" * (len(module) + 10))
            
            for cmd in sorted(cmds, key=lambda c: c.name):
                # Skip aliases in the help text
                if cmd.name.lower() != cmd.name:
                    continue
                    
                # Format command and aliases
                names = [cmd.name]
                names.extend(alias for alias in cmd.aliases if alias)
                
                # Format help line
                help_line = f"  {', '.join(names):<20} - {cmd.description}"
                help_lines.append(help_line)
        
        help_lines.append("\nType 'help <command>' for more information on a specific command.")
        
        self._help_text_cache = "\n".join(help_lines)
        return self._help_text_cache
    
    def _log_command_execution(
        self,
        command: str,
        args: List[str],
        context: Dict[str, Any],
        success: bool,
        error: str = None
    ) -> None:
        """
        Log command execution details.
        
        Args:
            command: Command name
            args: Command arguments
            context: Execution context
            success: Whether the command succeeded
            error: Error message if command failed
        """
        log_data = {
            'command': command,
            'args': args,
            'success': success,
            'timestamp': context.get('timestamp'),
            'user': context.get('user'),
        }
        
        if error:
            log_data['error'] = error
        
        logger.info(
            f"Command executed: {command} (success: {success})",
            extra={"data": log_data}
        )
    
    # Built-in command handlers
    def _handle_help(self, args: List[str], **context) -> str:
        """Handle the help command"""
        if args:
            # Show help for a specific command
            cmd_name = args[0].lower()
            command = self.find_command(cmd_name)
            
            if not command:
                return f"No help found for '{cmd_name}'. Type 'help' for available commands."
            
            help_lines = [
                f"\nHelp for command: {command.name}",
                "=" * (14 + len(command.name)),
                f"Description: {command.description}",
            ]
            
            if command.aliases:
                help_lines.append(f"Aliases: {', '.join(command.aliases)}")
                
            # Add parameter help if available
            if hasattr(command.handler, '__annotations__'):
                params = command.handler.__annotations__
                if params:
                    help_lines.append("\nParameters:")
                    for param, param_type in params.items():
                        if param != 'return':
                            help_lines.append(f"  {param}: {param_type.__name__}")
            
            return "\n".join(help_lines)
        else:
            # Show general help
            return self.get_help_text()
    
    def _handle_exit(self, args: List[str], **context) -> str:
        """Handle the exit command"""
        # This will be handled by the main application
        raise SystemExit("Goodbye!")
    
    def _handle_clear(self, args: List[str], **context) -> str:
        """Handle the clear screen command"""
        # This is a special command that the UI will handle
        return "__CLEAR_SCREEN__"
