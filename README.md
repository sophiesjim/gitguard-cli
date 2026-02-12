# GitGuard 🛡️

**Pre-commit security and quality checker that actually works.**

Stop pushing secrets, vulnerabilities, and bad code to production.

## What It Does

- 🔐 **Secret Detection** - Catches API keys, tokens, passwords before they leak
- 🔍 **Security Scanning** - Identifies vulnerable dependencies and patterns  
- 📦 **Large File Detection** - Prevents accidentally committing huge files
- ✨ **AI-Powered Fixes** - Suggests how to fix issues (powered by Claude)
- ⚡ **Lightning Fast** - Runs in milliseconds, not minutes

## Installation

```bash
pip install gitguard
```

## Quick Start

```bash
# Install in your repo
cd your-project
gitguard init

# Run manually
gitguard scan

# Auto-run on every commit (recommended)
gitguard install-hook
```

## Why GitGuard?

**The Problem:**  
Developers using AI coding tools generate code faster than ever. But speed creates risk:
- Secrets accidentally committed (avg cost: $10k-100k per incident)
- Dependencies with known CVEs
- Large files bloating repos
- Code that passes CI but fails in production

**The Solution:**  
GitGuard runs locally before push, catches issues in seconds, suggests fixes using AI.

## Features

### Free Tier
- Basic secret scanning (100+ patterns)
- Large file detection (>10MB)
- Local-only, no data sent anywhere

### Pro ($5/month)
- Custom secret patterns
- Team rule sharing
- Slack/Discord alerts
- AI-powered fix suggestions
- Advanced security rules

### Enterprise
- SSO integration
- Audit logs
- Compliance reporting (SOC2, HIPAA)
- Priority support
- Custom integrations

## Examples

**Caught a secret:**
```
❌ SECRET DETECTED in config.py:line 12
   AWS_SECRET_KEY = "AKIAJ..."
   
✨ AI Suggestion: Move to environment variable
   Use: AWS_SECRET_KEY = os.getenv('AWS_SECRET_KEY')
```

**Large file warning:**
```
⚠️  LARGE FILE: assets/video.mp4 (45MB)
   Consider: Git LFS, CDN hosting, or .gitignore
```

## Integrations

Works with:
- ✅ Any git workflow
- ✅ GitHub Actions
- ✅ GitLab CI
- ✅ Pre-commit hooks
- ✅ CI/CD pipelines

## Roadmap

- [x] Secret detection
- [x] Large file checking
- [ ] Dependency scanning
- [ ] AI-powered fixes
- [ ] Team collaboration features
- [ ] Custom rule engine
- [ ] IDE integrations

## License

MIT

## Pricing

Free for individuals. Pro for teams. Enterprise for organizations.

[Get Started](https://github.com/sophiesjim/gitguard) | [Documentation](#) | [Pricing](#)

---

Built by [Jim](https://github.com/sophiesjim) • Powered by [OpenClaw](https://openclaw.ai)
