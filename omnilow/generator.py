import random

from .templates import load_templates
from .validator import validate as validate_omnilow


class OmnilowDataGenerator:
    """Generate synthetic NL-to-Omnilow training data."""

    def __init__(self, domain="finance", seed=None):
        if domain != "finance":
            raise ValueError(f"Unsupported domain: {domain}")
        self.domain = domain
        self.rng = random.Random(seed)
        self.templates = load_templates()
        self.templates_by_complexity = {
            "simple": [t for t in self.templates if t.complexity == "simple"],
            "medium": [t for t in self.templates if t.complexity == "medium"],
            "complex": [t for t in self.templates if t.complexity == "complex"],
        }

    def _pick_template(self, complexity, index):
        if complexity == "balanced":
            bucket = ["simple", "medium", "complex"][index % 3]
        else:
            bucket = complexity
        pool = self.templates_by_complexity.get(bucket)
        if not pool:
            raise ValueError(f"No templates for complexity: {bucket}")
        return self.rng.choice(pool)

    def generate(self, n, complexity="balanced", validate=True, include_meta=False, max_attempts=10):
        """Generate n examples of paired NL <-> Omnilow data.
        
        Args:
            n: Number of examples to generate (must be positive integer)
            complexity: One of "simple", "medium", "complex", "balanced"
            validate: Whether to validate Omnilow syntax (strongly recommended)
            include_meta: Include template name and complexity in output dict under "meta" key
            max_attempts: Max attempts per example before raising RuntimeError
            
        Returns:
            List of dicts with keys: "nl", "omnilow"
            If include_meta=True, also includes "meta": {"template": str, "complexity": str}
            
        Raises:
            ValueError: If n is not a positive integer, complexity invalid, or max_attempts < 1
            RuntimeError: If validation fails too many times
        """
        # Input validation
        if not isinstance(n, int):
            raise ValueError(f"n must be an integer, got {type(n).__name__}")
        if n <= 0:
            return []
        
        if complexity not in {"simple", "medium", "complex", "balanced"}:
            raise ValueError(f"Unsupported complexity: {complexity}")
        
        if not isinstance(max_attempts, int) or max_attempts < 1:
            raise ValueError(f"max_attempts must be an integer >= 1, got {max_attempts}")
        
        attempts = 0
        max_total_attempts = n * max_attempts
        examples = []

        while len(examples) < n and attempts < max_total_attempts:
            template = self._pick_template(complexity, len(examples))
            nl, omnilow = template.builder(self.rng)
            attempts += 1
            if validate:
                ok, _ = validate_omnilow(omnilow)
                if not ok:
                    continue
            example = {"nl": nl, "omnilow": omnilow}
            if include_meta:
                example["meta"] = {"template": template.name, "complexity": template.complexity}
            examples.append(example)

        if len(examples) < n:
            raise RuntimeError(
                f"Only generated {len(examples)} examples after {attempts} attempts"
            )
        return examples
