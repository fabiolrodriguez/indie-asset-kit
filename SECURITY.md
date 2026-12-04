# Security

Only the latest development version currently receives fixes. No supported
stable-release maintenance branches have been established.

Recipes are data, but avoid using untrusted files in an environment containing
sensitive output paths. IAK validates types, sizes and names and refuses implicit
overwrite; it is not a general-purpose sandbox. Keep Pillow, PyYAML and Pydantic
updated within supported constraints.

Do not file public issues containing exploitable vulnerabilities, credentials or
private files. Use GitHub's private vulnerability reporting if it is enabled, or
the repository owner's available private GitHub contact route. No dedicated
security mailbox or response-time guarantee exists yet. GitHub's general abuse
reporting is available for platform abuse.

For ordinary bugs, provide a minimal recipe, installed versions and `iak doctor`
output after removing private paths. See [robustness decisions](docs/architecture.md).
