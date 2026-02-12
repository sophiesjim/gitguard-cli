#!/usr/bin/env python3
"""
GitGuard - Pre-commit security and quality checker
"""

import re
import os
import sys
import subprocess
from pathlib import Path
from typing import List, Tuple, Dict
import argparse

VERSION = "0.1.0"

# Secret patterns to detect
SECRET_PATTERNS = [
    (r'AKIA[0-9A-Z]{16}', 'AWS Access Key'),
    (r'(?i)aws(.{0,20})?[\'"][0-9a-zA-Z/+]{40}[\'"]', 'AWS Secret Key'),
    (r'sk-[a-zA-Z0-9]{48}', 'OpenAI API Key'),
    (r'sk-[a-zA-Z0-9]{24}T3BlbkFJ[a-zA-Z0-9]{24}', 'OpenAI API Key (legacy)'),
    (r'sk_live_[0-9a-zA-Z]{24,}', 'Stripe Live Key'),
    (r'sk_test_[0-9a-zA-Z]{24,}', 'Stripe Test Key'),
    (r'ghp_[0-9a-zA-Z]{36}', 'GitHub Personal Access Token'),
    (r'gho_[0-9a-zA-Z]{36}', 'GitHub OAuth Token'),
    (r'github_pat_[0-9a-zA-Z]{22}_[0-9a-zA-Z]{59}', 'GitHub Fine-Grained PAT'),
    (r'glpat-[0-9a-zA-Z\-_]{20}', 'GitLab PAT'),
    (r'AIza[0-9A-Za-z\-_]{35}', 'Google API Key'),
    (r'ya29\.[0-9A-Za-z\-_]+', 'Google OAuth Token'),
    (r'sk-ant-api03-[a-zA-Z0-9\-_]{95}', 'Anthropic API Key'),
    (r'xox[baprs]-([0-9a-zA-Z]{10,48})', 'Slack Token'),
    (r'https://hooks\.slack\.com/services/T[a-zA-Z0-9_]{8}/B[a-zA-Z0-9_]{8}/[a-zA-Z0-9_]{24}', 'Slack Webhook'),
    (r'-----BEGIN (?:RSA|DSA|EC|OPENSSH) PRIVATE KEY-----', 'Private Key'),
    (r'(?i)(password|passwd|pwd)[\s]*[=:]+[\s]*[\'"][^\'"]{8,}[\'"]', 'Hardcoded Password'),
    (r'(?i)(api[_-]?key|apikey|api[_-]?secret)[\s]*[=:]+[\s]*[\'"][^\'"]{8,}[\'"]', 'API Key Pattern'),
]

# File size limits
LARGE_FILE_MB = 10
LARGE_FILE_BYTES = LARGE_FILE_MB * 1024 * 1024


class Colors:
    """ANSI color codes"""
    RED = '\033[91m'
    YELLOW = '\033[93m'
    GREEN = '\033[92m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    RESET = '\033[0m'


def scan_file_for_secrets(file_path: Path) -> List[Tuple[int, str, str]]:
    """
    Scan a file for secrets
    Returns: List of (line_number, secret_type, line_content)
    """
    findings = []
    
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line_num, line in enumerate(f, 1):
                for pattern, secret_type in SECRET_PATTERNS:
                    if re.search(pattern, line):
                        findings.append((line_num, secret_type, line.strip()))
    except Exception as e:
        print(f"Warning: Could not scan {file_path}: {e}", file=sys.stderr)
    
    return findings


def check_file_size(file_path: Path) -> bool:
    """Check if file is too large"""
    try:
        size = file_path.stat().st_size
        return size > LARGE_FILE_BYTES
    except:
        return False


def get_staged_files() -> List[Path]:
    """Get list of staged files in git"""
    try:
        result = subprocess.run(
            ['git', 'diff', '--cached', '--name-only', '--diff-filter=ACM'],
            capture_output=True,
            text=True,
            check=True
        )
        return [Path(f) for f in result.stdout.strip().split('\n') if f]
    except subprocess.CalledProcessError:
        return []


def scan_repository(files: List[Path] = None) -> Dict[str, List]:
    """
    Scan repository for issues
    Returns dict with 'secrets' and 'large_files' lists
    """
    if files is None:
        files = get_staged_files()
    
    if not files:
        # If no staged files, scan all tracked files
        try:
            result = subprocess.run(
                ['git', 'ls-files'],
                capture_output=True,
                text=True,
                check=True
            )
            files = [Path(f) for f in result.stdout.strip().split('\n') if f]
        except:
            files = []
    
    issues = {
        'secrets': [],
        'large_files': []
    }
    
    for file_path in files:
        if not file_path.exists():
            continue
            
        # Check file size
        if check_file_size(file_path):
            size_mb = file_path.stat().st_size / (1024 * 1024)
            issues['large_files'].append((file_path, size_mb))
        
        # Skip binary files and large files for secret scanning
        if file_path.suffix in ['.png', '.jpg', '.jpeg', '.gif', '.pdf', '.zip', '.tar', '.gz']:
            continue
        
        # Scan for secrets
        secrets = scan_file_for_secrets(file_path)
        if secrets:
            issues['secrets'].append((file_path, secrets))
    
    return issues


def print_results(issues: Dict[str, List]) -> bool:
    """Print scan results. Returns True if issues found."""
    has_issues = False
    
    # Print secrets
    if issues['secrets']:
        has_issues = True
        print(f"\n{Colors.RED}{Colors.BOLD}❌ SECRETS DETECTED{Colors.RESET}")
        print(f"{Colors.RED}Potential secrets found in your code. DO NOT commit these!{Colors.RESET}\n")
        
        for file_path, secrets in issues['secrets']:
            print(f"{Colors.BOLD}{file_path}{Colors.RESET}")
            for line_num, secret_type, line in secrets:
                print(f"  Line {line_num}: {Colors.YELLOW}{secret_type}{Colors.RESET}")
                print(f"    {line[:80]}{'...' if len(line) > 80 else ''}")
            print()
    
    # Print large files
    if issues['large_files']:
        has_issues = True
        print(f"\n{Colors.YELLOW}{Colors.BOLD}⚠️  LARGE FILES DETECTED{Colors.RESET}")
        print(f"{Colors.YELLOW}Large files can bloat your repository.{Colors.RESET}\n")
        
        for file_path, size_mb in issues['large_files']:
            print(f"  {file_path}: {Colors.BOLD}{size_mb:.1f}MB{Colors.RESET}")
            print(f"    Consider: Git LFS, CDN hosting, or .gitignore")
        print()
    
    # Success message
    if not has_issues:
        print(f"{Colors.GREEN}{Colors.BOLD}✓ All checks passed!{Colors.RESET}")
        print(f"{Colors.GREEN}No secrets or large files detected.{Colors.RESET}\n")
    
    return has_issues


def install_hook():
    """Install git pre-commit hook"""
    git_dir = Path('.git')
    if not git_dir.exists():
        print(f"{Colors.RED}Error: Not a git repository{Colors.RESET}")
        return False
    
    hooks_dir = git_dir / 'hooks'
    hooks_dir.mkdir(exist_ok=True)
    
    hook_path = hooks_dir / 'pre-commit'
    hook_content = '''#!/bin/sh
# GitGuard pre-commit hook
python3 -m gitguard scan --staged || exit 1
'''
    
    hook_path.write_text(hook_content)
    hook_path.chmod(0o755)
    
    print(f"{Colors.GREEN}✓ GitGuard hook installed!{Colors.RESET}")
    print(f"  Hook will run automatically on every commit.")
    return True


def main():
    parser = argparse.ArgumentParser(
        description='GitGuard - Pre-commit security and quality checker',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('--version', action='version', version=f'GitGuard {VERSION}')
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Scan command
    scan_parser = subparsers.add_parser('scan', help='Scan for secrets and issues')
    scan_parser.add_argument('--staged', action='store_true', help='Only scan staged files')
    scan_parser.add_argument('files', nargs='*', help='Specific files to scan')
    
    # Install hook command
    subparsers.add_parser('install-hook', help='Install git pre-commit hook')
    
    # Init command
    subparsers.add_parser('init', help='Initialize GitGuard in this repository')
    
    args = parser.parse_args()
    
    if not args.command or args.command == 'scan':
        # Default to scan
        files = [Path(f) for f in args.files] if hasattr(args, 'files') and args.files else None
        issues = scan_repository(files)
        has_issues = print_results(issues)
        sys.exit(1 if has_issues else 0)
    
    elif args.command == 'install-hook':
        success = install_hook()
        sys.exit(0 if success else 1)
    
    elif args.command == 'init':
        print(f"{Colors.BOLD}GitGuard Setup{Colors.RESET}\n")
        print("Installing pre-commit hook...")
        if install_hook():
            print(f"\n{Colors.GREEN}✓ GitGuard initialized!{Colors.RESET}")
            print("\nNext steps:")
            print("  1. Run 'python3 gitguard.py scan' to test")
            print("  2. Commit as usual - GitGuard will run automatically")
        sys.exit(0)


if __name__ == '__main__':
    main()
