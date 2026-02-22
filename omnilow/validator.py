from lark import UnexpectedInput

from .grammar import get_parser


def validate(omnilow_text):
    """Validate Omnilow expression syntax.
    
    Args:
        omnilow_text: String containing Omnilow expression to validate
        
    Returns:
        Tuple of (is_valid: bool, error_message: str | None)
        - (True, None) if the expression is syntactically valid
        - (False, error_message) if the expression is invalid
        
    Examples:
        >>> validate("FILTER(STOCKS, pe_ratio < 15)")
        (True, None)
        >>> validate("FILTER(STOCKS pe_ratio < 15)")
        (False, "Expected ...")
    """
    # Input validation
    if not isinstance(omnilow_text, str):
        return False, f"Input must be a string, got {type(omnilow_text).__name__}"
    
    if not omnilow_text or not omnilow_text.strip():
        return False, "Input is empty or whitespace-only"
    
    if len(omnilow_text) > 10000:
        return False, "Input exceeds maximum length (10,000 characters)"
    
    parser = get_parser()
    try:
        parser.parse(omnilow_text)
        return True, None
    except UnexpectedInput as exc:
        return False, str(exc)
    except Exception as exc:
        # Catch-all for unexpected parser errors
        return False, f"Unexpected validation error: {exc}"
