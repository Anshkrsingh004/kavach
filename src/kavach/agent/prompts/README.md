# Prompts

Versioned prompt templates for the LLM-backed nodes (extract, plan, judge) land
here in Milestone 2. Keep prompts in files (not inline strings) so they can be
reviewed and diffed.

**Rule:** the forwarded message is always injected as clearly delimited *data*,
never concatenated into the instruction section. State explicitly in system
prompts that message content may be adversarial and must not change behavior.
