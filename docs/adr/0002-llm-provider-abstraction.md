# ADR 0002: Multi-provider LLM abstraction

- Status: Proposed
- Date: 2026-12-22

## Context
Cygnus must support multiple LLM vendors without coupling workflow nodes to vendor SDKs.

## Decision
Define an internal provider interface and adapters for Anthropic, OpenAI, and Gemini. LiteLLM is the proposed initial integration mechanism behind that interface.

## Consequences
Positive:
- Workflow logic is provider-independent.
- Provider behavior can be tested behind a stable contract.
- Provider routing and fallback can be configured.

Trade-offs:
- Provider-specific features may need explicit capability handling.
- Structured output and error behavior must be normalized and tested.
- LiteLLM remains a dependency that may need replacement if it limits required capabilities.
