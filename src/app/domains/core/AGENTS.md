# Core

Core provides shared building blocks: entity and value object base classes, domain error types, and structured logging with request ID context. It has no HTTP controller. Keep feature-specific rules in their own domains, and do not import feature domains or the HTTP layer here.
