"""
Unit tests for the commands module.
"""
import pytest
from unittest.mock import MagicMock, patch, call

from core.commands import CommandRouter, Command

class TestCommandRouter:
    """Test cases for the CommandRouter class."""
    
    @pytest.fixture
    def router(self):
        """Set up a clean command router for each test."""
        return CommandRouter()
    
    def test_register_command(self, router):
        """Test registering a new command."""
        mock_handler = MagicMock()
        
        # Register a command
        router.register_command(
            name="test",
            description="Test command",
            handler=mock_handler,
            aliases=["t", "test2"],
            requires_auth=False
        )
        
        # Verify command was registered with all names
        assert "test" in router.commands
        assert "t" in router.commands
        assert "test2" in router.commands
        
        # Verify command properties
        cmd = router.commands["test"]
        assert cmd.name == "test"
        assert cmd.description == "Test command"
        assert cmd.handler == mock_handler
        assert cmd.aliases == ["t", "test2"]
        assert cmd.requires_auth is False
    
    def test_route_command_basic(self, router):
        """Test basic command routing."""
        mock_handler = MagicMock(return_value="Command executed")
        router.register_command(
            name="test",
            description="Test command",
            handler=mock_handler
        )
        
        # Route a command
        result = router.route_command("test arg1 arg2", user="testuser")
        
        # Verify handler was called with correct args and context
        mock_handler.assert_called_once_with(
            args=["arg1", "arg2"],
            user="testuser",
            command="test"
        )
        assert result == "Command executed"
    
    def test_route_command_alias(self, router):
        """Test command routing with aliases."""
        mock_handler = MagicMock()
        router.register_command(
            name="test",
            description="Test command",
            handler=mock_handler,
            aliases=["t"]
        )
        
        # Route using alias
        router.route_command("t arg")
        mock_handler.assert_called_once()
    
    def test_route_command_not_found(self, router):
        """Test handling of unknown commands."""
        result = router.route_command("nonexistent")
        assert "Unknown command" in result
    
    def test_route_command_auth_required(self, router):
        """Test authentication requirement checking."""
        mock_handler = MagicMock()
        router.register_command(
            name="auth_required",
            description="Needs auth",
            handler=mock_handler,
            requires_auth=True
        )
        
        # Try without auth
        result = router.route_command("auth_required")
        assert "Authentication required" in result
        mock_handler.assert_not_called()
        
        # Try with auth
        router.route_command("auth_required", authenticated=True)
        mock_handler.assert_called_once()
    
    def test_route_command_error_handling(self, router):
        """Test error handling in command execution."""
        def failing_handler(args, **kwargs):
            raise ValueError("Test error")
            
        router.register_command(
            name="failing",
            description="Failing command",
            handler=failing_handler
        )
        
        result = router.route_command("failing")
        assert "Error executing command 'failing'" in result
    
    def test_help_command(self, router):
        """Test the built-in help command."""
        # Register a test command
        def test_handler():
            """Test command help."""
            pass
            
        router.register_command(
            name="test",
            description="Test command",
            handler=test_handler,
            aliases=["t"]
        )
        
        # Test general help
        result = router.route_command("help")
        assert "HANU-BAI Command Reference" in result
        assert "test, t" in result  # Command and alias
        
        # Test specific command help
        result = router.route_command("help test")
        assert "Help for command: test" in result
        assert "Test command help" in result
    
    def test_command_logging(self, router):
        """Test that command execution is logged."""
        mock_handler = MagicMock()
        router.register_command(
            name="logtest",
            description="Test logging",
            handler=mock_handler
        )
        
        with patch.object(router, '_log_command_execution') as mock_log:
            router.route_command("logtest arg1", user="testuser")
            
            # Verify log was called with correct info
            mock_log.assert_called_once()
            call_args = mock_log.call_args[1]
            assert call_args['command'] == 'logtest'
            assert call_args['args'] == ['arg1']
            assert call_args['context']['user'] == 'testuser'
            assert call_args['success'] is True
