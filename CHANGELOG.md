# Changelog

All notable changes to GitGuard will be documented in this file.

## [0.1.0] - 2026-02-12

### Added
- Initial release
- Secret detection for 18+ common patterns:
  - AWS keys
  - OpenAI API keys
  - GitHub tokens
  - Stripe keys
  - Slack tokens
  - Google API keys
  - Anthropic API keys
  - GitLab tokens
  - Private keys
  - Hardcoded passwords
  - Generic API key patterns
- Large file detection (>10MB)
- Git pre-commit hook installation
- Color-coded terminal output
- Simple CLI interface

### Features
- Scans staged files or entire repository
- Zero configuration required
- Works offline (no data sent anywhere)
- Fast scanning (Python regex-based)
- Clear, actionable output

### Roadmap for v0.2.0
- Dependency vulnerability scanning
- AI-powered fix suggestions (via Claude)
- Custom rule configuration
- Team rule sharing
- Slack/Discord integrations
- GitHub Action
